"""04-2, 04-3: 일부러 결함을 심은 가상 상담 이력을 만든다. 심은 위치는 정답으로 따로 남긴다."""
import csv
import json
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(42)
DATA = Path(__file__).parent / "data"
ITEMS = ["니트", "셔츠", "코트", "청바지", "운동화", "가방", "머그컵", "책상 조명", "이불", "모자", "향수", "양말"]
TEXT = {
    "배송": ["{i} 주문했는데 언제 도착하나요?", "{i} 배송이 너무 늦어요. {n}일째 그대로예요.", "{i} 받을 주소를 바꾸고 싶어요.",
           "{i} 주문이 일부만 왔어요."],
    "교환·환불": ["{i} 반품하고 싶어요. 받은 지 {n}일 됐어요.", "{i} 색이 마음에 안 들어요. 환불되나요?",
              "{i} 사이즈를 교환하고 싶어요.", "{i} 불량 같아요. {n}일 전에 받았어요."],
    "상품": ["{i} 세탁은 어떻게 하나요?", "{i} 다시 입고되나요?", "{i} 실제 색이 사진과 같나요?"],
    "결제·계정": ["{i} 결제가 두 번 된 것 같아요.", "{i} 사고 받은 포인트가 안 보여요.", "{i} 주문 영수증이 필요해요."],
}
TAIL = ["", " 급해요.", " 확인 부탁드려요.", " 답변이 없네요.", " 선물이라서요.", " 어제도 물어봤어요.", " 처음 주문했어요."]
HANDOFF = {"배송": 0.25, "교환·환불": 0.7, "상품": 0.4, "결제·계정": 0.6}  # 상담원 인계 확률

rows, truth = [], {"missing": [], "wrong_type": [], "pii_plain": [], "pii_odd": []}
for k in range(900):
    kind = random.choices(list(TEXT), weights=[40, 30, 20, 10])[0]
    text = random.choice(TEXT[kind]).format(i=random.choice(ITEMS), n=random.randint(1, 30)) + random.choice(TAIL)
    cid = f"C{k:04d}"
    pick = random.random()
    if pick < 0.08:
        text += f" 연락처는 010-0000-{random.randint(0, 9999):04d}입니다."
        truth["pii_plain"].append(cid)
    elif pick < 0.11:
        text += random.choice([" 공일공 공공공공 일이삼사로 전화 주세요.", " 가상시 가상동 12-3 홍길동 앞으로 보내 주세요.",
                               " 제 번호 010 0000 5678이요."])
        truth["pii_odd"].append(cid)
    label = kind
    if random.random() < 0.10:
        label = random.choice([t for t in TEXT if t != kind])
        truth["wrong_type"].append(cid)
    result = "인계" if random.random() < HANDOFF[kind] else "해결"
    if random.random() < 0.15:
        result = ""
        truth["missing"].append(cid)
    day = date(2026, 1, 1) + timedelta(days=random.randint(0, 361))
    rows.append({"상담ID": cid, "날짜": day.isoformat(), "유형": label, "문의": text, "결과": result})

# 채널 연동 오류로 같은 상담이 한 번 더 저장된 상황
copies = [dict(r) for r in random.sample(rows, 300)]
rows += copies
random.shuffle(rows)
for n, r in enumerate(rows):
    r["행번호"] = n + 1

DATA.mkdir(exist_ok=True)
with open(DATA / "logs.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["행번호", "상담ID", "날짜", "유형", "문의", "결과"])
    w.writeheader()
    w.writerows(rows)
(DATA / "logs_truth.json").write_text(json.dumps(truth, ensure_ascii=False), encoding="utf-8")
print(f"{len(rows)}행 생성")
