"""08-2: Pilot에서 해결률을 판단하려면 문의가 몇 건 필요한지 계산한다. (API 불필요)"""
from math import ceil, sqrt

Z, GOAL = 1.96, 0.53
print("해결률이 57%로 나왔을 때의 95% 신뢰구간")
for n in (100, 300, 600, 1000, 2100):
    half = Z * sqrt(0.57 * 0.43 / n)
    print(f"  {n}건: {0.57 - half:.1%} ~ {0.57 + half:.1%} {'목표 53%를 넘었다고 볼 수 있음' if 0.57 - half > GOAL else '아직 말할 수 없음'}")
print("목표 53%를 넘었다고 말하는 데 필요한 문의 수")
for p in (0.55, 0.57, 0.60, 0.65):
    print(f"  실제 해결률이 {p:.0%}일 때: 약 {ceil(Z * Z * p * (1 - p) / (p - GOAL) ** 2):,}건")
