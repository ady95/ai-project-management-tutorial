"""09-6: 같은 프로젝트 상태를 AI 없이 규칙으로만 점검한다. (API 불필요)"""
from util import load

P = load("project.json")
found = {}
for i in P["issues"]:
    if i["status"] != "완료" and i["due"] and i["due"] < P["today"]:
        found[i["id"]] = "계획일이 지남"
    if i["status"] != "완료" and (not i["owner"] or not i["due"]):
        found[i["id"]] = "담당자나 기한이 없음"
for m in P["metrics"]:
    if (m["value"] > m["limit"]) if m["direction"] == "이하" else (m["value"] < m["limit"]):
        found[m["id"]] = f"{m['name']} {m['value']} (기준 {m['limit']} {m['direction']})"
print(f"찾은 문제 {len(found)}/{len(P['expected'])}")
for k, why in found.items():
    print(f"  {k}: {why}")
print("규칙이 놓친 문제:", {k: v for k, v in P["expected"].items() if k not in found})
