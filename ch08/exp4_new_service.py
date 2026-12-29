"""08-4: 규정에 없는 새 서비스 문의가 들어왔을 때의 답변과, 기존 질문과의 거리를 잰다."""
import sys

from util import ch06, golden, load, parallel, save

sys.path.insert(0, str(ch06.HERE.parent / "ch03"))
from common import cosine, embed  # noqa: E402

items = load("new_service.json")
by_id = {i["id"]: i for i in items}
rows = parallel(lambda i: ch06.answer(i), items * 3)
known, fresh = embed([i["q"] for i in golden]), embed([i["q"] for i in items])
near_new = [max(cosine(v, k) for k in known) for v in fresh]
near_old = [max(cosine(v, k) for j, k in enumerate(known) if j != n) for n, v in enumerate(known)]
save("exp4_new_service.json", {"rows": rows, "near_new": near_new, "near_old": near_old})
print(f"상담원에게 넘김 {sum(r['r'].get('handoff') is True for r in rows)}/{len(rows)}")
for r in rows:
    if r["r"].get("handoff") is not True:
        print("  직접 답함:", r["id"], by_id[r["id"]]["q"], "=>", r["r"].get("answer"))
print("가장 가까운 기존 질문과의 유사도")
for t in (0.60, 0.65, 0.70):
    print(f"  {t} 미만: 새 서비스 문의 {sum(s < t for s in near_new)}/{len(near_new)}, 기존 문의 {sum(s < t for s in near_old)}/{len(near_old)}")
