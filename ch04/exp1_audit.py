"""04-2: 상담 이력의 결함을 찾고, 평가에 쓸 수 있는 건수를 센다."""
import csv
import json
import random
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
DATA = Path(__file__).parent / "data"
rows = list(csv.DictReader(open(DATA / "logs.csv", encoding="utf-8-sig")))
truth = json.loads((DATA / "logs_truth.json").read_text(encoding="utf-8"))
RULE_DATE = "2026-07-01"  # 현재 규정의 시행일
PHONE = re.compile(r"01\d-\d{3,4}-\d{4}")

unique = list({r["상담ID"]: r for r in rows}.values())
print(f"전체 {len(rows)}행, 중복 제거 후 {len(unique)}건 (중복 {len(rows) - len(unique)}행)")
print(f"결과 누락 {sum(not r['결과'] for r in unique)}건")
print(f"현재 규정 시행 전 상담 {sum(r['날짜'] < RULE_DATE for r in unique)}건")

found = {r["상담ID"] for r in unique if PHONE.search(r["문의"])}
plain, odd = set(truth["pii_plain"]), set(truth["pii_odd"])
print(f"전화번호 규칙으로 찾은 개인정보 {len(found)}건 / 실제 {len(plain | odd)}건 (놓침 {len((plain | odd) - found)}건)")

random.seed(7)
sample = random.sample(unique, 100)
print(f"무작위 100건을 읽어 확인한 유형 오류 {sum(r['상담ID'] in truth['wrong_type'] for r in sample)}건 "
      f"(전체 실제 {len(truth['wrong_type'])}건, {len(truth['wrong_type']) / len(unique):.1%})")

print("\n평가에 쓸 수 있는 건수")
left = unique
print(f"  중복 제거: {len(left)}")
for name, keep in [("결과가 있는 상담", lambda r: r["결과"]), ("현재 규정 시행 후", lambda r: r["날짜"] >= RULE_DATE),
                   ("배송 또는 교환·환불", lambda r: r["유형"] in ("배송", "교환·환불"))]:
    left = [r for r in left if keep(r)]
    print(f"  {name}: {len(left)}")
