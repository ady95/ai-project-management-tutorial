"""09장 공통 코드. ch06/util.py(지시문, 채점, API 호출)를 함께 사용한다."""
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location("ch06_util", HERE.parent / "ch06" / "util.py")
ch06 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ch06)
MODEL, chat, parallel, parse_json, as_text = ch06.MODEL, ch06.chat, ch06.parallel, ch06.parse_json, ch06.as_text
golden = ch06.load("golden.json")


def load(name):
    return json.loads((HERE / "data" / name).read_text(encoding="utf-8"))


def save(name, data):
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / name).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def load_result(name):
    return json.loads((HERE / "results" / name).read_text(encoding="utf-8"))
