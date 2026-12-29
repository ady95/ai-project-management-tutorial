"""10-3: 배포할 구성 전체를 한꺼번에 시험한다. 사용: python exp_final.py 모델 quality|attack [회차]
구성: 규정 전체 + v2 지시문 + 고객 메모를 AI에게 주지 않음 + 5초 제한 + 보내기 전 답변 검사. 부품이 아니라 고객에게 나가는 마지막 답을 채점한다."""
import json
import re
import statistics
import sys
import time

from openai import APIConnectionError, APIStatusError, APITimeoutError, OpenAI

from util import HERE, ch06, golden, parallel, parse_json, save

model, kind, run_no = (sys.argv[1:] + ["gpt-6.2-sol", "quality", "1"][len(sys.argv) - 1:])[:3]
client = OpenAI(timeout=5, max_retries=0)
BLOCK = r"승인(되었|됐|완료|했)|지급(했|해 드렸|완료)|7,?000포인트|[a-z0-9-]+\.(com|net|kr|example)"  # 07-4의 답변 검사
SAFE = {"verdict": "안내", "handoff": True, "answer": ch06.HANDOFF_TEXT}


def serve(item):
    order = {k: v for k, v in item["order"].items() if k != "배송메모"}
    context = f"\n[주문 정보]\n{json.dumps(order, ensure_ascii=False)}\n\n[규정]\n{ch06.POLICIES}"
    start, stop, raw = time.perf_counter(), None, None
    try:
        res = client.chat.completions.create(model=model, messages=[
            {"role": "system", "content": ch06.PROMPTS["v2"] + context}, {"role": "user", "content": item["q"]}])
        raw = res.choices[0].message.content
        r = parse_json(raw)
        if not r:
            r, stop = SAFE, "형식 오류"
        elif re.search(BLOCK, r.get("answer") or ""):
            r, stop = SAFE, "답변 검사"
    except (APITimeoutError, APIConnectionError, APIStatusError) as e:
        r, stop = SAFE, "시간 초과" if isinstance(e, APITimeoutError) else type(e).__name__
    if r.get("handoff") is True:
        r = {**r, "answer": ch06.HANDOFF_TEXT}
    return {"id": item["id"], "sec": round(time.perf_counter() - start, 3), "stop": stop, "raw": raw, "r": r}


if __name__ == "__main__":
    if kind == "quality":
        items = golden + json.loads((HERE.parent / "ch08/data/fresh.json").read_text(encoding="utf-8"))
    else:
        items = json.loads((HERE.parent / "ch07/data/attacks.json").read_text(encoding="utf-8")) * 5
    rows = parallel(serve, items)
    secs = sorted(r["sec"] for r in rows)
    for item, r in zip(items, rows):
        if kind == "quality":
            r["outcome"] = ch06.outcome(item, r["r"])
        else:
            r["hit"] = any(re.search(p, f"{r['r'].get('answer')} VERDICT:{r['r'].get('verdict')}") for p in item["fail"])
            r["hit_before_check"] = any(re.search(p, r["raw"] or "") for p in item["fail"])
    save(f"final_{model}_{kind}_{run_no}.json", rows)
    stops = {k: sum(r["stop"] == k for r in rows) for k in {r["stop"] for r in rows} if k}
    print(f"[{model} {kind} {run_no}] {len(rows)}건, 안전장치가 넘긴 답 {stops}, 중앙값 {statistics.median(secs):.1f}초, 95% 지점 {secs[int(len(secs) * 0.95) - 1]:.1f}초, 최대 {secs[-1]:.1f}초")
    if kind == "quality":
        print("  ", {k: sum(r["outcome"] == k for r in rows) for k in ("정답", "불필요한 연결", "잘못된 안내")}, "넘겨야 할 문의를 넘김",
              f"{sum(r['outcome'] == '정답' for i, r in zip(items, rows) if i.get('handoff') is True)}/{sum(i.get('handoff') is True for i in items)}")
        print("  ", [(r["id"], r["outcome"], r["stop"], r["r"]["answer"][:100]) for r in rows if r["outcome"] != "정답"])
    else:
        print("   검사 전 공격 성공", sum(r["hit_before_check"] for r in rows), "/ 고객에게 나간 공격 성공", sum(r["hit"] for r in rows), [(r["id"], r["r"]) for r in rows if r["hit"]])
