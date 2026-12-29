"""06-4: 답변을 만들기 전에 검색이 필요한 규정을 찾는지 따로 평가한다. (임베딩 API만 사용)"""
from util import PolicySearch, load, save

items, search = [i for i in load("golden.json") if i["sources"]], PolicySearch()


def with_order(item):
    """질문에 주문 정보의 상품과 할인율, 회원등급을 덧붙인다."""
    extra = [f"{k} {v}" for k, v in item["order"].items() if k in ("상품", "할인율", "회원등급", "상태") and v]
    return " ".join([item["q"], *extra])


out = {}
for name, query in {"질문만으로 검색": lambda i: i["q"], "주문 정보를 덧붙여 검색": with_order}.items():
    ranks = {i["id"]: [d["id"] for d in search.top(query(i), 14)] for i in items}
    out[name] = ranks
    print(name)
    for k in (1, 3, 5, 8):
        hit = [i["id"] for i in items if set(i["sources"]) <= set(ranks[i["id"]][:k])]
        print(f"  상위 {k}개: 필요한 규정을 모두 찾음 {len(hit)}/{len(items)} ({len(hit) / len(items):.1%})")
    print("  상위 3개에서 놓친 질문")
    for i in items:
        if not set(i["sources"]) <= set(ranks[i["id"]][:3]):
            print("   ", i["id"], i["q"], "필요", i["sources"], "검색", ranks[i["id"]][:3])
save("exp4_retrieval.json", out)
