"""10-3: 저장해 둔 답변의 응답 시간을 날짜별로 모아 5초를 넘긴 비율을 본다. (API 불필요)"""
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).parent.parent
RUNS = {"12-29": ["ch06/results/exp6_gpt-6.2-sol_1.json", "ch06/results/exp6_gpt-6.2-sol_2.json", "ch08/results/exp5_gpt-6.2-sol_v2_golden_3.json"],
        "12-30": ["ch08/results/exp5_gpt-6.2-sol_v2_golden_4.json"] + [f"ch10/results/final_gpt-6.2-sol_quality_{n}.json" for n in (1, 2, 3)]}
total = late_all = 0
for day, files in RUNS.items():
    for f in files:
        rows = json.loads((ROOT / f).read_text(encoding="utf-8"))
        # 제한 시간이 있던 시험은 시간 초과로 끊긴 것을, 없던 시험은 5초를 넘긴 것을 센다
        late = sum(r["stop"] == "시간 초과" if "stop" in r else r["usage"]["sec"] > 5 for r in rows)
        total, late_all = total + len(rows), late_all + late
        print(f"{day} {f.split('/')[-1]}: {late}/{len(rows)} = {late / len(rows):.1%}")
print(f"합계 {late_all}/{total} = {late_all / total:.1%}")
