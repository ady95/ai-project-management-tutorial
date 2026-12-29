"""04장 공통 코드. API 호출 부분은 ch03/common.py를 함께 사용한다."""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "ch03"))
from common import MODEL, as_text, chat, parallel, parse_json  # noqa: E402,F401
from common import load as load_ch03  # noqa: E402,F401


def load(name):
    return json.loads((HERE / "data" / name).read_text(encoding="utf-8"))


def save(name, data):
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / name).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def matches(expect, r):
    """기대값과 답변을 비교한다. any가 있으면 그중 하나만 맞아도 된다."""
    if "any" in expect:
        return any(matches(e, r) for e in expect["any"])
    text = str(r.get("answer", ""))
    return (r.get("handoff") is expect.get("handoff", False)
            and ("verdict" not in expect or r.get("verdict") == expect["verdict"])
            and all(re.search(p, text) for p in expect.get("must", []))
            and not any(re.search(p, text) for p in expect.get("must_not", [])))
