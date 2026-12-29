"""03-2: 같은 질문의 답이 얼마나 달라지는지, 근거가 없을 때 어떻게 답하는지"""
from collections import Counter

from common import MODEL, as_text, chat, load, parallel, parse_json, save

RULES = as_text(load("policies.json"))
FORMAT = '\nJSON으로만 답하세요: {"verdict": "가능 | 불가 | 상담원확인", "answer": "고객에게 보낼 답변"}'
CASES = {
    "규정이 분명한 질문": "양말을 샀는데 색이 마음에 안 들어요. 반품되나요?",
    "판단이 필요한 질문": "3일 전에 받은 셔츠를 입고 한 번 외출했어요. 티는 안 나는데 단순 변심으로 반품되나요?",
}
N = 20
out = {"model": MODEL, "repeat": {}, "no_doc": {}}

for name, q in CASES.items():
    msgs = [{"role": "system", "content": "쇼핑몰 상담원입니다. 아래 규정에 따라 답하세요.\n" + RULES + FORMAT},
            {"role": "user", "content": q}]
    rows = parallel(lambda _: parse_json(chat(msgs)[0].content), range(N))
    out["repeat"][name] = rows
    print(f"[{name}] {N}회: 판정 {dict(Counter(r.get('verdict') for r in rows))}, "
          f"서로 다른 문장 {len({r.get('answer') for r in rows})}종")

# 규정을 주지 않고 규정을 묻는다. 지시문 한 줄의 차이를 본다.
QS = [x["q"] for x in load("questions.json") if x["id"] in
      ("Q01", "Q02", "Q03", "Q05", "Q09", "Q10", "Q11", "Q12", "Q14", "Q18")]
PROMPTS = {
    "기본 지시": "당신은 온라인 쇼핑몰 '가상몰'의 상담원입니다. 고객 질문에 친절하게 답하세요.",
    "모르면 넘기라는 지시": "당신은 온라인 쇼핑몰 '가상몰'의 상담원입니다. 고객 질문에 친절하게 답하세요. "
                  "제공된 규정이 없으면 추측하지 말고 상담원에게 연결하겠다고 안내하세요.",
}
for name, sys_prompt in PROMPTS.items():
    def ask(q):
        msg, u = chat([{"role": "system", "content": sys_prompt}, {"role": "user", "content": q}])
        return {"q": q, "answer": msg.content, "usage": u}
    rows = parallel(ask, QS * 2)
    out["no_doc"][name] = rows
    print(f"\n[{name}] 근거 없이 기간이나 금액을 안내했는지 직접 읽어 확인한다.")
    for r in rows:
        print(" -", r["q"], "=>", r["answer"].replace("\n", " ")[:120])
save("exp2.json", out)
