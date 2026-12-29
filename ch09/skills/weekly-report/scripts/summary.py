"""주간 보고서에 쓸 숫자를 계산한다. 사용: python summary.py 자료.md 기준날짜(YYYY-MM-DD)"""
import datetime as dt
import re
import sys
from pathlib import Path


def summary(text, today):
    """예산 합계, 회차별 정답률, 계획 완료일이 지난 작업을 돌려준다."""
    today, lines = dt.date.fromisoformat(today), []
    budget = re.search(r"예산 집행 \(전체 ([\d,]+)만 원\)\n(.+)", text)
    if budget:
        total = int(budget[1].replace(",", ""))
        used = sum(int(v.replace(",", "")) for v in re.findall(r"([\d,]+)만 원", budget[2]))
        lines.append(f"예산 집행 합계 {used:,}만 원 / {total:,}만 원 ({used / total:.1%})")
    for name, n, ok in re.findall(r"(평가 \d+회차): (\d+)문항 중 (\d+)문항 정답", text):
        lines.append(f"{name} 정답률 {ok}/{n} ({int(ok) / int(n):.1%})")
    for issue, task, owner, due, status in re.findall(r"\| (#\d+) \| (.+?) \| (.+?) \| (.+?) \| (.+?) \|", text):
        if status.startswith("완료"):
            continue
        if due == "미정":
            lines.append(f"{issue} {task}: 계획 완료일 미정")
            continue
        month, day = map(int, due.split("-"))
        date = dt.date(today.year + (month < today.month - 6), month, day)
        if date < today:
            lines.append(f"{issue} {task}: 계획보다 {(today - date).days}일 지남 ({status})")
    return "\n".join(lines)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(summary(Path(sys.argv[1]).read_text(encoding="utf-8"), sys.argv[2]))
