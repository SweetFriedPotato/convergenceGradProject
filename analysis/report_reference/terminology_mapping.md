# Terminology Mapping

보고서의 국영문 혼용을 줄이기 위한 권장 표기입니다. 첫 등장에는 한영 병기를 허용하고, 이후에는 권장 한국어 표기를 우선합니다.

| 권장 한국어 표기 | English term | 사용 기준 |
|---|---|---|
| 선택형 RAG | Selective RAG | 질문별로 LLM Only/RAG 경로를 선택하는 전체 접근. 본문 첫 등장에는 '선택형 RAG(Selective RAG)'처럼 병기. |
| 적응형 RAG | Adaptive RAG | 보고서 제목/상위 연구맥락에서만 사용. 구현 설명에서는 선택형 RAG로 통일. |
| 유틸리티 라우터 | Utility Router | 경로별 utility score를 계산해 argmax로 route를 고르는 최종 라우터. |
| LLM 단독 | LLM Only | 검색 문맥 없이 모델 자체 지식과 질문만으로 답변하는 baseline. |
| 상시 RAG-dense | Always RAG dense | dense retrieval 결과를 바로 generation에 넣는 baseline. |
| 상시 RAG-rerank | Always RAG rerank | dense 후보 위에 reranker를 적용한 뒤 generation하는 baseline. |
| dense 검색 | dense retrieval | 임베딩 유사도 기반 검색. 본문에서는 'dense 검색'으로 통일. |
| 재순위화 | reranking | dense 후보를 reranker로 다시 정렬하는 단계. |
| 1유물 1문서 코퍼스 | record-aware no-split corpus | 조선 왕실 유물 CSV의 한 record를 한 문서로 쓰고 chunk split을 하지 않는 baseline. |
| 공식 개발셋 | official dev set | 라우터 계수/threshold 고정에 사용한 27문항 split. |
| 공식 테스트셋 | official test set | dev-only 고정 이후 1회 비교에 사용한 14문항 split. |
| 질문 유형 | question_type | CSV에 수작업으로 부여된 FACT/SEARCH/COMPARE/SUMMARY/MIXED 라벨. |
| 사용자 역할 | user_role | visitor_like/docent_like/curation_like 라벨. 유형과 별개 축. |
| 정답 record | gold_record_ids | CSV 기준 정답 근거가 되는 유물 record id 목록. |
| 사용 문맥 | used_context_ids | generation 단계에 실제 투입된 retrieval context id. |
| 정확성 | correctness | gold answer/record coverage 중심 heuristic 점수. 최종 판정이 아니라 비교용 scaffold. |
| 근거충실성 | faithfulness | 사용 문맥 대비 unsupported claim 비율을 반영한 heuristic 점수. |
| 관련성 | relevancy | 질문-답변 overlap/응답 적합도를 보는 heuristic 점수. |
| 응답 지연 | latency | 로그의 latency_sec. 라우터는 cached baseline 재사용 여부가 있어 end-to-end latency로 과해석 금지. |
| 토큰 사용량 | token usage | generation 로그의 token_usage 총합/평균. 비용 경향 참고용. |
| 휴리스틱 평가 scaffold | heuristic answer-level evaluation scaffold | manual review priority와 baseline 비교를 위한 구조화 도구. 자동 채점기의 최종 판정으로 쓰지 않음. |
| 검색 실패 | retrieval failure | gold record가 context에 없거나 낮은 coverage로 generation이 흔들리는 실패. |
| 생성 실패 | generation failure | context는 충분하지만 답변이 누락/과잉/왜곡되는 실패. |
| 라우팅 실패 | routing failure | 가능한 baseline 중 낮은 성능 경로를 선택하는 실패. |
| 평가 아티팩트 | evaluation artifact | heuristic metric의 keyword/claim split 한계로 실제 품질과 점수가 어긋나는 사례. |
| T 점수 | T(q) | question_type 기반 RAG 필요도 prior. |
| L 점수 | L(q) | question_type 기반 LLM-only 허용도 prior. |
| M 점수 | M(q) | rerank 필요도. 질문유형 prior, 낮은 gap, 넓은/list 질의 lexical signal 조합. |

## Avoid / Replace

| 피할 표현 | 대체 표현 |
|---|---|
| adaptive router, selective router 혼용 | 유틸리티 라우터 |
| RAG dense, dense RAG, dense path 혼용 | 상시 RAG-dense 또는 dense 검색 경로 |
| reranker RAG, RAG rerank 혼용 | 상시 RAG-rerank 또는 rerank 경로 |
| answer score가 정답률이라는 표현 | heuristic correctness 또는 정확성 scaffold 점수 |
| latency를 실제 운영 지연으로 단정 | 로그 기준 응답 지연, router cached reuse 한계 명시 |
