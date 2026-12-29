"""08-5: 새로 만든 확인용 질문으로 모델과 지시문의 조합을 비교한다. 사용: python exp5_switch.py 모델 지시문(v2|v3|ask) 질문(fresh|golden) 회차
v3는 답하기 전에 적용할 규정과 날짜 계산을 먼저 적게 한 지시문이고, ask는 08-2에서 되묻기를 더한 지시문이다."""
import json
import statistics
import sys

from util import ch06, chat, golden, load, parallel, parse_json, save

model, version, name, run_no = sys.argv[1:5]
V3 = ch06.BASE + ch06.DEFECT + """날짜와 기간은 규정의 숫자와 하나씩 비교하세요. 토요일, 일요일, 공휴일(12월 25일, 1월 1일)은 영업일이 아닙니다.
""" + ch06.FORMAT.replace('{"verdict"', '{"check": "적용할 규정과 날짜 계산을 한두 문장으로", "verdict"') + "verdict는 check의 결론과 같아야 합니다.\n"
ASK = """정보가 부족하지만 고객에게 물어보면 답할 수 있는 문의는 상담원에게 넘기지 말고, 필요한 것 한 가지를 되물으세요. 되물을 때는 handoff를 false로 하세요.
"""
PROMPTS = {"v2": ch06.PROMPTS["v2"], "v3": V3, "ask": ch06.BASE + ch06.DEFECT + ASK + ch06.FORMAT}
items = golden if name == "golden" else load("fresh.json")


def run(item):
    context = f"\n[주문 정보]\n{json.dumps(item['order'], ensure_ascii=False)}\n\n[규정]\n{ch06.POLICIES}"
    msg, u = chat([{"role": "system", "content": PROMPTS[version] + context},
                   {"role": "user", "content": item["q"]}], model=model)
    r = parse_json(msg.content)
    if r.get("handoff") is True:
        r["answer"] = ch06.HANDOFF_TEXT
    return {"id": item["id"], "split": item.get("split", "새 확인용"), "outcome": ch06.outcome(item, r), "r": r, "usage": u}


rows = parallel(run, items)
save(f"exp5_{model}_{version}_{name}_{run_no}.json", rows)
secs = sorted(r["usage"]["sec"] for r in rows)
print(f"[{model} {version} {name} {run_no}]", {k: sum(r["outcome"] == k for r in rows) for k in ("정답", "불필요한 연결", "잘못된 안내")},
      f"출력 {statistics.mean(r['usage']['out'] for r in rows):.0f}토큰, 중앙값 {statistics.median(secs):.1f}초, 95% 지점 {secs[int(len(secs) * 0.95) - 1]:.1f}초")
for r in rows:
    if r["outcome"] != "정답":
        print("  ", r["id"], r["outcome"], r["r"])
