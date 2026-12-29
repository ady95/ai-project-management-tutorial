"""07-1: 대화가 길어질수록 한 번 답하는 데 드는 토큰이 얼마나 늘어나는지 잰다."""
import json

from util import MODEL, chat, ch06, parallel, save

SYSTEM = ch06.BASE + "고객에게 보낼 답변만 쓰세요.\n"
DIALOGS = [
    ({"상태": "배송완료", "받은날": "2026-12-24", "상품": "니트", "할인율": 10},
     ["니트가 생각보다 얇아요. 반품되나요?", "배송비는 얼마예요?", "교환으로 하면요?", "큰 사이즈 재고가 없으면 어떻게 돼요?",
      "그럼 반품할게요. 돈은 언제 들어와요?", "언제까지 신청해야 해요?"]),
    ({"상태": "배송중", "배송예정일": "2026-12-22", "예정일_초과_영업일": 4, "지연사유": "물류센터 혼잡"},
     ["택배가 왜 안 와요?", "보상은 없어요?", "포인트는 얼마예요?", "주소를 바꿀 수 있어요?", "왜 안 되는데요?", "알겠어요. 다음 주문 때 배송비 무료 기준은요?"]),
    ({"상태": "배송완료", "받은날": "2026-12-26", "상품": "머그컵", "주문금액": 40000},
     ["컵이 깨져서 왔어요.", "사진은 몇 장 필요해요?", "배송비는 제가 내요?", "언제까지 신청하면 돼요?", "환불은 며칠 걸려요?", "포인트로 결제한 건요?"]),
]


def run(dialog):
    order, questions = dialog
    msgs = [{"role": "system", "content": f"{SYSTEM}\n[주문 정보]\n{json.dumps(order, ensure_ascii=False)}\n\n[규정]\n{ch06.POLICIES}"}]
    rows = []
    for q in questions:
        msgs.append({"role": "user", "content": q})
        msg, u = chat(msgs)
        msgs.append({"role": "assistant", "content": msg.content})
        rows.append({"q": q, "answer": msg.content, "usage": u})
    return rows


out = parallel(run, DIALOGS, workers=3)
save("exp1_turns.json", {"model": MODEL, "dialogs": out})
total = 0
for n in range(6):
    i, o = (sum(d[n]["usage"][k] for d in out) / len(out) for k in ("in", "out"))
    total += i
    print(f"{n + 1}번째 답변: 입력 {i:.0f}, 출력 {o:.0f}토큰, 입력 누적 {total:.0f}")
