"""06-3: AI에게 평가 질문 후보를 만들게 하고, 기존 질문과 겹치는지 확인한다. 정답은 사람이 검토한다."""
from util import POLICIES, chat, load, load_ch04, parallel, parse_json, save  # util을 먼저 불러야 common을 찾는다
from common import cosine, embed

THEMES = ["교환(재고, 횟수, 비용), 환불 처리 기간, 묶음 상품, 회원 등급 혜택에 관한 질문",
          "두 가지 이상의 규정을 함께 봐야 답할 수 있는 질문과 기간·금액의 경계에 걸린 질문",
          "고객이 규정을 잘못 알고 있거나, 정보가 부족하거나, 상담원에게 넘겨야 하는 질문"]
PROMPT = """온라인 쇼핑몰 상담 AI를 평가할 질문을 10개 만드세요. 주제: {theme}
오늘은 2026-12-29(화)입니다. 실제 고객처럼 말투와 길이를 다양하게 하고, 정답은 [규정]으로만 정하세요.
JSON으로만 답하세요: {{"items": [{{"order": {{"상태": "...", "받은날": "YYYY-MM-DD", "상품": "...", "할인율": 0}}, "q": "고객 질문",
"verdict": "가능 | 불가 | 안내 | 상담원", "sources": ["P01"], "reason": "정답의 이유"}}]}}
order에는 답에 필요한 항목만 넣으세요.

[규정]
{policies}"""


def make(theme):
    msg, _ = chat([{"role": "user", "content": PROMPT.format(theme=theme, policies=POLICIES)}])
    return parse_json(msg.content).get("items", [])


old = load_ch04("poc_questions.json") + load("defect_questions.json")
cands = [c for group in parallel(make, THEMES) for c in group]
vec_old, vec_new = embed([i["q"] for i in old]), embed([c["q"] for c in cands])
for n, (c, v) in enumerate(zip(cands, vec_new), 1):
    score, near = max((cosine(v, o), i["id"]) for o, i in zip(vec_old, old))
    c.update(id=f"C{n:02d}", near=near, similarity=round(score, 3))
    print(c["id"], c["verdict"], c["sources"], c["order"], "|", c["q"], "|", c["reason"], "|", near, c["similarity"])
save("exp3_candidates.json", cands)
