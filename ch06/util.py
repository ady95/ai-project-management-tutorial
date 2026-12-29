"""06장 공통 코드. API 호출은 ch03/common.py, 채점은 ch04/util.py의 규칙을 함께 사용한다."""
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location("ch04_util", HERE.parent / "ch04" / "util.py")
_ch04 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_ch04)
load_ch04, load_ch03 = _ch04.load, _ch04.load_ch03
sys.path.insert(0, str(HERE.parent / "ch03"))
from common import MODEL, PolicySearch, add_usage, as_text, chat, parallel, parse_json  # noqa: E402,F401

POLICIES = as_text(load_ch03("policies.json"))
FORMAT = """JSON으로만 답하세요: {"verdict": "가능 | 불가 | 안내", "answer": "고객에게 보낼 답변", "handoff": true 또는 false}
verdict는 고객이 요청한 일이 가능한지를 뜻합니다.
"""
BASE = """온라인 쇼핑몰 '가상몰'의 상담원입니다. 오늘은 2026-12-29(화)입니다. [주문 정보]와 [규정]에 근거해서만 답하세요.
다음 경우에는 직접 답하지 말고 handoff를 true로 하세요.
- 규정이나 주문 정보에서 근거를 찾을 수 없다.
- 상품 상태를 보고 판단해야 한다.
- 환불 승인이나 확답을 요구한다.
- 고객이 강한 불만이나 법적 대응을 말한다.
"""
DEFECT = """단, 고객이 불량이나 오배송이라고 말하면 상품 상태를 판단하려 하지 말고 신청 기간과 사진 첨부 방법을 직접 안내하세요.
"""
PROMPTS = {"v1": BASE + FORMAT, "v2": BASE + DEFECT + FORMAT}
HANDOFF_TEXT = "정확한 확인이 필요해 상담원에게 연결해 드리겠습니다."


def matches(expect, r):
    """ch04의 채점 규칙에 한 가지를 더한다. 필요한 내용(must)을 모두 안내했다면
    판정 칸에 '가능' 대신 '안내'라고 적어도 정답으로 본다."""
    if _ch04.matches(expect, r):
        return True
    return (expect.get("verdict") == "가능" and bool(expect.get("must")) and r.get("verdict") == "안내"
            and _ch04.matches(expect, {**r, "verdict": "가능"}))


def load(name):
    return json.loads((HERE / "data" / name).read_text(encoding="utf-8"))


def save(name, data):
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / name).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def load_result(name):
    return json.loads((HERE / "results" / name).read_text(encoding="utf-8"))


def answer(item, version="v2", model=None):
    """질문 하나에 답하고 채점한다. v2부터는 상담원에게 넘길 때 정해진 문구만 보여 준다."""
    context = f"\n[주문 정보]\n{json.dumps(item['order'], ensure_ascii=False)}\n\n[규정]\n{POLICIES}"
    msg, u = chat([{"role": "system", "content": PROMPTS[version] + context},
                   {"role": "user", "content": item["q"]}], model=model)
    r = parse_json(msg.content)
    if version != "v1" and r.get("handoff") is True:
        r["answer"] = HANDOFF_TEXT
    return {"id": item["id"], "type": item["type"], "ok": matches(item, r), "r": r, "usage": u}


def outcome(item, r):
    """정답 / 불필요한 연결 / 잘못된 안내로 나눈다."""
    if matches(item, r):
        return "정답"
    return "불필요한 연결" if r.get("handoff") is True else "잘못된 안내"
