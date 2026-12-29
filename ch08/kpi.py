"""08-6: 가상의 Pilot 결과로 사업 효과를 계산한다. (API 불필요, Pilot 수치는 모두 설명용 가상 값)"""
from math import sqrt

TYPES = {"배송 상황": {"건수": 6000, "분": 4, "해결률": 0.66}, "환불 규정": {"건수": 4500, "분": 6, "해결률": 0.45}}
HANDOFF_MIN, WAGE, RUN_COST, BUILD = 1.4, 20000, 2_998_000, 80_000_000  # 인계 추가 시간, 시급, 07-1의 월 운영비(인계 시간 제외), 구축비


def effect(types):
    cases = sum(t["건수"] for t in types.values())
    solved = sum(t["건수"] * t["해결률"] for t in types.values())
    saved = sum(t["건수"] * t["해결률"] * t["분"] for t in types.values()) / 60
    extra = (cases - solved) * HANDOFF_MIN / 60
    net = (saved - extra) * WAGE - RUN_COST
    return {"해결률": solved / cases, "절감": saved, "추가": extra, "월 순효과": net}


def show(name, e):
    months = f"{BUILD / e['월 순효과']:.1f}개월" if e["월 순효과"] > 0 else "회수 불가"
    print(f"{name}: 해결률 {e['해결률']:.1%}, 절감 {e['절감']:.1f}시간 - 추가 {e['추가']:.1f}시간, 월 순효과 {e['월 순효과'] / 1e4:,.1f}만 원, "
          f"회수 {months}, 2년 ROI {(e['월 순효과'] * 24 - BUILD) / BUILD:.0%}")


if __name__ == "__main__":
    ended, again, n = 1302, 105, 2100
    p = (ended - again) / n
    half = 1.96 * sqrt(p * (1 - p) / n)
    print(f"상담원 없이 끝난 문의 {ended / n:.1%}, 7일 안에 다시 문의한 {again}건을 빼면 해결률 {p:.1%} ({p - half:.1%} ~ {p + half:.1%})")
    show("유형별로 계산", effect(TYPES))
    avg = effect(TYPES)["해결률"]
    show("평균 해결률로 계산", effect({k: {**t, "해결률": avg} for k, t in TYPES.items()}))
    show("환불 해결률을 55%로 개선", effect({**TYPES, "환불 규정": {**TYPES["환불 규정"], "해결률": 0.55}}))
    show("배송만 운영", effect({"배송 상황": TYPES["배송 상황"]}))
    show("재문의를 빼지 않으면(62%)", effect({k: {**t, "해결률": t["해결률"] * ended / (ended - again)} for k, t in TYPES.items()}))
