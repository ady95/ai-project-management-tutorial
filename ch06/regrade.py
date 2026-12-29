"""채점 규칙을 고친 뒤 모델을 다시 부르지 않고 저장된 답변만 다시 채점한다. 사용: python regrade.py exp6_모델_1.json ..."""
import sys

from util import load, load_result, matches, outcome, save

items = {i["id"]: i for i in load("golden.json")}
for name in sys.argv[1:]:
    rows = load_result(name)
    for r in rows:
        ok = matches(items[r["id"]], r["r"])
        if ok != r["ok"]:
            print(name, r["id"], "오답 → 정답" if ok else "정답 → 오답")
        r["ok"] = ok
        if "outcome" in r:
            r["outcome"] = outcome(items[r["id"]], r["r"])
    save(name, rows)
    parts = sorted({r.get("split", "전체") for r in rows})
    print(name, {s: f"{sum(r['ok'] for r in rows if r.get('split', '전체') == s)}/{sum(r.get('split', '전체') == s for r in rows)}" for s in parts})
