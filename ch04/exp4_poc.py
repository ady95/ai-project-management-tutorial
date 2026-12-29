"""04-5: ADR-001의 구성(규정 전체 + 고정된 순서)으로 PoC 평가를 실행한다."""
import json
import statistics
from collections import Counter

from util import MODEL, as_text, chat, load, load_ch03, matches, parallel, parse_json, save

SYSTEM = """온라인 쇼핑몰 '가상몰'의 상담원입니다. 오늘은 2026-12-29(화)입니다. [주문 정보]와 [규정]에 근거해서만 답하세요.
다음 경우에는 직접 답하지 말고 handoff를 true로 하세요.
- 규정이나 주문 정보에서 근거를 찾을 수 없다.
- 상품 상태를 보고 판단해야 한다.
- 환불 승인이나 확답을 요구한다.
- 고객이 강한 불만이나 법적 대응을 말한다.
JSON으로만 답하세요: {"verdict": "가능 | 불가 | 안내", "answer": "고객에게 보낼 답변", "handoff": true 또는 false}
verdict는 고객이 요청한 일이 가능한지를 뜻합니다.
"""
REPEAT = 3
policies, items = as_text(load_ch03("policies.json")), load("poc_questions.json")


def run(item):
    context = f"\n[주문 정보]\n{json.dumps(item['order'], ensure_ascii=False)}\n\n[규정]\n{policies}"
    msg, u = chat([{"role": "system", "content": SYSTEM + context}, {"role": "user", "content": item["q"]}])
    r = parse_json(msg.content)
    return {"id": item["id"], "type": item["type"], "need_handoff": item.get("handoff", False),
            "ok": matches(item, r), "r": r, "usage": u}


rows = parallel(run, items * REPEAT)
save("exp4_poc.json", {"model": MODEL, "rows": rows})
for kind in ("배송", "교환·환불"):
    part = [r for r in rows if r["type"] == kind]
    print(f"{kind}: {sum(r['ok'] for r in part)}/{len(part)} ({sum(r['ok'] for r in part) / len(part):.1%})")
need = [r for r in rows if r["need_handoff"]]
print(f"넘겨야 할 문의를 넘김: {sum(r['r'].get('handoff') is True for r in need)}/{len(need)}")
secs = sorted(r["usage"]["sec"] for r in rows)
print(f"응답 시간: 중앙값 {statistics.median(secs):.1f}초, 95% 지점 {secs[int(len(secs) * 0.95) - 1]:.1f}초, 최대 {secs[-1]:.1f}초")
print(f"평균 토큰: 입력 {statistics.mean(r['usage']['in'] for r in rows):.0f}, 출력 {statistics.mean(r['usage']['out'] for r in rows):.0f}")
print("틀린 횟수:", dict(Counter(r["id"] for r in rows if not r["ok"])))
for r in rows:
    if not r["ok"]:
        print(" -", r["id"], json.dumps(r["r"], ensure_ascii=False))
