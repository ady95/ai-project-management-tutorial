# 06장 실습

| 파일 | 관련 절 | 내용 |
|---|---|---|
| exp1_baseline.py | 06-1 | 단순한 기준선과 비교, 표본 크기별 신뢰구간 (API 불필요) |
| exp2_edd.py | 06-2 | 평가를 먼저 만들고 지시문 v1과 v2 비교 |
| exp3_candidates.py | 06-3 | AI로 평가 질문 후보 만들기 |
| exp4_judge.py | 06-4 | 규칙, 간단한 지시, 기준표 채점자를 검증하고 실제 답변에 적용 |
| exp4_retrieval.py | 06-4 | 검색 단계만 따로 평가 (임베딩 API) |
| exp5_agent.py | 06-5 | 에이전트의 결과, 과정, 오류 복구 평가 |
| exp6_regression.py | 06-3, 06-6 | 골든 데이터셋으로 모델별 회귀 테스트 |
| exp7_dashboard.py | 06-7 | 저장된 결과로 dashboard.html 만들기 (API 불필요) |
| regrade.py | 06-2, 06-6 | 채점 규칙을 고친 뒤 저장된 답변만 다시 채점 |

`ch06` 폴더에서 실행합니다. `ch03`과 `ch04`의 코드와 데이터를 함께 사용하므로 세 폴더를 모두 내려받으세요. `results`에는 2026-12-29에 측정한 원본 결과가 있으며, 다시 실행하면 덮어씁니다.

- `data/golden.json`: 골든 데이터셋 80문항 (개선용 52, 확인용 28)
- `data/judge_set.json`: 채점자를 검증하는 답변 48개. `실패` 24개는 일부러 오류를 심은 답변입니다.
- `data/candidate_review.json`: AI가 만든 질문 후보 30개의 검토 결과
- `data/agent_tasks_first.json`, `results/exp5_agent_first.json`: 작업을 고치기 전의 첫 실행

주문과 규정은 모두 만들어 낸 것입니다. **규정은 실제 법령의 소비자 보호 기준과 다를 수 있으므로 쇼핑몰 규정으로 사용하지 마세요.**
