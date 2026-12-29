"""06-1: 단순한 기준선과 PoC 결과를 비교하고, 표본 크기에 따른 불확실성을 계산한다. (API 불필요)"""
import re
from collections import Counter
from datetime import date
from math import sqrt

from util import HERE, json, load_ch04, outcome

items = load_ch04("poc_questions.json")
TODAY = date(2026, 12, 29)


def all_handoff(item):
    return {"handoff": True, "answer": "상담원에게 연결합니다."}


def keyword_bot(item):
    """업무 규칙 몇 개를 코드로 옮긴 챗봇. 모르는 질문은 상담원에게 넘긴다."""
    q, o = item["q"], item["order"]
    say = lambda v, a: {"verdict": v, "answer": a, "handoff": False}
    if re.search("소송|신고|책임자|확답", q):
        return all_handoff(item)
    if re.search("보상|포인트", q) and "예정일_초과_영업일" in o:
        ok = o["예정일_초과_영업일"] > 3 and not re.search("태풍|폭설", o.get("지연사유", ""))
        return say("가능", "2,000포인트를 드립니다.") if ok else say("불가", "보상 대상이 아닙니다.")
    if "주소" in q:
        return say("가능" if o.get("상태") == "결제완료" else "불가", "결제완료 상태에서만 바꿀 수 있습니다.")
    if "배송비" in q and "주문금액" in o:
        fee = (0 if o["주문금액"] >= 70000 else 3200) + (4500 if o.get("배송지") == "제주" else 0)
        return say("안내", f"배송비는 {fee:,}원입니다.")
    if re.search("반품|환불", q) and "받은날" in o:
        ok = (TODAY - date.fromisoformat(o["받은날"])).days <= 10
        return say("가능", "왕복 배송비 6,400원입니다.") if ok else say("불가", "신청 기간이 지났습니다.")
    if "언제" in q and "배송예정일" in o:
        return say("안내", f"배송 예정일은 {o['배송예정일']}입니다.")
    return all_handoff(item)


def wilson(ok, n, z=1.96):
    p, d = ok / n, 1 + z * z / n
    mid, half = (p + z * z / (2 * n)) / d, z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return mid - half, mid + half


need = {i["id"] for i in items if i.get("handoff")}
poc = json.loads((HERE.parent / "ch04/results/exp4_poc.json").read_text(encoding="utf-8"))["rows"][:len(items)]
runs = {"모두 상담원에게": [all_handoff(i) for i in items], "규칙 챗봇": [keyword_bot(i) for i in items],
        "PoC의 AI (1회차)": [r["r"] for r in poc]}
for name, rs in runs.items():
    c = Counter(outcome(i, r) for i, r in zip(items, rs))
    done = sum(outcome(i, r) == "정답" and r.get("handoff") is not True for i, r in zip(items, rs))
    print(f"{name}: {dict(c)}, 직접 답해 맞힌 수 {done}, 넘겨야 할 문의를 넘김 "
          f"{sum(r.get('handoff') is True for i, r in zip(items, rs) if i['id'] in need)}/{len(need)}")
    if name == "규칙 챗봇":
        print("   잘못된 안내:", [i["id"] for i, r in zip(items, rs) if outcome(i, r) == "잘못된 안내"])
print("\n정확도 95%가 나왔을 때의 95% 신뢰구간")
for n in (20, 40, 100, 200, 400, 1000):
    low, high = wilson(round(n * 0.95), n)
    print(f"  {n}개 중 {round(n * 0.95)}개: {low:.1%} ~ {high:.1%}")
