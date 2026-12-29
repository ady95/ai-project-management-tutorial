"""10-6: 문서끼리 이어지는지 확인한다. (API 불필요)
요구사항과 위험의 번호가 뒤쪽 문서에 다시 나오는지, 사업 효과 숫자가 계산 결과와 같은지 본다."""
import re
import sys
from pathlib import Path

from roi import P, effect

DOCS = {p.name[:2]: p.read_text(encoding="utf-8") for p in sorted((Path(__file__).parent / "docs").glob("*.md"))}
# 번호를 정의한 문서 → 답이 있어야 하는 문서
RULES = [("03", r"\b[FQN]-\d+\b", ["06", "08", "12"], "요구사항의 결과"), ("10", r"\bR-\d+\b", ["13"], "위험을 살피는 운영 업무")]
missing = []
for source, pattern, targets, name in RULES:
    ids = sorted(set(re.findall(pattern, DOCS[source])))
    lost = [i for i in ids if not any(re.search(rf"\b{i}\b", DOCS.get(t, "")) for t in targets)]
    print(f"{name}: {len(ids) - len(lost)}/{len(ids)} 연결됨, 끊긴 번호 {lost}")
    missing += lost
    unknown = sorted({i for t in DOCS for i in re.findall(pattern, DOCS[t])} - set(ids))
    if unknown:
        print(f"  정의한 적 없는 번호 {unknown}")
        missing += unknown


def won(value):
    man, rest = divmod(round(value / 1000), 10)
    return f"{man}만 {rest}천 원" if rest else f"{man}만 원"


for (name, s), docs in zip(P["시점"].items(), (["02"], ["02", "14"], ["14"])):
    value = won(effect(s["해결률"], s["인계 분"], s["월 운영비"])["월 순효과"])
    for d in docs:
        ok = value in DOCS[d]
        print(f"{name} 월 순효과 {value}: {d}번 문서 {'일치' if ok else '없음'}")
        if not ok:
            missing.append(f"{d}번 문서의 {value}")
sys.exit(1 if missing else 0)
