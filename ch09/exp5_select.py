"""09-5: 스킬의 설명(description)만 보고 맞는 스킬을 고르는지 확인한다. 실제 도구의 선택 과정을 단순하게 흉내 낸 실험이다. 사용: python exp5_select.py vague|specific 모델 [반복]"""
import json
import sys

from util import MODEL, chat, load, parallel, parse_json, save

how, model, runs = (sys.argv[1:] + ["specific", MODEL, "3"][len(sys.argv) - 1:])[:3]
SYSTEM = "사용할 수 있는 스킬 목록입니다.\n" + "\n".join(f"- {k}: {v}" for k, v in load("skills.json")[how].items()) + """
사용자의 요청에 맞는 스킬 하나를 고르세요. 맞는 것이 없으면 none을 고르세요. JSON으로만 답하세요: {"skill": "이름 또는 none"}"""


def run(job):
    q, want = job
    got = parse_json(chat([{"role": "system", "content": SYSTEM}, {"role": "user", "content": q}], model=model)[0].content).get("skill")
    return {"q": q, "want": want, "got": got}


rows = parallel(run, load("requests.json") * int(runs))
save(f"exp5_select_{how}_{model}.json", rows)
print(f"[{model} {how}] {sum(r['got'] == r['want'] for r in rows)}/{len(rows)}")
for key in dict.fromkeys((r["q"], r["want"], r["got"]) for r in rows if r["got"] != r["want"]):
    print("  ", json.dumps(key, ensure_ascii=False), sum((r["q"], r["want"], r["got"]) == key for r in rows))
