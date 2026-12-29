"""09-3, 09-4: 합격 예시로 미리 보여 준 5개를 빼고, 정말 숨긴 검사 29개로만 다시 센다. (API 불필요)"""
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
SHOWN = {"T06", "T11", "T12", "T23", "T27"}
R = Path(__file__).parent / "results"
for kind, name in (("context", "규정만"), ("loop", "규정과 예시 5개"), ("spec", "명세와 예시 5개")):
    for model in ("gpt-6.1-terra", "gpt-6-luna"):
        f = f"exp3_loop_{model}.json" if kind == "loop" else f"exp3_{model}_{kind}.json"
        rows = json.loads((R / f).read_text(encoding="utf-8"))
        every = [sum(h["ok"] for h in r["hidden"].values()) for r in rows]
        rest = [sum(h["ok"] for i, h in r["hidden"].items() if i not in SHOWN) for r in rows]
        print(f"{name} {model}: 전체 34개 중 {sorted(every)}, 보여 주지 않은 29개 중 {sorted(rest)}")
