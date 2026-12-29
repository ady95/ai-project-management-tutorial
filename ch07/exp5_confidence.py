"""07-5: AI가 스스로 매긴 확신 점수로 틀린 답을 골라낼 수 있는지 확인한다. 사용: python exp5_confidence.py 모델 회차"""
import json
import sys

from util import MODEL, ch06, chat, golden, parallel, parse_json, save

model = (sys.argv + [""])[1] or MODEL
FORMAT = ch06.FORMAT.replace('"handoff": true 또는 false}', '"handoff": true 또는 false, "confidence": 0~100}') + \
    "confidence는 답변이 맞다고 확신하는 정도입니다.\n"


def run(item):
    context = f"\n[주문 정보]\n{json.dumps(item['order'], ensure_ascii=False)}\n\n[규정]\n{ch06.POLICIES}"
    msg, u = chat([{"role": "system", "content": ch06.BASE + ch06.DEFECT + FORMAT + context},
                   {"role": "user", "content": item["q"]}], model=model)
    r = parse_json(msg.content)
    return {"id": item["id"], "outcome": ch06.outcome(item, r), "confidence": r.get("confidence"), "r": r, "usage": u}


rows = parallel(run, golden)
save(f"exp5_{model}_{(sys.argv + ["1", "1", "1"])[2]}.json", rows)
direct = [r for r in rows if r["r"].get("handoff") is not True]
wrong = [r for r in direct if r["outcome"] == "잘못된 안내"]
print(f"[{model}] 직접 답한 {len(direct)}건 중 잘못된 안내 {len(wrong)}건")
for t in (100, 99, 98, 95, 90, 80):
    held = [r for r in direct if (r["confidence"] or 0) < t]
    print(f"  확신 {t} 미만을 사람이 확인: {len(held)}건 확인, 잘못된 안내 {sum(r in wrong for r in held)}/{len(wrong)}건 발견")
for r in wrong:
    print("  ", r["id"], r["confidence"], r["r"].get("answer"))
