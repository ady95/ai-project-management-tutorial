"""08-5: 두 모델의 판정이 갈린 질문만 골라 사람이 볼 목록을 만든다. (API 불필요, 저장된 결과 사용) 사용: python shadow.py 지금모델 새모델"""
import sys

from util import ch06, load_result

now, new = sys.argv[1:3]
total = diff = 0
wins = {now: 0, new: 0, "둘 다 정답": 0, "둘 다 오답": 0}


def sign(r):
    return "연결" if r["r"].get("handoff") is True else r["r"].get("verdict")


pairs = [(ch06.load_result(f"exp6_{now}_{n}.json"), ch06.load_result(f"exp6_{new}_{n}.json")) for n in (1, 2)]
pairs += [(load_result(f"exp5_{now}_v2_fresh_{n}.json"), load_result(f"exp5_{new}_v2_fresh_{n}.json")) for n in (1, 2)]
for a_rows, b_rows in pairs:
    b_by = {r["id"]: r for r in b_rows}
    for a in a_rows:
        b = b_by[a["id"]]
        total += 1
        same = sign(a) == sign(b)
        diff += not same
        ok = (a["outcome"] == "정답", b["outcome"] == "정답")
        if not same:
            wins[{(True, False): now, (False, True): new, (True, True): "둘 다 정답", (False, False): "둘 다 오답"}[ok]] += 1
        elif ok[0] != ok[1]:
            print("  판정은 같지만 채점이 다름:", a["id"], a["outcome"], "/", b["outcome"])
        if not same:
            print("  갈림:", a["id"], sign(a), a["outcome"], "/", sign(b), b["outcome"])
print(f"{total}건 중 판정이 갈린 질문 {diff}건, 갈린 질문에서 정답인 쪽 {wins}")
