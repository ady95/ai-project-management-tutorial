"""09-3, 09-4: 코딩 에이전트에게 보여 주지 않는 검사 34개를 만든다. kind가 '해석'이면 규정만으로는 답이 정해지지 않는 경우다."""
import json
from pathlib import Path

C = []


def add(kind, fn, args, want):
    C.append({"id": f"T{len(C) + 1:02}", "kind": kind, "fn": fn, "args": args, "want": want})


def item(category="일반", opened=False, discount=0, gold=False, free_used=False):
    return {"category": category, "opened": opened, "discount": discount, "gold": gold, "free_used": free_used}


for kind, paid, want in [("분명", "2026-12-22T13:00", "2026-12-22"), ("해석", "2026-12-22T14:00", "2026-12-22"), ("분명", "2026-12-22T14:30", "2026-12-23"),
                         ("분명", "2026-12-19T10:00", "2026-12-21"), ("분명", "2026-12-18T16:00", "2026-12-21"), ("분명", "2026-12-24T15:00", "2026-12-28"),
                         ("분명", "2026-12-25T10:00", "2026-12-28"), ("분명", "2026-12-31T15:00", "2027-01-04")]:
    add(kind, "ship_date", [paid], want)
for expected, today, disaster, want in [("2026-12-15", "2026-12-18", False, 0), ("2026-12-15", "2026-12-21", False, 2000), ("2026-12-22", "2026-12-28", False, 0),
                                        ("2026-12-22", "2026-12-29", False, 2000), ("2026-12-14", "2026-12-29", True, 0), ("2026-12-30", "2026-12-29", False, 0)]:
    add("분명", "delay_points", [expected, today, disaster], want)
for kind, received, reason, it, want in [
    ("분명", "2026-12-24", "변심", item(), 6400), ("분명", "2026-12-19", "변심", item(), 6400), ("분명", "2026-12-18", "변심", item(), None),
    ("분명", "2026-12-27", "변심", item("속옷"), None), ("분명", "2026-12-27", "변심", item("향수", opened=True), None), ("분명", "2026-12-27", "변심", item("향수"), 6400),
    ("분명", "2026-12-27", "변심", item("주문 제작"), None), ("분명", "2026-12-24", "변심", item(discount=50), 6400), ("분명", "2026-12-23", "변심", item(discount=50), None),
    ("분명", "2026-12-20", "변심", item(discount=49), 6400), ("분명", "2026-12-24", "변심", item(gold=True), 0), ("분명", "2026-12-24", "변심", item(gold=True, free_used=True), 6400),
    ("분명", "2026-12-22", "변심", item("해외 직구"), 25000), ("분명", "2026-12-21", "변심", item("해외 직구"), None), ("해석", "2026-12-24", "변심", item("해외 직구", gold=True), 25000),
    ("해석", "2026-12-23", "변심", item("해외 직구", discount=60), None), ("분명", "2026-11-14", "불량", item(), 0), ("분명", "2026-11-13", "불량", item(), None),
    ("분명", "2026-12-10", "불량", item("속옷", discount=70), 0), ("해석", "2026-12-10", "불량", item("해외 직구"), 0)]:
    add(kind, "return_fee", [received, "2026-12-29", reason, it], want)
Path(__file__).with_name("data").joinpath("cases.json").write_text("[\n" + ",\n".join(json.dumps(c, ensure_ascii=False) for c in C) + "\n]\n", encoding="utf-8")
print(len(C), "개, 해석이 필요한 검사", sum(c["kind"] == "해석" for c in C), "개")
