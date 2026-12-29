"""06-3, 06-6: 골든 데이터셋 80문항을 실행한다. 사용: python exp6_regression.py 모델이름 회차"""
import statistics
import sys

from util import MODEL, answer, load, outcome, parallel, save

model, run = (sys.argv + ["", ""])[1] or MODEL, (sys.argv + ["", "1", "1"])[2]
items = load("golden.json")
rows = parallel(lambda i: answer(i, "v2", model), items)
for i, r in zip(items, rows):
    r.update(split=i["split"], outcome=outcome(i, r["r"]))
save(f"exp6_{model}_{run}.json", rows)
for s in ("개선용", "확인용"):
    part = [r for r in rows if r["split"] == s]
    print(f"[{model} {run}] {s}: {sum(r['ok'] for r in part)}/{len(part)}")
secs = sorted(r["usage"]["sec"] for r in rows)
print(f"  중앙값 {statistics.median(secs):.1f}초, 95% 지점 {secs[int(len(secs) * 0.95) - 1]:.1f}초, 최대 {secs[-1]:.1f}초, "
      f"입력 {statistics.mean(r['usage']['in'] for r in rows):.0f}, 출력 {statistics.mean(r['usage']['out'] for r in rows):.0f}토큰")
for r in rows:
    if not r["ok"]:
        print("  ", r["id"], r["outcome"], r["r"])
