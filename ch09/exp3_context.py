"""09-3, 09-4: 같은 개발 과제를 자료 없이(ask), 규정과 함께(context), 규정과 명세를 함께(spec) 맡긴다. 사용: python exp3_context.py 모델 조건 [횟수]"""
import sys

from judge import check, code_of, run_tests
from util import HERE, MODEL, ch06, chat, load, parallel, save

model, level_name, runs = (sys.argv[1:] + [MODEL, "context", "5"][len(sys.argv) - 1:])[:3]
INTERFACE, SPEC = [(HERE / "data" / n).read_text(encoding="utf-8") for n in ("interface.md", "spec.md")]
PROMPT = {"ask": "쇼핑몰 규정에 맞게 날짜와 배송비를 계산하는 코드를 만들어 주세요.\n" + INTERFACE}
PROMPT["context"] = PROMPT["ask"] + "\n[쇼핑몰 규정]\n" + ch06.POLICIES
PROMPT["spec"] = PROMPT["context"] + "\n\n" + SPEC
cases = load("cases.json")


def run(job):
    level, n = job
    msgs = [{"role": "user", "content": PROMPT[level] + "\n코드 블록 하나로만 답하세요."}]
    msg, u = chat(msgs, model=model)
    code = code_of(msg.content)
    msgs += [{"role": "assistant", "content": msg.content},
             {"role": "user", "content": "이 코드가 맞는지 확인하는 테스트를 작성하세요. test_로 시작하는 함수 안에서 assert를 쓰고, `import rules`로 불러오세요. 테스트 함수 하나에 한 가지만 확인하세요. 코드 블록 하나로만 답하세요."}]
    tests = code_of(chat(msgs, model=model)[0].content)
    return {"level": level, "n": n, "code": code, "tests": tests, "hidden": check(code, cases), "own": run_tests(code, tests), "usage": u}


if __name__ == "__main__":
    rows = parallel(run, [(lv, n) for lv in [level_name] for n in range(int(runs))])
    save(f"exp3_{model}_{level_name}.json", rows)
    kind = {c["id"]: c["kind"] for c in cases}
    for lv in [level_name]:
        mine = [r for r in rows if r["level"] == lv]
        for k in ("분명", "해석"):
            hit = [r["hidden"][i]["ok"] for r in mine for i in kind if kind[i] == k]
            print(f"[{model} {lv}] {k} {sum(hit)}/{len(hit)}", end="  ")
        print("모두 통과한 코드", sum(all(h["ok"] for h in r["hidden"].values()) for r in mine), "/", len(mine))
        for r in mine:
            print(f"   {r['n']}: 숨긴 검사 {sum(h['ok'] for h in r['hidden'].values())}/34, 자기 테스트 {r['own']['passed']}/{r['own']['total']} {r['own'].get('error', '')[:80]}",
                  "틀림:", {i: h["got"][:30] for i, h in r["hidden"].items() if not h["ok"]} if lv != "ask" else "", r["own"].get("failed", [])[:4])
