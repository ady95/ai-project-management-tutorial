"""08-4: 실측한 답변을 주마다 뽑아 12주 운영을 모의실행하고, 어떤 지표가 어떤 문제를 알아채는지 본다. (API 불필요)
1~4주 평소 / 5~8주 규정에 없는 새 서비스 문의가 15% / 9~12주 새 서비스 규정은 추가했지만, 바뀐 규정 하나가 반영되지 않아 10%가 옛 규정으로 답함"""
import json
import random
import statistics

from util import ch06, load_result

random.seed(42)
WEEKLY, AUDIT = 2400, 115  # 주간 문의, 사람이 읽는 표본(월 500건)
normal = [(r["r"].get("handoff") is True, r["outcome"] == "잘못된 안내") for n in (1, 2, 3) for r in ch06.load_result(f"exp6_gpt-6.1-terra_{n}.json")]
new = [(r["r"].get("handoff") is True, r["r"].get("handoff") is not True) for r in load_result("exp4_new_service.json")["rows"]]
old_rows = json.loads((ch06.HERE.parent / "ch04/results/exp3_old_policy.json").read_text(encoding="utf-8"))["옛 규정만"]
stale = [(r["r"].get("handoff") is True, not r["ok"] and r["r"].get("handoff") is not True) for r in old_rows]


def week(n):
    special, share = (new, 0.15) if 5 <= n <= 8 else (stale, 0.10) if n >= 9 else (normal, 0)
    return [random.choice(special if random.random() < share else normal) for _ in range(WEEKLY)]


weeks = [week(n) for n in range(1, 13)]
rates = [statistics.mean(h for h, _ in w) for w in weeks]
base, sd = statistics.mean(rates[:4]), (statistics.mean(rates[:4]) * (1 - statistics.mean(rates[:4])) / WEEKLY) ** 0.5
print(f"평소 상담원 연결 비율 {base:.1%}, 경보 범위 {base - 3 * sd:.1%} ~ {base + 3 * sd:.1%}")
for n, w in enumerate(weeks, 1):
    audit = random.sample(w, AUDIT)
    print(f"{n:2}주: 연결 {rates[n - 1]:.1%} {'경보' if abs(rates[n - 1] - base) > 3 * sd else '    '}  "
          f"실제 잘못된 안내 {statistics.mean(x for _, x in w):.1%}, 표본 {AUDIT}건에서 발견 {sum(x for _, x in audit)}건")
bad = statistics.mean(x for w in weeks[8:] for _, x in w)
print("\n옛 규정으로 답하는 문제를 첫 주에 한 건이라도 발견할 가능성")
for k in (0, 10, 20, 50, 115):
    print(f"  매주 {k}건을 읽으면 {1 - (1 - bad) ** k:.0%}")
