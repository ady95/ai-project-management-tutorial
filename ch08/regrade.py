"""저장한 exp5 답변을 지금의 채점 규칙으로 다시 채점한다. (API 불필요)"""
from pathlib import Path

from util import ch06, golden, load, load_result, save

by_id = {i["id"]: i for i in golden + load("fresh.json")}
for path in sorted((Path(__file__).parent / "results").glob("exp5_*.json")):
    rows = load_result(path.name)
    for r in rows:
        r["outcome"] = ch06.outcome(by_id[r["id"]], r["r"])
    save(path.name, rows)
    print(path.stem, {k: sum(r["outcome"] == k for r in rows) for k in ("정답", "불필요한 연결", "잘못된 안내")}, [r["id"] for r in rows if r["outcome"] != "정답"])
