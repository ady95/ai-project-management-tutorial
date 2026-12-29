rules.py에 다음 함수 세 개를 만드세요. 표준 라이브러리만 사용하세요.

```python
def ship_date(paid: datetime.datetime) -> datetime.date:
    """결제 시각을 받아 출고일을 돌려준다."""

def delay_points(expected: datetime.date, today: datetime.date, disaster: bool) -> int:
    """배송 예정일과 오늘 날짜로 지연 보상 포인트를 돌려준다. disaster는 천재지변 여부."""

def return_fee(received: datetime.date, today: datetime.date, reason: str, item: dict) -> int | None:
    """반품할 때 고객이 낼 배송비를 돌려준다. 반품할 수 없으면 None.
    reason: "변심" 또는 "불량"
    item: {"category": "일반 | 속옷 | 양말 | 수영복 | 향수 | 주문 제작 | 해외 직구",
           "opened": 개봉 여부, "discount": 할인율(정수), "gold": 골드 등급 이상 여부, "free_used": 이번 달 무료 반품 사용 여부}"""
```
