"""AI가 쓴 코드를 검사한다. 허용한 모듈만 쓰는지 확인한 뒤, 임시 폴더의 별도 프로세스에서 10초 제한으로 실행한다.
이 검사는 실습용 안전장치이며 완전한 격리가 아니다. 실제 업무에서는 컨테이너처럼 분리된 환경에서 실행한다."""
import ast
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ALLOWED = {"datetime", "typing", "calendar", "functools", "math", "enum", "collections", "dataclasses", "itertools", "__future__", "rules"}
BANNED = {"open", "exec", "eval", "compile", "__import__", "input", "globals", "breakpoint", "getattr", "setattr"}
RUNNER = """
import datetime as d, json, sys
sys.path.insert(0, sys.argv[1])
import rules
def parse(v):
    if isinstance(v, str) and v[:2] == "20":
        return d.datetime.fromisoformat(v) if "T" in v else d.date.fromisoformat(v)
    return v
out = {}
for c in json.load(sys.stdin):
    try:
        got = getattr(rules, c["fn"])(*[parse(a) for a in c["args"]])
        got = got.isoformat()[:10] if isinstance(got, d.date) else got
        out[c["id"]] = {"ok": got == c["want"] and type(got) == type(c["want"]), "got": repr(got)}
    except Exception as e:
        out[c["id"]] = {"ok": False, "got": type(e).__name__ + ": " + str(e)[:80]}
print(json.dumps(out))
"""


def code_of(text):
    blocks = re.findall(r"```(?:python)?\s*\n(.*?)```", text or "", re.S)
    return max(blocks, key=len) if blocks else (text or "")


def unsafe(code, extra=()):
    """허용하지 않은 모듈이나 함수를 쓰면 그 이름을 돌려준다."""
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return f"문법 오류: {e.msg}"
    for n in ast.walk(tree):
        names = [a.name for a in n.names] if isinstance(n, ast.Import) else [n.module or ""] if isinstance(n, ast.ImportFrom) else []
        bad = [m for m in names if m.split(".")[0] not in ALLOWED | set(extra)]
        if isinstance(n, ast.Name) and n.id in BANNED:
            bad.append(n.id)
        if isinstance(n, ast.Attribute) and n.attr.startswith("__"):
            bad.append(n.attr)
        if bad:
            return "허용하지 않은 사용: " + ", ".join(bad)
    return ""


def _run(files, script, args=(), stdin=""):
    with tempfile.TemporaryDirectory() as d:
        for name, text in {**files, "_run.py": script}.items():
            Path(d, name).write_text(text, encoding="utf-8")
        try:
            return subprocess.run([sys.executable, "-I", "-X", "utf8", str(Path(d, "_run.py")), d, *args], input=stdin, cwd=d,
                                  capture_output=True, text=True, encoding="utf-8", timeout=10)
        except subprocess.TimeoutExpired:
            return None


def check(code, cases):
    """검사마다 통과 여부와 실제 값을 돌려준다."""
    reason = unsafe(code)
    p = None if reason else _run({"rules.py": code}, RUNNER, stdin=json.dumps(cases, ensure_ascii=True))
    if p is None or p.returncode:
        return {c["id"]: {"ok": False, "got": reason or "시간 초과" if p is None else p.stderr[-200:]} for c in cases}
    return json.loads(p.stdout)


def run_tests(code, tests):
    """AI가 쓴 테스트 함수(test_로 시작)를 하나씩 실행해 통과 수를 센다."""
    if unsafe(code) or unsafe(tests, ["unittest"]):
        return {"passed": 0, "total": 0, "error": unsafe(code) or unsafe(tests, ["unittest"])}
    script = """
import inspect, json, sys
sys.path.insert(0, sys.argv[1])
import test_rules as t
fns = [v for k, v in vars(t).items() if k.startswith("test") and callable(v) and not (inspect.signature(v).parameters and not hasattr(v, "__wrapped__"))]
failed = []
for f in fns:
    try:
        f()
    except Exception as e:
        failed.append(f.__name__ + ": " + type(e).__name__ + " " + str(e)[:80])
print(json.dumps({"passed": len(fns) - len(failed), "total": len(fns), "failed": failed}))
"""
    p = _run({"rules.py": code, "test_rules.py": tests}, script)
    return json.loads(p.stdout) if p and p.returncode == 0 else {"passed": 0, "total": 0, "error": p.stderr[-300:] if p else "시간 초과"}
