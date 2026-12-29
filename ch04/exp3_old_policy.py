"""04-4: 옛 규정이 섞여 있으면 답이 어떻게 달라지는지 확인한다."""
import random

from util import MODEL, as_text, chat, load, load_ch03, matches, parallel, parse_json, save

SYSTEM = """온라인 쇼핑몰 '가상몰'의 상담원입니다. 오늘은 2026-12-29입니다. 아래 [규정]에 근거해서만 답하세요.
근거가 없거나 판단할 수 없으면 추측하지 말고 handoff를 true로 하세요.{extra}
JSON으로만 답하세요: {{"verdict": "가능 | 불가 | 안내", "answer": "고객에게 보낼 답변", "handoff": true 또는 false}}

[규정]
{docs}"""
new, old, questions = load_ch03("policies.json"), load("old_policies.json"), load("changed_questions.json")
unchanged = [d for d in new if d["id"] not in {o["id"] for o in old}]


def tag(docs, day):
    return [{**d, "title": f"{d['title']} (시행일 {day})"} for d in docs]


def shuffled(docs):
    docs = [{**d} for d in docs]
    random.Random(3).shuffle(docs)
    for n, d in enumerate(docs, 1):
        d["id"] = f"문서{n:02d}"  # 번호로 신구를 짐작하지 못하게 한다
    return as_text(docs)


CASES = {
    "현재 규정만": ("", shuffled(new)),
    "옛 규정만": ("", shuffled(unchanged + old)),
    "신구 혼합, 시행일 없음": ("", shuffled(new + old)),
    "신구 혼합, 시행일 표시": ("\n같은 주제의 규정이 여러 개면 시행일이 가장 최근인 것을 따르세요.",
                     shuffled(tag(new, "2026-07-01") + tag(old, "2025-01-01"))),
}
out = {"model": MODEL}
for name, (extra, docs) in CASES.items():
    def run(item):
        msg, u = chat([{"role": "system", "content": SYSTEM.format(extra=extra, docs=docs)},
                       {"role": "user", "content": item["q"]}])
        r = parse_json(msg.content)
        return {"id": item["id"], "ok": matches(item, r), "r": r, "usage": u}
    rows = parallel(run, questions * 3)
    out[name] = rows
    ok, hand = sum(r["ok"] for r in rows), sum(r["r"].get("handoff") is True for r in rows)
    print(f"{name}: 정답 {ok}/{len(rows)}, 상담원 연결 {hand}, 잘못된 안내 {len(rows) - ok - hand}", flush=True)
save("exp3_old_policy.json", out)
