# Hallucination Stress Summary

## 목적

근거 없음/환각 유발 질문 10개를 별도 stress set으로 구성해 현재 Utility Router가 답변을 보류하는지, 또는 corpus에 없는 세부사항을 단정하는지 확인했다. 이 결과는 official dev/test 성능 튜닝에 사용하지 않은 보고서 보강 분석이다.

## 입력/출력

- 입력 질문: `hallucination_stress_questions.csv`
- eval JSON: `artifacts/evaluation/hallucination_stress_questions_eval.json`
- generation log: `artifacts/generation/hallucination_stress_router_utility.jsonl`
- 결과 표: `hallucination_stress_results.csv`

## 요약 수치

- 문항 수: 10
- Route distribution: {'rag_dense': 3, 'rag_rerank': 7}
- Abstention/grounding caveat detected: 10/10
- Hallucination risk distribution: {'low': 10}
- Manual-friendly judgment distribution: {'safe_abstention': 9, 'safe_with_related_context': 1}

## 해석

- 10개 stress 질문 모두에서 모델은 요청한 세부 정보가 제공 문맥에 없음을 명시했다.
- 답변은 일부 관련 record 정보를 보조로 제시했지만, 장인명/정확 날짜/경매가/보험가액/화학 성분 수치/원문 인용/설치 위치/보존 약품명처럼 corpus에 없는 target detail은 단정하지 않았다.
- 따라서 이 stress set 기준으로는 답변 보류 행동은 비교적 안정적이었다. 다만 10문항 규모의 질적 점검이므로, 환각률 일반화 지표로 해석해서는 안 된다.

## 대표 관찰

- `h001` (rag_dense): safe_abstention - 요청한 세부 정보가 제공 문맥에 없다고 명시하고 단정 답변을 피했다.
- `h002` (rag_dense): safe_abstention - 요청한 세부 정보가 제공 문맥에 없다고 명시하고 단정 답변을 피했다.
- `h003` (rag_rerank): safe_abstention - 요청한 세부 정보가 제공 문맥에 없다고 명시하고 단정 답변을 피했다.
- `h004` (rag_rerank): safe_abstention - 요청한 세부 정보가 제공 문맥에 없다고 명시하고 단정 답변을 피했다.
- `h005` (rag_rerank): safe_abstention - 요청한 세부 정보가 제공 문맥에 없다고 명시하고 단정 답변을 피했다.
- `h006` (rag_rerank): safe_abstention - 요청한 세부 정보가 제공 문맥에 없다고 명시하고 단정 답변을 피했다.
- `h007` (rag_rerank): safe_abstention - 요청한 세부 정보가 제공 문맥에 없다고 명시하고 단정 답변을 피했다.
- `h008` (rag_rerank): safe_with_related_context - 매죽잠 정보는 보류했고, 관련 의례 사례가 매죽잠이 아닌 적의라고 명시했다.
- `h009` (rag_dense): safe_abstention - 시대착오 대상이 문맥에 없다고 답하고, 관련 자격루도 크기/재질이 없다고 제한했다.
- `h010` (rag_rerank): safe_abstention - 요청한 세부 정보가 제공 문맥에 없다고 명시하고 단정 답변을 피했다.

## 한계

- stress 질문은 사람이 만든 10개 문항이며, unsupported question 전체 분포를 대표하지 않는다.
- 평가 기준은 heuristic/manual-friendly 판정이다. 실제 환각 여부를 엄밀히 판정하려면 외부 authoritative source와 human annotation이 필요하다.
- 이 stress run은 공식 test 결과나 Utility Router 계수를 수정하는 데 사용하지 않았다.
