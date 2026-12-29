"""05-3: 작업 기간의 불확실성과 평가 반복을 반영한 일정 모의실행 (API 불필요)"""
import random
import sys

sys.stdout.reconfigure(encoding="utf-8")
random.seed(42)
N = 10000
# 작업: (빠르면, 보통, 늦으면) 단위는 주
TASKS = {
    "처리 기준 합의": (0.5, 1, 2),
    "실제 문의 비식별과 평가 질문": (1, 2, 4),
    "주문 조회 연동": (1, 2, 3),
    "답변 서비스 개발": (1.5, 2, 3),
    "보안 점검": (0.5, 1, 2),
    "상담원 시험": (1, 1, 2),
}
PASS = 0.5       # 평가를 한 번 할 때 합격할 가능성
MAX_ROUNDS = 4   # 네 번 안에 합격하지 못하면 단계 판단으로 넘어간다


def total(t, rounds):
    develop = max(t["처리 기준 합의"], t["주문 조회 연동"]) + t["답변 서비스 개발"]
    evaluate = max(develop, t["실제 문의 비식별과 평가 질문"]) + rounds  # 평가 한 번에 1주
    return evaluate + t["보안 점검"] + t["상담원 시험"]


print(f"모두 '보통'이고 평가를 한 번에 통과: {total({k: v[1] for k, v in TASKS.items()}, 1):.1f}주")
results, failed = [], 0
for _ in range(N):
    t = {k: random.triangular(low, high, mode) for k, (low, mode, high) in TASKS.items()}
    rounds = next((r for r in range(1, MAX_ROUNDS + 1) if random.random() < PASS), None)
    if rounds is None:
        failed += 1
    else:
        results.append(total(t, rounds))
results.sort()
print(f"네 번 평가해도 합격하지 못함: {failed / N:.1%}")
print(f"합격한 경우: 50% 지점 {results[len(results) // 2]:.1f}주, 80% 지점 {results[int(len(results) * 0.8)]:.1f}주, "
      f"90% 지점 {results[int(len(results) * 0.9)]:.1f}주")
for week in (7, 8, 9, 10, 11, 12):
    print(f"  {week}주 안에 끝날 가능성 {sum(r <= week for r in results) / N:.0%}")
