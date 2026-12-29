"""10-1, 10-5: 기준값 파일 하나로 세 시점의 사업 효과를 계산한다. (API 불필요)"""
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
P = json.loads((Path(__file__).parent / "data/project.json").read_text(encoding="utf-8"))
BUILD = sum(P["구축비"].values())


def effect(rate, handoff, run_cost):
    """해결률, 월 순효과(원), 회수 기간(개월), 2년 ROI를 돌려준다."""
    types = P["유형"]
    cases = sum(t["월 문의"] for t in types.values())
    solved = {k: t["월 문의"] * rate[k] for k, t in types.items()}
    hours = sum(solved[k] * t["건당 분"] for k, t in types.items()) / 60 - (cases - sum(solved.values())) * handoff / 60
    net = hours * P["시간당 비용"] - run_cost
    return {"해결률": sum(solved.values()) / cases, "월 순효과": net, "회수": BUILD / net if net > 0 else None, "2년 ROI": (net * 24 - BUILD) / BUILD}


def least_rate(handoff, run_cost, months=24):
    """두 유형의 해결률이 같다고 보고, 정한 기간 안에 회수하는 최소 해결률을 찾는다."""
    for i in range(1001):
        e = effect({k: i / 1000 for k in P["유형"]}, handoff, run_cost)
        if e["월 순효과"] * months >= BUILD:
            return i / 1000


if __name__ == "__main__":
    for name, s in P["시점"].items():
        e = effect(s["해결률"], s["인계 분"], s["월 운영비"])
        print(f"{name}: 해결률 {e['해결률']:.1%}, 월 순효과 {e['월 순효과'] / 1e4:,.1f}만 원, 회수 {e['회수']:.1f}개월, 2년 ROI {e['2년 ROI']:.0%}, "
              f"2년 안에 회수하는 최소 해결률 {least_rate(s['인계 분'], s['월 운영비']):.1%}")
