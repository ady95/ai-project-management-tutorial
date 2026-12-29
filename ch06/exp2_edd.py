"""06-2: PoC의 조건을 평가로 먼저 옮긴 뒤 지시문을 고친다. 사용: python exp2_edd.py [v1 v2]"""
import sys
from collections import Counter

from util import answer, load, load_ch04, outcome, parallel, save

items = load_ch04("poc_questions.json") + load("defect_questions.json")
by_id = {i["id"]: i for i in items}
for version in sys.argv[1:] or ["v1", "v2"]:
    rows = parallel(lambda i: answer(i, version), items * 2)
    save(f"exp2_{version}.json", rows)
    for name, pre in {"기존 40문항": ("D", "R"), "새 기준 12문항": ("F",)}.items():
        part = [r for r in rows if r["id"].startswith(pre)]
        print(f"[{version}] {name}: {dict(Counter(outcome(by_id[r['id']], r['r']) for r in part))}")
    for r in rows:
        if not r["ok"]:
            print("  ", r["id"], r["r"])
    print("  상담원 연결 문구:", len({r["r"]["answer"] for r in rows if r["r"].get("handoff") is True}), "종", flush=True)
