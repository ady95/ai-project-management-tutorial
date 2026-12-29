# AI 프로젝트 PM 따라하기: 예제코드

위키독스 책 [AI 프로젝트 PM 따라하기](https://wikidocs.net/book/22816)의 실습 코드입니다. 책을 집필하면서 장 단위로 추가합니다.

| 폴더 | 내용 |
|---|---|
| [ch03](ch03) | 임계값, LLM 답변의 일관성, RAG, Workflow와 Agent 비교 |
| [ch04](ch04) | 상담 이력 점검, 데이터 누수, 옛 규정 혼합, PoC 평가 |
| [ch05](ch05) | 불확실성을 반영한 일정 모의실행 |
| [ch06](ch06) | 기준선, 골든 데이터셋, LLM 채점자 검증, 에이전트 평가, 회귀 테스트, 대시보드 |

## 준비

```bash
pip install -r ch03/requirements.txt
```

`.env.example`을 `.env`로 복사한 뒤 API 키와 모델 이름을 채웁니다. OpenAI 또는 OpenAI 호환 API를 사용할 수 있습니다. API 사용료가 발생할 수 있습니다.
