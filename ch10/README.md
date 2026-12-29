# ch10. 종합 실습 프로젝트

가상 쇼핑몰의 상담 AI 프로젝트를 문서 15개로 묶었습니다. 회사와 사업 수치는 가상이며, 평가 결과는 실제로 측정한 값입니다. Pilot 수치(12, 14번 문서)는 작성법을 보여 주는 가상 값입니다.

| 절 | 문서와 코드 |
|---|---|
| 10-1 | docs/01~03, `python roi.py` |
| 10-2 | docs/04~06, `python latency.py` |
| 10-3 | docs/07~08, `python exp_final.py gpt-6.2-sol quality 1` |
| 10-4 | docs/09~11, `python risk_cost.py` |
| 10-5 | docs/12~14 |
| 10-6 | docs/15, `python trace.py` |

- `exp_final.py`만 API를 호출합니다. 인자는 모델, `quality` 또는 `attack`, 회차입니다. 가진 모델 이름으로 바꿔 실행하세요.
- `results/permission_*.json`은 ch07의 `exp4_permission.py`를 `OPENAI_MODEL=gpt-6.2-sol`로 실행한 결과입니다.
- 자기 프로젝트에 쓰려면 `data/project.json`과 docs의 내용을 바꾼 뒤 `python trace.py`로 끊긴 곳을 확인하세요.
