"""07-1, 07-2: 월 운영비, 2년 총비용, 무엇이 바뀌면 비용이 흔들리는지 계산한다. (API 불필요)
토큰 수는 실측값, 단가와 인건비는 가정값이다. data/cost_assumptions.json을 자신의 값으로 바꿔 쓴다."""
import json
from statistics import mean

from util import HERE, load

A = load("cost_assumptions.json")


def won(tokens_in, tokens_out):
    return (tokens_in * A["입력 100만 토큰(원)"] + tokens_out * A["출력 100만 토큰(원)"]) / 1e6


def result(path):
    return json.loads((HERE.parent / path).read_text(encoding="utf-8"))


dialogs = result("ch07/results/exp1_turns.json")["dialogs"]
turns = A["문의 한 건당 답변 횟수"]
per_case = mean(sum(won(r["usage"]["in"], r["usage"]["out"]) for r in d[:turns]) for d in dialogs)
judge = [won(r["usage"]["in"], r["usage"]["out"]) for r in result("ch06/results/exp4_rubric_gpt-6.1-terra.json")]


def monthly(cases=None, case_cost=per_case, solved=None):
    cases, solved = cases or A["월 문의"], solved or A["해결률"]
    review_hours = A["사람이 읽는 답변(월)"] * A["답변 하나를 읽는 시간(분)"] / 60
    return {
        "모델 사용료": cases * case_cost,
        "자동 채점(표본)": cases * A["자동 채점 비율"] * mean(judge),
        "회귀 평가": A["회귀 평가 질문 수"] * A["회귀 평가 실행(월)"] * won(1001, 64),
        "서버와 기록 저장": A["서버와 기록 저장(월)"],
        "사람 검수": review_hours * A["시간당 인건비"],
        "운영·개선 인력": A["운영·개선 인력(월)"],
        "상담원 인계 추가 시간": cases * (1 - solved) * A["인계 추가 시간(분)"] / 60 * A["시간당 인건비"],
    }


if __name__ == "__main__":
    base = monthly()
    total = sum(base.values())
    print(f"문의 한 건당 모델 사용료 {per_case:.1f}원 (답변 {turns}회)")
    for k, v in base.items():
        print(f"  {k}: {v:,.0f}원 ({v / total:.1%})")
    print(f"월 운영비 {total:,.0f}원, 문의 한 건당 {total / A['월 문의']:,.0f}원, 해결한 문의 한 건당 {total / (A['월 문의'] * A['해결률']):,.0f}원")
    tco = A["구축비"] + total * 24
    print(f"2년 총비용 {tco:,.0f}원 = 구축 {A['구축비'] / tco:.1%} + 운영 {total * 24 / tco:.1%}, 모델 사용료 비중 {base['모델 사용료'] * 24 / tco:.1%}")
    print("\n하나씩 바꿨을 때의 월 운영비")
    for name, kw in {"문의 2배": {"cases": A["월 문의"] * 2}, "모델 단가 5배": {"case_cost": per_case * 5}, "모델 단가 절반": {"case_cost": per_case / 2},
                     "해결률 40%": {"solved": 0.4}}.items():
        t = sum(monthly(**kw).values())
        print(f"  {name}: {t:,.0f}원 ({t / total - 1:+.1%})")
    print(f"\n직접 GPU 서버를 운영할 때(월 {A['GPU 서버(월)']:,}원) 손익이 같아지는 문의 수: 월 {A['GPU 서버(월)'] / per_case:,.0f}건")

    print("\n절감 방법별 문의 한 건당 비용 (답변 4회, 사람 비용 포함)")
    terra = [r for n in (1, 2, 3) for r in result(f"ch06/results/exp6_gpt-6.1-terra_{n}.json")]
    options = {"기준(규정 전체)": terra, **{k: result(f"ch07/results/exp2_{m}.json") for k, m in
               {"검색으로 5건만": "rag", "단어로 규정 나누기": "route", "짧게 답하기": "short"}.items()}}
    human = A["건당 상담 시간(분)"] / 60 * A["시간당 인건비"]
    for name, rows in options.items():
        model = mean(won(r["usage"]["in"], r["usage"]["out"]) for r in rows) * turns
        extra = sum(r["outcome"] == "불필요한 연결" for r in rows) / len(rows)
        print(f"  {name}: 모델 {model:.1f}원 + 불필요한 연결 {extra:.1%} × 상담 {human:,.0f}원 = {model + extra * human:.0f}원, "
              f"정답 {sum(r['ok'] for r in rows) / len(rows):.1%}")
