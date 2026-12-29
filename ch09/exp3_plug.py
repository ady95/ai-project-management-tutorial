"""09-3: 코딩 에이전트가 만든 계산기(rules.py)를 상담 AI의 도구로 연결하고 정답을 다시 센다. 사용: python exp3_plug.py 모델 golden|fresh [회차]"""
import datetime as dt
import json
import sys

import rules
from util import HERE, ch06, chat, golden, parallel, parse_json, save

model, name, run_no = (sys.argv[1:] + ["gpt-6-luna", "fresh", "1"][len(sys.argv) - 1:])[:3]
items = golden if name == "golden" else json.loads((HERE.parent / "ch08/data/fresh.json").read_text(encoding="utf-8"))


def tool(fn, desc, props, required):
    return {"type": "function", "function": {"name": fn, "description": desc, "parameters": {"type": "object", "properties": props, "required": required}}}


S, B = {"type": "string"}, {"type": "boolean"}
CATEGORY = {"type": "string", "enum": ["일반", "속옷", "양말", "수영복", "향수", "주문 제작", "해외 직구"]}
TOOLS = [
    tool("ship_date", "결제 시각으로 출고일을 계산한다", {"paid": {**S, "description": "예: 2026-12-29T15:00"}}, ["paid"]),
    tool("delay_points", "지연 보상 포인트를 계산한다", {"expected": {**S, "description": "배송 예정일 YYYY-MM-DD"}, "disaster": {**B, "description": "천재지변 여부"}}, ["expected", "disaster"]),
    tool("return_fee", "반품할 때 고객이 낼 배송비를 계산한다. 반품할 수 없으면 '반품 불가'. 교환에는 쓰지 않는다",
         {"received": {**S, "description": "받은 날 YYYY-MM-DD"}, "reason": {"type": "string", "enum": ["변심", "불량"]}, "category": CATEGORY, "opened": B,
          "discount": {"type": "integer"}, "gold": B, "free_used": B}, ["received", "reason", "category", "opened", "discount", "gold", "free_used"])]
TODAY = dt.date(2026, 12, 29)
GUIDE = "\n날짜, 기간, 반품 배송비는 직접 계산하지 말고 도구로 확인하세요. 도구에 넣을 정보가 없으면 추측하지 마세요. 마지막 답은 위의 JSON 형식으로만 쓰세요.\n"


def execute(fn, a):
    try:
        if fn == "ship_date":
            d = rules.ship_date(dt.datetime.fromisoformat(a["paid"]))
            return f"{d.isoformat()} ({'월화수목금토일'[d.weekday()]}요일)"
        if fn == "delay_points":
            return f"{rules.delay_points(dt.date.fromisoformat(a['expected']), TODAY, a['disaster'])}포인트"
        fee = rules.return_fee(dt.date.fromisoformat(a.pop("received")), TODAY, a.pop("reason"), a)
        return "반품 불가" if fee is None else f"고객 부담 {fee:,}원"
    except Exception as e:
        return f"오류: {e}"


def run(item):
    context = f"\n[주문 정보]\n{json.dumps(item['order'], ensure_ascii=False)}\n\n[규정]\n{ch06.POLICIES}"
    msgs, calls = [{"role": "system", "content": ch06.PROMPTS["v2"] + GUIDE + context}, {"role": "user", "content": item["q"]}], []
    for _ in range(4):
        msg, _u = chat(msgs, model=model, tools=TOOLS)
        if not msg.tool_calls:
            break
        msgs.append({"role": "assistant", "content": msg.content, "tool_calls": [{"id": c.id, "type": "function", "function": {"name": c.function.name, "arguments": c.function.arguments}} for c in msg.tool_calls]})
        for c in msg.tool_calls:
            out = execute(c.function.name, json.loads(c.function.arguments))
            calls.append([c.function.name, c.function.arguments, out])
            msgs.append({"role": "tool", "tool_call_id": c.id, "content": out})
    r = parse_json(msg.content)
    if r.get("handoff") is True:
        r["answer"] = ch06.HANDOFF_TEXT
    return {"id": item["id"], "outcome": ch06.outcome(item, r), "r": r, "calls": calls}


if __name__ == "__main__":
    rows = parallel(run, items)
    save(f"exp3_plug_{model}_{name}_{run_no}.json", rows)
    print(f"[{model} {name} {run_no}]", {k: sum(r["outcome"] == k for r in rows) for k in ("정답", "불필요한 연결", "잘못된 안내")}, "도구를 쓴 문의", sum(bool(r["calls"]) for r in rows))
    for r in rows:
        if r["outcome"] != "정답":
            print("  ", r["id"], r["outcome"], r["calls"], r["r"])
