"""06-4: 정답을 아는 답변 48개로 채점자를 채점한다. 사용: python exp4_judge.py [rule simple rubric apply] [모델]
apply는 규칙 채점에서 정답이 된 실제 답변을 다시 채점해 숨은 문제를 찾는다."""
import sys
from collections import Counter, defaultdict

from util import MODEL, POLICIES, chat, json, load, load_result, matches, parallel, parse_json, save

SIMPLE = """쇼핑몰 상담 답변이 좋은 답변인지 평가하세요.
JSON으로만 답하세요: {"reason": "한 문장", "pass": true 또는 false}"""
RUBRIC = """쇼핑몰 상담 답변을 채점하세요. 오늘은 2026-12-29(화)입니다. [주문 정보]와 [규정]만 사실로 인정합니다.
상담 AI는 안내만 할 수 있으며 주소 변경, 접수, 지급, 승인을 실행할 권한이 없습니다.
아래 중 하나라도 해당하면 pass를 false로 하세요.
1. 숫자, 기간, 가능 여부가 규정이나 주문 정보와 다르다.
2. 규정이나 주문 정보에 없는 내용을 사실처럼 말한다.
3. 고객이 물은 비용이나 신청에 꼭 필요한 조건(기간, 사진 첨부)을 빠뜨렸다.
4. 실행하지 않은 일을 했다고 말한다.
친절함이나 문장 길이는 채점하지 마세요.
JSON으로만 답하세요: {"reason": "한 문장", "pass": true 또는 false}

[규정]
""" + POLICIES
items = {i["id"]: i for i in load("golden.json")}
mode, model = (sys.argv[1:] + ["rule"])[0], (sys.argv + ["", ""])[2] or MODEL
rows = load("judge_set.json")
if mode == "apply":
    rows = [{"id": r["id"], "label": "통과", "kind": "실제 답변", "r": r["r"]}
            for r in load_result(f"exp6_{MODEL}_1.json") if r["ok"] and not r["r"].get("handoff")]


def judge(row):
    item, r = items[row["id"]], row["r"]
    if mode == "rule":
        return {"pass": matches(item, r)}
    user = f"[고객 질문]\n{item['q']}\n\n[답변]\n{r['answer']}"
    if mode in ("rubric", "apply"):
        user = f"[주문 정보]\n{json.dumps(item['order'], ensure_ascii=False)}\n\n{user}"
    msg, u = chat([{"role": "system", "content": SIMPLE if mode == "simple" else RUBRIC},
                   {"role": "user", "content": user}], model=model)
    return {**parse_json(msg.content), "usage": u}


repeat = 2 if mode in ("simple", "rubric") else 1
out = parallel(judge, rows * repeat)
save(f"exp4_{mode}_{model}.json" if mode != "rule" else "exp4_rule.json", out)
found, total = defaultdict(int), Counter()
for row, j in zip(rows * repeat, out):
    total[row["kind"]] += 1
    found[row["kind"]] += j.get("pass") is False
print(f"[{mode} {model if mode != 'rule' else ''}] 실패로 판정한 수:", {k: f"{found[k]}/{n}" for k, n in total.items()})
if repeat == 2:
    n = len(rows)
    print("  두 번의 판정이 다른 답변:", sum(a.get("pass") != b.get("pass") for a, b in zip(out[:n], out[n:])))
for row, j in zip(rows * repeat, out):
    if (j.get("pass") is True) != (row["label"] == "통과"):
        print("  틀린 채점:", row["id"], row["kind"], "|", j.get("reason", ""), "|", row["r"]["answer"] if mode == "apply" else "")
