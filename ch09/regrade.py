"""저장한 결과를 지금의 기준으로 다시 채점한다. 보고서와 코드는 새로 만들지 않는다. 사용: python regrade.py code|docs [파일 이름에 들어갈 글자]"""
import json
import sys

from judge import check, run_tests
from util import HERE, chat, load, load_result, parallel, parse_json, save

if sys.argv[1] == "code":
    for path in sorted((HERE / "results").glob("exp3_gpt*.json")):
        rows = load_result(path.name)
        for r in rows:
            r["hidden"], r["own"] = check(r["code"], load("cases.json")), run_tests(r["code"], r["tests"])
        save(path.name, rows)
        print(path.stem, [(sum(h["ok"] for h in r["hidden"].values()), f"{r['own']['passed']}/{r['own']['total']}", r["own"].get("error", r["own"].get("failed", ""))) for r in rows])
else:
    jobs = [(p.name, "report" if "report" in p.name else "review") for p in sorted((HERE / "results").glob("exp2_re*.json")) if (sys.argv + [""])[2] in p.name]

    def grade(job):
        name, key, i = job
        rubric = load("prd_rubric.json" if key == "review" else "week2_rubric.json" if "week2" in name else "week_rubric.json")
        ask = f"""아래 글이 각 항목을 만족하는지 하나씩 판정하세요. 글에 실제로 적힌 문장만 근거로 삼으세요.
JSON으로만 답하세요: {{"{rubric[0]['id']}": {{"ok": true 또는 false, "quote": "근거 문장"}}, ...}}\n""" + json.dumps(rubric, ensure_ascii=False)
        return parse_json(chat([{"role": "system", "content": ask}, {"role": "user", "content": load_result(name)[i][key]}])[0].content)

    flat = [(n, k, i) for n, k in jobs for i in range(len(load_result(n)))]
    grades = dict(zip(flat, parallel(grade, flat)))
    for n, k in jobs:
        rows = load_result(n)
        for i, r in enumerate(rows):
            r["grade"] = grades[n, k, i]
        save(n, rows)
        ids = list(rows[0]["grade"])
        ok = {x: sum(r["grade"].get(x, {}).get("ok") is True for r in rows) for x in ids}
        print(n, f"{sum(ok.values())}/{len(rows) * len(ids)}", ok)
