"""10-4: 위험이 현실이 되면 사업 효과가 얼마나 줄어드는지 계산한다. (API 불필요)
시간 초과로 넘어간 문의는 AI가 해결하지 못한 것으로 본다."""
from roi import P, effect

s = P["시점"]["PoC 뒤 (07-1)"]
base = effect(s["해결률"], s["인계 분"], s["월 운영비"])["월 순효과"]


def show(name, late=0.0, handoff=s["인계 분"], cost=s["월 운영비"]):
    e = effect({k: v * (1 - late) for k, v in s["해결률"].items()}, handoff, cost)
    print(f"{name}: 해결률 {e['해결률']:.1%}, 월 순효과 {e['월 순효과'] / 1e4:,.1f}만 원 ({(e['월 순효과'] - base) / 1e4:+,.1f}), 회수 {e['회수']:.1f}개월")


show("계획")
for late in (0.04, 0.10, 0.12, 0.20):
    show(f"시간 초과 {late:.0%}", late)
show("인계할 때 1분 → 2분", handoff=2.0)
show("모델 단가 2배", cost=s["월 운영비"] + 157_000)
show("검수를 없앰", cost=s["월 운영비"] - 333_000)
