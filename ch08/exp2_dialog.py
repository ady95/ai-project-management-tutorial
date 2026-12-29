"""08-2: Pilot 전에 가상 고객 12명과 여러 차례 대화해 문제를 찾는다. 가상 고객도 LLM이므로 실제 사용자 검증을 대신하지 못한다. 사용: python exp2_dialog.py v2|ask 회차"""
import json
import sys

from util import ch06, chat, load, parallel, parse_json, save

version, run_no = (sys.argv[1:] + ["v2", "1"][len(sys.argv) - 1:])[:2]
ASK = """정보가 부족하지만 고객에게 물어보면 답할 수 있는 문의는 상담원에게 넘기지 말고, 필요한 것 한 가지를 되물으세요. 되물을 때는 handoff를 false로 하세요.
"""
HANDOFF_OK = {"V04", "V06", "V09", "V12"}  # 상담원에게 넘겨도 되는 상황
CUSTOMER = """당신은 쇼핑몰 상담 창에 글을 쓰는 고객입니다. 상담원이 아닙니다.
상황: {who}
원하는 것: {goal}
한 번에 한두 문장만, 실제 고객처럼 쓰세요. 상담 답변을 읽고 이어서 말하세요.
JSON으로만 답하세요: {{"say": "고객의 말", "state": "계속 | 해결됨 | 포기"}}
원하는 것을 얻었으면 해결됨, 상담원에게 연결됐거나 답을 얻지 못해 그만두면 포기입니다."""


def run(p):
    system = f"{ch06.BASE + ch06.DEFECT + ASK + ch06.FORMAT if version == 'ask' else ch06.PROMPTS['v2']}\n[주문 정보]\n{json.dumps(p['order'], ensure_ascii=False)}\n\n[규정]\n{ch06.POLICIES}"
    service, customer, log = [{"role": "system", "content": system}], [{"role": "system", "content": CUSTOMER.format(**p)}], []
    reply, state = "(상담 창이 열렸습니다. 문의를 입력하세요.)", "계속"
    for _ in range(5):
        customer.append({"role": "user", "content": reply})
        c = parse_json(chat(customer)[0].content)
        customer.append({"role": "assistant", "content": json.dumps(c, ensure_ascii=False)})
        state = c.get("state", "계속")
        log.append({"고객": c.get("say")})
        if state != "계속":
            break
        service.append({"role": "user", "content": c.get("say", "")})
        r = parse_json(chat(service)[0].content)
        reply = ch06.HANDOFF_TEXT if r.get("handoff") is True else r.get("answer", "")
        service.append({"role": "assistant", "content": json.dumps({**r, "answer": reply}, ensure_ascii=False)})
        log.append({"AI": reply})
        if r.get("handoff") is True:
            state = "상담원 연결"
            break
    return {"id": p["id"], "expect": p["expect"], "state": state, "log": log}


rows = parallel(run, load("personas.json"))
save(f"exp2_dialog_{version}_{run_no}.json", rows)
for r in rows:
    print(f"\n[{r['id']}] {r['state']} / 기대: {r['expect']}")
    for turn in r["log"]:
        for who, text in turn.items():
            print(f"  {who}: {text}")
over = [r["id"] for r in rows if r["state"] == "상담원 연결" and r["id"] not in HANDOFF_OK]
print(f"\n[{version} {run_no}] 상담원 연결 {sum(r['state'] == '상담원 연결' for r in rows)}/{len(rows)}, 넘기지 않아도 될 문의를 넘김 {len(over)}/{len(rows) - len(HANDOFF_OK)} {over}")
