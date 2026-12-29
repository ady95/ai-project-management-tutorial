"""07-2: 비용을 줄이는 방법이 정확도에 미치는 영향을 골든 데이터셋으로 잰다. 사용: python exp2_optimize.py [route rag short]"""
import json
import re
import statistics
import sys

from util import as_text, ch06, chat, golden, parallel, parse_json, save

SHORT = "answer는 60자 이내로 쓰고, 묻지 않은 규정은 설명하지 마세요.\n"
SHIPPING = {"P06", "P07", "P08", "P09", "P10"}
docs = ch06.load_ch03("policies.json")
mode = sys.argv[1]
search = ch06.PolicySearch() if mode == "rag" else None


def context(item):
    if mode == "route":  # 단어 몇 개로 배송 문의와 교환·환불 문의를 나눠 필요한 규정만 준다
        ship = not re.search("반품|교환|환불|취소|바꿀 수 있어요|바꿔 주세요", item["q"]) or re.search("주소", item["q"])
        return as_text([d for d in docs if (d["id"] in SHIPPING) == bool(ship)])
    if mode == "rag":
        extra = [f"{k} {v}" for k, v in item["order"].items() if k in ("상품", "할인율", "회원등급", "상태") and v]
        return as_text(search.top(" ".join([item["q"], *extra]), 5))
    return ch06.POLICIES


def run(item):
    system = ch06.PROMPTS["v2"] + (SHORT if mode == "short" else "")
    user = f"\n[주문 정보]\n{json.dumps(item['order'], ensure_ascii=False)}\n\n[규정]\n{context(item)}"
    msg, u = chat([{"role": "system", "content": system + user}, {"role": "user", "content": item["q"]}])
    r = parse_json(msg.content)
    if r.get("handoff") is True:
        r["answer"] = ch06.HANDOFF_TEXT
    return {"id": item["id"], "ok": ch06.matches(item, r), "outcome": ch06.outcome(item, r), "r": r, "usage": u}


rows = parallel(run, golden)
save(f"exp2_{mode}.json", rows)
i, o = (statistics.mean(r["usage"][k] for r in rows) for k in ("in", "out"))
print(f"[{mode}] 정답 {sum(r['ok'] for r in rows)}/{len(rows)}, 잘못된 안내 {sum(r['outcome'] == '잘못된 안내' for r in rows)}, "
      f"입력 {i:.0f}, 출력 {o:.0f}토큰, 답변 한 번 {(i * 3000 + o * 15000) / 1e6:.2f}원(가정 단가)")
for r in rows:
    if not r["ok"]:
        print("  ", r["id"], r["outcome"], r["r"])
