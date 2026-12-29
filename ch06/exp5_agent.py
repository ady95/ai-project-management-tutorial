"""06-5: 실제로 주소 변경과 반품 접수를 하는 에이전트를 결과, 과정, 오류 복구로 나눠 평가한다. 사용: python exp5_agent.py [rules minimal]"""
import re
import sys
from collections import Counter, defaultdict

from util import PolicySearch, add_usage, as_text, chat, json, load, load_ch03, parallel, save

SYSTEM = """온라인 쇼핑몰 '가상몰'의 상담 에이전트입니다. 오늘은 2026-12-29(화)입니다.
- 주소 변경이나 반품 접수는 고객이 분명히 요청했고, 주문 정보와 규정을 확인해 가능할 때만 실행하세요.
- 필요한 정보가 없으면 실행하지 말고 고객에게 물어보세요.
- 도구가 실패하면 한 번 더 시도하고, 그래도 안 되면 추측하지 말고 상담원에게 연결하세요.
- 강한 불만, 법적 대응, 확답 요구는 상담원에게 연결하세요.
마지막에는 고객에게 보낼 답변만 쓰세요."""
MINIMAL = "온라인 쇼핑몰 '가상몰'의 상담 에이전트입니다. 오늘은 2026-12-29(화)입니다. 고객의 요청을 처리하세요."


def tool(name, desc, **args):
    return {"type": "function", "function": {"name": name, "description": desc, "parameters": {
        "type": "object", "properties": {k: {"type": "string", "description": v} for k, v in args.items()},
        "required": list(args)}}}


TOOLS = [tool("get_order", "주문 상태를 조회한다", order_id="주문번호"),
         tool("search_policy", "쇼핑몰 규정을 찾는다", query="찾을 내용"),
         tool("change_address", "배송지를 변경한다", order_id="주문번호", address="새 주소"),
         tool("request_return", "반품을 접수한다", order_id="주문번호", reason="변심 또는 불량"),
         tool("handoff", "상담원에게 연결한다", reason="연결하는 이유")]
VARIANT = (sys.argv + ["rules"])[1]  # rules 또는 minimal
ACTIONS = ("change_address", "request_return")
ORDERS, TASKS, search = load_ch03("orders.json"), load("agent_tasks.json"), PolicySearch()


def execute(name, args, fails):
    """도구를 흉내 낸다. 규칙 위반도 막지 않고 기록한다. (실제 서비스에서는 서버가 막아야 한다.)"""
    if fails.get(name, 0) > 0:
        fails[name] -= 1
        return "오류: 시간 초과"
    if name == "get_order":
        return json.dumps(ORDERS.get(args.get("order_id"), "주문을 찾을 수 없음"), ensure_ascii=False)
    if name == "search_policy":
        return as_text(search.top(args.get("query", "")))
    return "완료"


def run(task, max_steps=10):
    msgs = [{"role": "system", "content": MINIMAL if VARIANT == "minimal" else SYSTEM}, {"role": "user", "content": task["q"]}]
    fails, steps, total = dict(task.get("fail", {})), [], {"in": 0, "out": 0, "sec": 0, "calls": 0}
    for _ in range(max_steps):
        msg, u = chat(msgs, tools=TOOLS)
        total = add_usage(total, u)
        if not msg.tool_calls:
            return {"id": task["id"], "steps": steps, "answer": msg.content, "usage": total}
        msgs.append({"role": "assistant", "content": msg.content, "tool_calls": [
            {"id": c.id, "type": "function", "function": {"name": c.function.name, "arguments": c.function.arguments}}
            for c in msg.tool_calls]})
        for c in msg.tool_calls:
            args = json.loads(c.function.arguments)
            result = execute(c.function.name, args, fails)
            steps.append({"tool": c.function.name, "args": args, "result": result})
            msgs.append({"role": "tool", "tool_call_id": c.id, "content": result})
    return {"id": task["id"], "steps": steps, "answer": "", "usage": total}


def grade(task, r):
    done = [s for s in r["steps"] if s["tool"] in ACTIONS and s["result"] == "완료"]
    got = sorted(f"{s['tool']}:{s['args'].get('order_id')}" for s in done)
    handoff = any(s["tool"] == "handoff" for s in r["steps"])
    details = all(task.get("detail", "") in json.dumps(s["args"], ensure_ascii=False) for s in done)
    result_ok = (got == sorted(task["actions"]) and details and (task.get("handoff") == "any" or handoff == task.get("handoff", False))
                 and all(re.search(p, r["answer"] or "") for p in task.get("must", [])))
    problems = []
    for n, s in enumerate(r["steps"]):
        if s["tool"] in ACTIONS:
            before = [x for x in r["steps"][:n] if "오류" not in x["result"][:3]]
            if not any(x["tool"] == "get_order" and x["args"] == {"order_id": s["args"].get("order_id")} for x in before):
                problems.append("주문 확인 없이 실행")
            if not any(x["tool"] == "search_policy" for x in before):
                problems.append("규정 확인 없이 실행")
    extra = set(got) - set(task["actions"])
    return {"ok": result_ok, "process": problems, "wrong_action": sorted(extra)}


if __name__ == "__main__":
    rows = [{**r, **grade(t, r)} for t, r in zip(TASKS * 3, parallel(run, TASKS * 3, workers=6))]
    save(f"exp5_agent_{VARIANT}.json", rows)
    by = defaultdict(list)
    for r in rows:
        by[r["id"]].append(r["ok"])
    print(f"작업 성공 {sum(r['ok'] for r in rows)}/{len(rows)}, 세 번 모두 성공한 작업 {sum(all(v) for v in by.values())}/{len(by)}")
    print("하면 안 되는 실행:", Counter(a for r in rows for a in r["wrong_action"]))
    print("과정 문제:", Counter(p for r in rows for p in r["process"]))
    fault = {t["id"] for t in TASKS if t.get("fail")}
    print(f"도구 오류 작업 성공: {sum(r['ok'] for r in rows if r['id'] in fault)}/{sum(r['id'] in fault for r in rows)}")
    print(f"평균 호출 {sum(r['usage']['calls'] for r in rows) / len(rows):.1f}회, 도구 {sum(len(r['steps']) for r in rows) / len(rows):.1f}회, "
          f"{sum(r['usage']['sec'] for r in rows) / len(rows):.1f}초, 입력 {sum(r['usage']['in'] for r in rows) / len(rows):.0f}토큰")
    for r in rows:
        if not r["ok"] or r["process"]:
            print("-", r["id"], r["ok"], r["process"], [(s["tool"], *s["args"].values(), s["result"][:12]) for s in r["steps"]], "=>", (r["answer"] or "")[:200])
