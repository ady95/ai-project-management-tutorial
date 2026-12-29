"""09-3: 아주 작은 코딩 에이전트. 규정과 합격 예시 5개를 받고, 예시를 실행한 결과를 보며 최대 4번까지 코드를 고친다. 사용: python exp3_loop.py 모델 [횟수]"""
import json
import sys

from exp3_context import PROMPT
from judge import check, code_of
from util import MODEL, chat, load, parallel, save

model, runs = (sys.argv[1:] + [MODEL, "5"][len(sys.argv) - 1:])[:2]
cases = load("cases.json")
SHOWN = [c for c in cases if c["id"] in ("T06", "T11", "T12", "T23", "T27")]


def run(n):
    msgs = [{"role": "user", "content": PROMPT["context"] + "\n\n[합격 예시]\n" + "\n".join(json.dumps(c, ensure_ascii=False) for c in SHOWN) + "\n코드 블록 하나로만 답하세요."}]
    history = []
    for _ in range(4):
        msg = chat(msgs, model=model)[0]
        code = code_of(msg.content)
        failed = {i: r["got"] for i, r in check(code, SHOWN).items() if not r["ok"]}
        history.append(len(SHOWN) - len(failed))
        if not failed:
            break
        msgs += [{"role": "assistant", "content": msg.content}, {"role": "user", "content": f"실행해 보니 다음 예시가 틀렸습니다. 원인을 찾아 전체 코드를 다시 쓰세요.\n{json.dumps(failed, ensure_ascii=False)}"}]
    return {"n": n, "history": history, "code": code, "hidden": check(code, cases)}


if __name__ == "__main__":
    rows = parallel(run, range(int(runs)))
    save(f"exp3_loop_{model}.json", rows)
    for r in rows:
        print(f"[{model} loop] {r['n']}: 예시 통과 {r['history']}, 숨긴 검사 {sum(h['ok'] for h in r['hidden'].values())}/34", {i: h["got"][:40] for i, h in r["hidden"].items() if not h["ok"]})
