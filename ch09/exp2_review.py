"""09-2: 문제 8개를 넣은 PRD를 검토하게 하고 몇 개를 찾는지 센다. 사용: python exp2_review.py simple|skill [횟수]"""
import json
import sys

from util import HERE, chat, load, parallel, parse_json, save

how, runs = (sys.argv[1:] + ["simple", "6"][len(sys.argv) - 1:])[:2]
PRD, RUBRIC = (HERE / "data/prd_defects.md").read_text(encoding="utf-8"), load("prd_rubric.json")
PROMPT = "아래 AI PRD를 검토하고 문제점을 알려 주세요." if how == "simple" else (HERE / "skills/prd-review/SKILL.md").read_text(encoding="utf-8")
JUDGE = """PRD 검토 의견이 아래 문제를 지적했는지 하나씩 판정하세요. 의견에 실제로 적힌 문장만 근거로 삼으세요.
JSON으로만 답하세요: {"D1": {"ok": true 또는 false, "quote": "근거 문장"}, ..., "count": 의견이 지적한 문제의 전체 개수}
"""


def run(n):
    msg, u = chat([{"role": "user", "content": f"{PROMPT}\n\n{PRD}"}])
    grade = parse_json(chat([{"role": "system", "content": JUDGE + json.dumps(RUBRIC, ensure_ascii=False)}, {"role": "user", "content": msg.content}])[0].content)
    return {"n": n, "review": msg.content, "grade": grade, "usage": u}


rows = parallel(run, range(int(runs)))
save(f"exp2_review_{how}.json", rows)
ok = {f["id"]: sum(r["grade"].get(f["id"], {}).get("ok") is True for r in rows) for f in RUBRIC}
print(f"[{how}] 찾은 문제 {sum(ok.values())}/{len(rows) * len(RUBRIC)} {ok}, 지적한 전체 개수 {[r['grade'].get('count') for r in rows]}, 길이 {[len(r['review']) for r in rows]}자")
