"""07-2: 오류로 호출이 폭주한 하루를 가정해 예산 한도의 효과를 계산한다. (API 불필요, 모두 가정값)"""
CASES, NORMAL_CALLS, WON = 350, 4, 4.0  # 하루 문의, 문의당 호출, 호출 한 번의 비용
BUG_DAYS, BUG_CALLS = range(12, 15), 400  # 12~14일에 같은 요청을 되풀이하는 오류


def month(call_cap=None, daily_budget=None, alert=None):
    spent, to_human, stopped = 0, 0, False
    for day in range(1, 31):
        calls = BUG_CALLS if day in BUG_DAYS and not stopped else NORMAL_CALLS
        today = 0
        for _ in range(CASES):
            use = min(calls, call_cap) if call_cap else calls
            if daily_budget and today + use * WON > daily_budget:
                to_human += 1
                continue
            today += use * WON
            to_human += bool(call_cap and calls > call_cap)
        spent += today
        if alert and today > alert:
            stopped = True  # 담당자가 그날 저녁 알림을 보고 고친다
    return spent, to_human


for name, kw in {"한도 없음(월말에 청구서로 발견)": {}, "하루 1만 원 초과 알림": {"alert": 10000},
                 "문의당 호출 8회 제한": {"call_cap": 8}, "호출 제한 + 하루 예산 1만 원 + 알림": {"call_cap": 8, "daily_budget": 10000, "alert": 10000 * 0.8}}.items():
    spent, human = month(**kw)
    print(f"{name}: 월 {spent:,.0f}원, 상담원에게 넘어간 문의 {human:,}건")
