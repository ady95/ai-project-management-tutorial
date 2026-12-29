"""09-2, 09-5: 같은 자료로 주간 보고서를 쓰게 하고 사실 8가지를 확인한다. 사용: python exp2_report.py simple|rules|skill_v1|skill [횟수] [week|week2]
simple: 한 줄 요청 / rules: 원칙을 함께 줌 / skill: skills/weekly-report의 지시와 계산 결과를 줌 (skill_v1은 고치기 전 지시). 채점은 기준표를 가진 LLM이 한다."""
import importlib.util
import json
import re
import statistics
import sys

from util import HERE, chat, load, parallel, parse_json, save

how, runs, source = (sys.argv[1:] + ["simple", "6", "week"][len(sys.argv) - 1:])[:3]
WEEK, RUBRIC = (HERE / f"data/{source}.md").read_text(encoding="utf-8"), load(f"{source}_rubric.json")
TODAY = {"week": "2026-12-28", "week2": "2027-01-11"}[source]
SKILL = (HERE / ("data/weekly_skill_v1.md" if how == "skill_v1" else "skills/weekly-report/SKILL.md")).read_text(encoding="utf-8")
_spec = importlib.util.spec_from_file_location("summary", HERE / "skills/weekly-report/scripts/summary.py")
script = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(script)
HEADINGS = re.findall(r"^## (.+)$", SKILL.split("```")[1], re.M)
ASK = f"오늘은 {TODAY}입니다. 아래 자료로 이번 주 AI 프로젝트 주간 보고서를 작성해 주세요."
RULES = """
- 대화의 말보다 작업 상태와 시험 기록을 믿으세요. 둘이 다르면 다르다고 적으세요.
- 사실마다 (자료 1)처럼 출처를 적으세요.
- 확정되지 않은 날짜는 미확정으로, 자료에 없는 것은 자료 없음으로 적으세요.
- 결정이 필요한 일은 누가 언제까지 무엇을 정해야 하는지 적으세요."""
PROMPT = {"simple": ASK, "rules": ASK + RULES}.get(how) or f"{SKILL}\n\n{ASK}\n\n[scripts/summary.py 실행 결과]\n{script.summary(WEEK, TODAY)}"
JUDGE = """주간 보고서가 아래 항목을 만족하는지 하나씩 판정하세요. 보고서에 실제로 적힌 문장만 근거로 삼으세요.
JSON으로만 답하세요: {"F1": {"ok": true 또는 false, "quote": "근거 문장"}, ...}
"""


def run(n):
    msg, u = chat([{"role": "user", "content": f"{PROMPT}\n\n{WEEK}"}])
    grade = parse_json(chat([{"role": "system", "content": JUDGE + json.dumps(RUBRIC, ensure_ascii=False)}, {"role": "user", "content": msg.content}])[0].content)
    heads = [re.sub(r"[*#\d.]", "", h).strip() for h in re.findall(r"^#+ (.+)$", msg.content, re.M)]
    return {"n": n, "report": msg.content, "grade": grade, "same_form": [h for h in heads if h in HEADINGS] == HEADINGS, "headings": heads, "usage": u}


rows = parallel(run, range(int(runs)))
save(f"exp2_report_{how}{'_week2' if source == 'week2' else ''}.json", rows)
ok = {f["id"]: sum(r["grade"].get(f["id"], {}).get("ok") is True for r in rows) for f in RUBRIC}
print(f"[{how} {source}] 사실 확인 {sum(ok.values())}/{len(rows) * len(RUBRIC)} {ok}, 정한 형식과 같음 {sum(r['same_form'] for r in rows)}/{len(rows)}, "
      f"길이 {min(len(r['report']) for r in rows)}~{max(len(r['report']) for r in rows)}자, 입력 {statistics.mean(r['usage']['in'] for r in rows):.0f}토큰, {statistics.mean(r['usage']['sec'] for r in rows):.0f}초")
