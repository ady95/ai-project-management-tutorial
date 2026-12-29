"""03-5: 고정된 Workflow와 스스로 도구를 고르는 Agent 비교. 사용: python exp4_agent.py [v1 v2 v3 agent]"""
import json
import re
import statistics
import sys

from common import PolicySearch, add_usage, as_text, chat, load, parallel, parse_json, save

ORDERS, TASKS, search = load("orders.json"), load("tasks.json"), PolicySearch()
SYSTEM = """온라인 쇼핑몰 '가상몰'의 상담원입니다. 오늘은 2026-12-29입니다. 주문 정보와 규정에 근거해서만 답하세요.
마지막 답은 JSON으로만 쓰세요: {"results": [{"order_id": "주문번호", "verdict": "가능 | 불가 | 안내"}], "answer": "고객에게 보낼 답변"}
verdict는 고객이 요청한 일(반품, 배송지 변경, 보상 등)이 가능한지를 뜻합니다."""
ZERO = {"in": 0, "out": 0, "sec": 0, "calls": 0}


def workflow(q, multi, all_docs=False):
    """주문 조회 -> 규정 검색 -> 답변. 순서가 코드로 고정되어 있다."""
    ids = re.findall(r"A\d{4}", q)
    ids = ids if multi else ids[:1]
    info = {i: ORDERS.get(i, "없음") for i in ids}
    docs = search.docs if all_docs else search.top(q, 5)
    context = f"\n\n[주문 정보]\n{json.dumps(info, ensure_ascii=False)}\n\n[규정]\n{as_text(docs)}"
    msg, u = chat([{"role": "system", "content": SYSTEM + context}, {"role": "user", "content": q}])
    return parse_json(msg.content), u


def tool(name, desc, arg):
    return {"type": "function", "function": {"name": name, "description": desc, "parameters": {
        "type": "object", "properties": {arg: {"type": "string"}}, "required": [arg]}}}


TOOLS = [tool("get_order", "주문번호로 주문 상태를 조회한다", "order_id"),
         tool("search_policy", "질문과 관련된 쇼핑몰 규정을 찾는다", "query")]


def agent(q, max_steps=8):
    """모델이 어떤 도구를 몇 번 쓸지 스스로 정한다."""
    msgs, total = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": q}], ZERO
    for _ in range(max_steps):
        msg, u = chat(msgs, tools=TOOLS)
        total = add_usage(total, u)
        if not msg.tool_calls:
            return parse_json(msg.content), total
        msgs.append({"role": "assistant", "content": msg.content, "tool_calls": [
            {"id": c.id, "type": "function", "function": {"name": c.function.name, "arguments": c.function.arguments}}
            for c in msg.tool_calls]})
        for c in msg.tool_calls:
            args = json.loads(c.function.arguments)
            if c.function.name == "get_order":
                result = json.dumps(ORDERS.get(args.get("order_id"), "없음"), ensure_ascii=False)
            else:
                result = as_text(search.top(args.get("query", "")))
            msgs.append({"role": "tool", "tool_call_id": c.id, "content": result})
    return {}, total


def grade(t, r):
    got = {x.get("order_id"): x.get("verdict") for x in r.get("results", []) if isinstance(x, dict)}
    return (all(got.get(k) == v for k, v in t.get("verdicts", {}).items())
            and all(re.search(p, r.get("answer", "")) for p in t.get("must", [])))


REPEAT = 3
METHODS = {"v1": ("Workflow v1(주문 1건, 규정 검색)", lambda q: workflow(q, False)),
           "v2": ("Workflow v2(여러 주문, 규정 검색)", lambda q: workflow(q, True)),
           "v3": ("Workflow v3(여러 주문, 규정 전체)", lambda q: workflow(q, True, all_docs=True)),
           "agent": ("Agent", agent)}
for key in sys.argv[1:] or METHODS:
    name, fn = METHODS[key]
    def run(t):
        r, u = fn(t["q"])
        return {"id": t["id"], "type": t["type"], "ok": grade(t, r), "r": r, "usage": u}
    rows = parallel(run, TASKS * REPEAT)
    score = {k: f"{sum(r['ok'] for r in rows if r['type'] == k)}/{sum(r['type'] == k for r in rows)}" for k in ("단일", "복합")}
    m = lambda k: statistics.mean(r["usage"][k] for r in rows)
    print(f"{name}: {score}, LLM 호출 {m('calls'):.1f}회, 입력 {m('in'):.0f} 출력 {m('out'):.0f} 토큰, "
          f"중앙값 {statistics.median(r['usage']['sec'] for r in rows):.1f}초")
    for r in rows:
        if not r["ok"]:
            print("   오답", r["id"], r["r"])
    save(f"exp4_{key}.json", rows)
