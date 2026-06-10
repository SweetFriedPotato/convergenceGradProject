# 최종보고서 작성용 통합 팩트 시트

이 문서는 흩어진 공식 실험/보강 산출물을 최종보고서 작성용 reference로 통합한 것이다. 새 실험, test 재실행, router 수정, metric 변경, 질문셋 수정은 수행하지 않았다.

## 1. 연구 목적 최종 버전

본 연구의 목적은 조선 왕실 유물 디지털 도슨트 QA에서 질문마다 `LLM Only`, `RAG-dense`, `RAG-rerank` 중 적절한 경로를 선택하는 선택형 RAG 파일럿을 구현하고, 문화유산 QA 도메인에서 selective routing의 가능성과 한계를 재현 가능한 실험 프로토콜로 확인하는 것이다.

보고서의 안전한 프레이밍은 “완성형 adaptive RAG 시스템”이 아니라 “정제 CSV, record-aware corpus, retrieval/rerank/generation baseline, dev-only calibration, frozen test 비교, heuristic/manual-friendly 분석을 갖춘 파일럿 시스템”이다.

## 2. 데이터 요약

- 원천/정제 데이터: `joseon_yumul.csv`
- record 수: 475개
- 도메인: 조선 왕실 유물
- 답변 가능성 기준: CSV에 있는 record/evidence/gold answer 기준으로 질문셋을 audit/freeze/split했다.

## 3. 코퍼스 구성

- baseline corpus는 `1유물 1문서(record-aware no-split)`이다.
- chunking은 적용하지 않았다.
- retrieval backbone은 dense 검색 위에 선택적으로 reranker를 연결하는 구조다.
- 현재 비교 대상은 `LLM Only`, `Always RAG dense`, `Always RAG rerank`, `Router utility`이다.

## 4. 질문셋 구성

| 구분 | 문항 수 | question_type 분포 | user_role 분포 | family 수 |
|---|---|---|---|---|
| 전체 official | 41 | COMPARE 9, FACT 7, MIXED 10, SEARCH 8, SUMMARY 7 | curation_like 7, docent_like 18, visitor_like 16 | 38 |
| official dev | 27 | COMPARE 6, FACT 5, MIXED 7, SEARCH 5, SUMMARY 4 | curation_like 5, docent_like 12, visitor_like 10 | 25 |
| official test | 14 | COMPARE 3, FACT 2, MIXED 3, SEARCH 3, SUMMARY 3 | curation_like 2, docent_like 6, visitor_like 6 | 13 |

- Dev/test family leakage: `family_tag` 기준 overlap 0개.
- official full set은 41문항, dev 27문항, test 14문항이다.

## 5. Utility Router 수식

- `U_dense = alpha*T + beta*R + eta*Gap + delta*E - gamma*C`
- `U_rerank = alpha*T + beta*(1-Gap) + mu*M - gamma*C`
- `U_llm = lambda_llm*L - alpha*T - 0.05*E`
- 최종 route는 `argmax(U_llm, U_dense, U_rerank)`로 선택한다.

## 6. T, R, Gap, E, C, M, L의 실제 산출 근거

| 변수 | 실제 산출 근거 | 해석 |
|---|---|---|
| T | `question_type`을 `type_scores` table에 매핑 | 질문 유형별 RAG 필요도 prior |
| R | dense 검색 top-1 similarity를 [0,1]로 clamp | top-1 검색 신뢰도 |
| Gap | (top1 - top2 similarity) / `gap_scale` 후 [0,1] clamp | top 후보와 차순위 후보 간 안정성 |
| E | 질문 문자열에 corpus title이 직접 포함되면 1, 아니면 0 | 직접 제목/엔티티 신호 |
| C | retrieved context length / `context_budget_tokens` 후 [0,1] clamp | context/token cost proxy |
| M | `rerank_type_prior`, 낮은 Gap, broad/list lexical signal 조합 | rerank 필요도 |
| L | `question_type`을 `llm_scores` table에 매핑 | LLM-only 허용도 prior |

## 7. question_type 출처

- `question_type`은 자동 분류 결과가 아니라 official question CSV에 포함된 수작업 라벨이다.
- 현재 공식 pipeline 안에는 LLM 또는 규칙 기반 `question_type` 자동 분류기가 없다.
- `scripts/convert_final_questions_to_eval_json.py`는 CSV의 `question_type` 값을 eval JSON으로 그대로 복사한다.
- 따라서 Utility Router의 `T`, `L`, `M` 중 유형 prior 부분은 수작업 라벨에 의존한다.

## 8. 보강용 질문 유형 규칙 분류기 결과

- 보강용 규칙 분류기 대상: official 41문항
- Accuracy: 41/41 = 1.000
- Gold label 분포: {'FACT': 7, 'SEARCH': 8, 'COMPARE': 9, 'MIXED': 10, 'SUMMARY': 7}
- 이 분류기는 보고서 보강용이며, 공식 라우터 calibration이나 test 성능 개선에는 사용하지 않았다.

## 9. Dev-only calibration 설정과 선택 계수

- Calibration 입력: official dev set, dev generation results, dev answer evaluation scaffold.
- Test result, test answer eval, test question performance는 사용하지 않았다.
- Objective: `correctness + 0.5*faithfulness + 0.25*relevancy - latency_weight*latency_sec`.
- 선택 dev objective: 1.063
- Dev route distribution: {'rag_rerank': 23, 'rag_dense': 4}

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

## 10. 공식 test 성능 요약

| system | n | correctness | faithfulness | relevancy | latency_sec | ctx_gold |
|---|---|---|---|---|---|---|
| Always RAG dense | 14 | 0.500 | 0.963 | 0.622 | 9.244 | 0.804 |
| Always RAG rerank | 14 | 0.500 | 0.982 | 0.621 | 10.501 | 0.745 |
| LLM Only | 14 | 0.071 | 0.469 | 0.555 | 12.230 | 0.000 |
| Router utility | 14 | 0.464 | 0.971 | 0.619 | 10.275 | 0.750 |

- LLM Only는 test correctness 0.071로 가장 낮고 unsupported claims가 많았다.
- Always RAG dense와 Always RAG rerank는 test correctness가 둘 다 0.500이었다.
- Router utility는 test correctness 0.464, faithfulness 0.971로 RAG baseline에 근접하지만 dense/rerank 최고값을 넘지는 못했다.
- 이 수치는 heuristic scaffold 기반이므로 자동 최종 판정으로 쓰지 않는다.

## 11. Latency/token usage 요약

| split | system | n | avg latency sec | avg total tokens | sum total tokens | 비고 |
|---|---|---|---|---|---|---|
| dev | llm_only | 27 | 7.726 | 502.04 | 13555 | - |
| dev | always_rag_dense | 27 | 6.805 | 2140.89 | 57804 | - |
| dev | always_rag_rerank | 27 | 6.557 | 2273.48 | 61384 | - |
| dev | router_utility | 27 | 6.675 | 2251.96 | 60803 | router latency may include cached baseline reuse; compare cautiously |
| test | llm_only | 14 | 12.230 | 501.50 | 7021 | - |
| test | always_rag_dense | 14 | 9.244 | 2097.93 | 29371 | - |
| test | always_rag_rerank | 14 | 10.501 | 2234.71 | 31286 | - |
| test | router_utility | 14 | 10.275 | 2188.21 | 30635 | router latency may include cached baseline reuse; compare cautiously |

- Router latency는 cached baseline reuse가 섞인 로그 기준 값이므로 독립 end-to-end latency로 과해석하지 않는다.
- Token usage는 비용 경향 참고용이다.

## 12. 환각 유발 테스트 요약

- 별도 stress 질문 수: 10
- Route distribution: {'rag_dense': 3, 'rag_rerank': 7}
- 답변 보류/grounding caveat 감지: 10/10
- Hallucination risk distribution: {'low': 10}
- Manual-friendly judgment distribution: {'safe_abstention': 9, 'safe_with_related_context': 1}
- 10개 stress 질문 모두 요청한 세부 정보가 제공 문맥에 없음을 명시했다.
- 이 결과는 unsupported query에 대한 질적 robustness check이며 공식 test 성능 튜닝에 사용하지 않았다.

## 13. 대표 사례 분석 요약

- Router success: `a005`, `n010`, `a004`
- Router failure: `q016`, `n007`, `q007`
- Dense better than rerank: `q007`, `q016`
- Rerank better than dense: `n010`, `n007`
- LLM Only clear failure: `a004`, `a005`

| 오류 유형 | 대표 사례 | 핵심 해석 |
|---|---|---|
| retrieval failure | a002, n006, n005 | family/list 질문에서 gold record coverage가 약하거나 같은 제목 cluster 때문에 엄격한 gold-id 기준과 의미 품질이 어긋남 |
| generation failure | q016, n004, n005 | 검색 문맥이 있어도 최종 listing/grouping이 gold 기준을 놓침 |
| routing failure | q016, n007, q007 | Utility argmax가 다른 frozen baseline보다 낮은 경로를 선택 |
| evaluation artifact | n006, n004 | 동일 제목/부분 리스트/과포함 사례는 heuristic 점수만으로 최종 판단하기 어려움 |

## 14. 한계 및 향후 과제

- Answer-level evaluation은 heuristic scaffold다. Manual review priority와 baseline 비교에는 유용하지만 최종 정답 판정기로 과신하면 안 된다.
- Test set은 14문항으로 작아 통계적 일반화에 한계가 있다.
- `question_type`은 수작업 라벨이므로 실제 운영에서는 자동 question type classifier 또는 라벨 없는 routing 방식 검증이 필요하다.
- Router latency는 cached baseline reuse를 포함하므로 별도 end-to-end latency benchmark가 필요하다.
- Family/list 질문에서 retrieval coverage와 generation enumeration 안정성이 주요 병목으로 남아 있다.
- 환각 stress test는 10문항 질적 점검이며 unsupported query 전체 성능으로 일반화할 수 없다.

## 15. 최종보고서에 안전하게 쓸 수 있는 결론

조선 왕실 유물 QA에서 CSV 기반 질문셋과 1유물 1문서 no-split corpus를 구성하고, LLM Only/RAG-dense/RAG-rerank/Utility Router를 같은 evaluation scaffold로 비교했다. Dev-only calibration으로 고정한 Utility Router는 test에서 RAG baseline과 유사한 faithfulness/relevancy를 보였고, LLM Only 대비 grounded QA의 필요성을 분명히 보여준다. 다만 Router가 항상 최고 baseline을 선택하지는 못했고, family/list 질문의 retrieval coverage와 generation enumeration이 주요 실패 원인으로 확인되었다. 따라서 본 연구의 결론은 완성형 adaptive RAG가 아니라, 문화유산 QA 도메인에서 selective routing의 가능성과 한계를 검증한 재현 가능한 파일럿 시스템 및 실험 프로토콜을 마련했다는 것이다.
