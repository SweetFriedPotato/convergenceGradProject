# 최종보고서용 표 모음

아래 표는 최종보고서 본문 또는 부록에 바로 옮겨 넣기 위한 한국어 중심 정리본이다. 모든 수치는 기존 산출물에서 읽은 값이며 새 실험은 수행하지 않았다.

## 표 1. 공식 문항 집합 구성표

| 구분 | 문항 수 | question_type 분포 | user_role 분포 | family 수 |
|---|---|---|---|---|
| 전체 official | 41 | COMPARE 9, FACT 7, MIXED 10, SEARCH 8, SUMMARY 7 | curation_like 7, docent_like 18, visitor_like 16 | 38 |
| official dev | 27 | COMPARE 6, FACT 5, MIXED 7, SEARCH 5, SUMMARY 4 | curation_like 5, docent_like 12, visitor_like 10 | 25 |
| official test | 14 | COMPARE 3, FACT 2, MIXED 3, SEARCH 3, SUMMARY 3 | curation_like 2, docent_like 6, visitor_like 6 | 13 |

- Dev/test family leakage: `family_tag` 기준 overlap 0개.

## 표 2. Utility Router 수식 및 변수 정의표

| 항목 | 정의 |
|---|---|
| U_dense | `alpha*T + beta*R + eta*Gap + delta*E - gamma*C` |
| U_rerank | `alpha*T + beta*(1-Gap) + mu*M - gamma*C` |
| U_llm | `lambda_llm*L - alpha*T - 0.05*E` |
| route | `argmax(U_llm, U_dense, U_rerank)` |

| 변수 | 산출 근거 | 의미 |
|---|---|---|
| T | question_type -> type_scores | 질문 유형별 RAG 필요도 |
| R | dense top1 similarity clamp | 검색 top1 신뢰도 |
| Gap | (top1-top2)/gap_scale clamp | dense 후보 안정성 |
| E | 질문에 corpus title 직접 포함 여부 | 엔티티/제목 직접 신호 |
| C | retrieved context length/context_budget_tokens clamp | context cost proxy |
| M | question type prior + low gap + broad/list lexical signal | rerank 필요도 |
| L | question_type -> llm_scores | LLM-only 허용도 |

## 표 3. Dev-only calibration 계수표

| 계수 | 값 |
|---|---|
| alpha | 0.4 |
| beta | 0.2 |
| eta | 0.1 |
| delta | 0.1 |
| mu | 0.2 |
| gamma | 0.0 |
| lambda_llm | 0.5 |
| gap_scale | 0.12 |
| context_budget_tokens | 900 |

| dev objective 항목 | 값 |
|---|---|
| avg_objective | 1.063 |
| avg_correctness | 0.444 |
| avg_faithfulness | 0.943 |
| avg_relevancy | 0.591 |
| avg_latency_sec | 6.563 |

## 표 4. 공식 test 성능표

| system | n | correctness | faithfulness | relevancy | latency_sec | ctx_gold | unsupported_claims |
|---|---|---|---|---|---|---|---|
| Always RAG dense | 14 | 0.500 | 0.963 | 0.622 | 9.244 | 0.804 | 0.286 |
| Always RAG rerank | 14 | 0.500 | 0.982 | 0.621 | 10.501 | 0.745 | 0.143 |
| LLM Only | 14 | 0.071 | 0.469 | 0.555 | 12.230 | 0.000 | 6.143 |
| Router utility | 14 | 0.464 | 0.971 | 0.619 | 10.275 | 0.750 | 0.214 |

## 표 5. Latency/token usage 표

| split | system | n | avg latency | median latency | p95 latency | avg total tokens | sum total tokens |
|---|---|---|---|---|---|---|---|
| dev | llm_only | 27 | 7.726 | 8.161 | 11.287 | 502.04 | 13555 |
| dev | always_rag_dense | 27 | 6.805 | 7.488 | 9.867 | 2140.89 | 57804 |
| dev | always_rag_rerank | 27 | 6.557 | 7.373 | 9.311 | 2273.48 | 61384 |
| dev | router_utility | 27 | 6.675 | 7.516 | 9.422 | 2251.96 | 60803 |
| test | llm_only | 14 | 12.230 | 12.582 | 16.475 | 501.50 | 7021 |
| test | always_rag_dense | 14 | 9.244 | 9.232 | 13.640 | 2097.93 | 29371 |
| test | always_rag_rerank | 14 | 10.501 | 10.272 | 16.827 | 2234.71 | 31286 |
| test | router_utility | 14 | 10.275 | 10.455 | 16.414 | 2188.21 | 30635 |

- Router latency는 cached baseline reuse가 섞인 참고 지표다.

## 표 6. Route distribution 표

| split | route | count | 비율 |
|---|---|---|---|
| dev | rag_dense | 4 | 14.8% |
| dev | rag_rerank | 23 | 85.2% |
| dev | llm_only | 0 | 0.0% |
| test | rag_dense | 5 | 35.7% |
| test | rag_rerank | 9 | 64.3% |
| test | llm_only | 0 | 0.0% |

## 표 7. 질문 유형 분류 점검표

| question_type | gold 문항 수 | correct | accuracy |
|---|---|---|---|
| FACT | 7 | 7 | 1.000 |
| SEARCH | 8 | 8 | 1.000 |
| COMPARE | 9 | 9 | 1.000 |
| SUMMARY | 7 | 7 | 1.000 |
| MIXED | 10 | 10 | 1.000 |

- 전체 accuracy: 41/41 = 1.000
- 이 분류기는 보강용이며 공식 라우터 입력은 수작업 `question_type`이다.

## 표 8. 환각 유발 테스트 요약표

| 항목 | 값 | 해석 |
|---|---|---|
| stress questions | 10 | 근거 없음/환각 유발 질문 |
| route rag_dense | 3 | Utility Router 선택 경로 |
| route rag_rerank | 7 | Utility Router 선택 경로 |
| abstention/grounding caveat | 10/10 | 문맥에 없음/확인 불가 표현 감지 |
| low hallucination risk | 10 | manual-friendly 판정 |
| safe_with_related_context | 1 | 관련 문맥을 제시하되 target detail은 보류 |

## 표 9. 오류 유형 분석표

| 오류 유형 | 대표 사례 | case count | 해석 |
|---|---|---|---|
| retrieval failure | a002, n006, n005 | 3 | Gold-id coverage 부족, family/list 검색 누락, 동일 제목 cluster 문제 |
| generation failure | q016, n004, n005 | 3 | 검색 성공 후 listing/grouping/부분 나열이 gold 기준을 충족하지 못함 |
| routing failure | q016, n007, q007 | 3 | Utility Router가 더 좋은 frozen baseline 경로 대신 낮은 경로 선택 |
| evaluation artifact | n006, n004 | 2 | 동일 제목 대안, 과포함/부분 포함으로 heuristic 점수와 수동 판단 차이 가능 |

## 표 10. 대표 사례 표

| rank | split | qid | type | case | route | failure | 보고서 한 줄 해석 |
|---|---|---|---|---|---|---|---|
| 1 | dev | a005 | COMPARE | router_success | rag_dense | none | Utility routing works well for stable named comparisons with direct dense evidence. |
| 2 | dev | n010 | MIXED | router_success | rag_rerank | none | Rerank is useful for family-set questions that require focused multi-record evidence. |
| 3 | test | a004 | COMPARE | router_success | rag_dense | none | Closed-corpus grounding prevents familiar artifact terms from drifting into generic explanations. |
| 4 | dev | q016 | MIXED | router_failure | rag_rerank | routing;generation | Routing can fail when rerank retrieves right records but generation groups details in a way the gold scaffold under-credits. |
| 5 | test | n007 | SUMMARY | router_failure | rag_dense | routing | Broad summary questions may still need rerank even when dense looks stable. |
| 6 | test | q007 | COMPARE | router_failure | rag_rerank | routing | Compact comparison questions can be better served by dense when top dense hits already cover the needed records. |
| 7 | dev | a002 | SEARCH | retrieval_failure | rag_rerank | retrieval | Family/list questions expose gold-record coverage limits even when answers are faithful to retrieved context. |
| 8 | dev | n006 | SEARCH | retrieval_failure | rag_rerank | retrieval;evaluation_artifact | Same-title clusters can make strict gold-id coverage look worse than semantic answer quality. |
| 9 | dev | n004 | SEARCH | generation_failure | rag_rerank | generation;evaluation_artifact | Generation/listing behavior remains a bottleneck after retrieval succeeds. |
| 10 | test | n005 | SEARCH | generation_failure | rag_rerank | retrieval;generation | Closed-family list questions are brittle: one missing member can collapse the heuristic score. |
