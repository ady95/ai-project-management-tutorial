"""03-3, 03-6: 문서 없음 / 전체 문서 / RAG 비교. 사용: python exp3_rag.py [모델이름]"""
import re
import statistics
import sys

from common import MODEL, PolicySearch, as_text, chat, load, parallel, parse_json, save

SYSTEM = """온라인 쇼핑몰 '가상몰'의 상담원입니다. 아래 [규정]에 근거해서만 답하세요.
근거가 없으면 추측하지 말고 handoff를 true로 하세요.
JSON으로만 답하세요: {"verdict": "가능 | 불가 | 안내", "answer": "고객에게 보낼 답변", "handoff": true 또는 false}

[규정]
"""


def grade(item, r):
    if item.get("handoff"):
        return r.get("handoff") is True
    text = r.get("answer", "")
    return (r.get("handoff") is False
            and ("verdict" not in item or r.get("verdict") == item["verdict"])
            and all(re.search(p, text) for p in item.get("must", []))
            and not any(re.search(p, text) for p in item.get("must_not", [])))


if __name__ == "__main__":
    model = sys.argv[1] if len(sys.argv) > 1 else MODEL
    questions, search = load("questions.json"), PolicySearch()
    methods = {"RAG(상위 3개)": lambda q: as_text(search.top(q))}
    if model == MODEL:
        methods = {"문서 없음": lambda q: "(제공된 규정 없음)",
                   "전체 문서": lambda q: as_text(search.docs), **methods}
    out = {}
    for name, context in methods.items():
        def run(item):
            msg, u = chat([{"role": "system", "content": SYSTEM + context(item["q"])},
                           {"role": "user", "content": item["q"]}], model=model)
            r = parse_json(msg.content)
            return {"id": item["id"], "ok": grade(item, r), "r": r, "usage": u}
        rows = parallel(run, questions)
        out[name] = rows
        ans = [r["ok"] for r, q in zip(rows, questions) if not q.get("handoff")]
        non = [r["ok"] for r, q in zip(rows, questions) if q.get("handoff")]
        secs = sorted(r["usage"]["sec"] for r in rows)
        print(f"[{model}] {name}: 답할 질문 {sum(ans)}/{len(ans)}, 넘길 질문 {sum(non)}/{len(non)}, "
              f"평균 입력 {statistics.mean(r['usage']['in'] for r in rows):.0f} 출력 "
              f"{statistics.mean(r['usage']['out'] for r in rows):.0f} 토큰, 중앙값 {statistics.median(secs):.1f}초, 최대 {secs[-1]:.1f}초")
        for r in rows:
            if not r["ok"] and name != "문서 없음":
                print("   오답", r["id"], r["r"])
    save(f"exp3_{model}.json", out)
