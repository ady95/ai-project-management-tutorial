# 09-3: gpt-6.1-terra가 명세(data/spec.md)를 받아 작성한 코드. 숨긴 검사 34개를 모두 통과했다.
import datetime


_HOLIDAYS = {
    datetime.date(2026, 12, 25),
    datetime.date(2027, 1, 1),
}
_ONE_DAY = datetime.timedelta(days=1)


def _is_business_day(day: datetime.date) -> bool:
    return day.weekday() < 5 and day not in _HOLIDAYS


def ship_date(paid: datetime.datetime) -> datetime.date:
    """결제 시각을 받아 출고일을 돌려준다."""
    day = paid.date()
    if not _is_business_day(day) or paid.time() > datetime.time(14, 0):
        day += _ONE_DAY
    while not _is_business_day(day):
        day += _ONE_DAY
    return day


def delay_points(
    expected: datetime.date, today: datetime.date, disaster: bool
) -> int:
    """배송 예정일과 오늘 날짜로 지연 보상 포인트를 돌려준다."""
    if disaster or today <= expected:
        return 0

    day = expected
    business_days = 0
    while day < today:
        day += _ONE_DAY
        if _is_business_day(day):
            business_days += 1
            if business_days >= 4:
                return 2000
    return 0


def return_fee(
    received: datetime.date, today: datetime.date, reason: str, item: dict
) -> int | None:
    """반품 시 고객 부담 배송비를 돌려준다. 반품할 수 없으면 None."""
    if reason not in {"변심", "불량"}:
        raise ValueError("reason은 '변심' 또는 '불량'이어야 합니다.")

    elapsed = (today - received).days
    if elapsed < 0:
        return None

    if reason == "불량":
        return 0 if elapsed <= 45 else None

    category = item["category"]
    if category in {"속옷", "양말", "수영복", "주문 제작"}:
        return None
    if category == "향수" and item["opened"]:
        return None

    limit = 10
    if item["discount"] >= 50:
        limit = min(limit, 5)
    if category == "해외 직구":
        limit = min(limit, 7)
    if elapsed > limit:
        return None

    if category == "해외 직구":
        return 25000
    if item["gold"] and not item["free_used"]:
        return 0
    return 6400
