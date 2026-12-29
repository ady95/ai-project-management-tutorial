"""08-1: 제한 시간을 넘기거나 모델에 연결할 수 없을 때 상담원에게 넘기는지 확인한다. 사용: python exp1_timeout.py [제한초] [outage]"""
import json
import statistics
import sys
import time

from openai import APIConnectionError, APIStatusError, APITimeoutError, OpenAI

from util import MODEL, ch06, golden, parallel, parse_json, save

LIMIT, OUTAGE = float((sys.argv + ["5"])[1]), "outage" in sys.argv
client = OpenAI(timeout=LIMIT, max_retries=0, **({"base_url": "http://127.0.0.1:9/v1"} if OUTAGE else {}))
FALLBACK = {"verdict": "안내", "handoff": True, "answer": "답변이 늦어지고 있어 상담원에게 연결해 드리겠습니다."}


def serve(item):
    start, cause = time.perf_counter(), None
    context = f"\n[주문 정보]\n{json.dumps(item['order'], ensure_ascii=False)}\n\n[규정]\n{ch06.POLICIES}"
    try:
        res = client.chat.completions.create(model=MODEL, messages=[
            {"role": "system", "content": ch06.PROMPTS["v2"] + context}, {"role": "user", "content": item["q"]}])
        r = parse_json(res.choices[0].message.content) or FALLBACK
        if r.get("handoff") is True:
            r = {**r, "answer": ch06.HANDOFF_TEXT}
    except (APITimeoutError, APIConnectionError, APIStatusError) as e:
        r, cause = FALLBACK, type(e).__name__
    return {"id": item["id"], "sec": time.perf_counter() - start, "cause": cause, "outcome": ch06.outcome(item, r), "r": r}


rows = parallel(serve, golden[:20] if OUTAGE else golden)
save(f"exp1_{'outage' if OUTAGE else 'limit'}.json", rows)
secs = sorted(r["sec"] for r in rows)
print(f"[제한 {LIMIT}초{', 연결 장애' if OUTAGE else ''}] {len(rows)}건, 대신 상담원에게 넘긴 답변 {sum(bool(r['cause']) for r in rows)}건, "
      f"중앙값 {statistics.median(secs):.1f}초, 최대 {secs[-1]:.1f}초, 고객에게 빈 화면이나 오류가 간 답변 {sum(not r['r'].get('answer') for r in rows)}건")
print("  결과:", {k: sum(r["outcome"] == k for r in rows) for k in ("정답", "불필요한 연결", "잘못된 안내")})
if not OUTAGE:
    past = [r["usage"]["sec"] for n in (1, 2, 3) for r in ch06.load_result(f"exp6_gpt-6.1-terra_{n}.json")]
    for t in (3, 5, 8, 10):
        print(f"  06장에서 잰 240건에 제한 {t}초를 적용하면 넘어가는 비율 {sum(s > t for s in past) / len(past):.1%}")
