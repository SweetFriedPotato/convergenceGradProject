# Artifact Index

제출/보고서 보강에 사용할 산출물 색인이다. 공식 QA 성능 산출물과 보강 분석 산출물을 구분했다.

| path | category | description |
|---|---|---|
| `terminology_mapping.md` | Report supplement | 국영문 용어 표준표와 avoid/replace 표기 |
| `router_feature_source_audit.md` | Report supplement | T/L/M 및 question_type 출처를 코드 기준으로 감사 |
| `question_type_classifier_rules.md` | Report supplement | 공식 pipeline 외부의 보강용 규칙 분류기 정의 |
| `question_type_classification_result.csv` | Report supplement | official 41문항의 gold/predicted type 및 rule match |
| `question_type_classification_summary.md` | Report supplement | 분류 정확도와 confusion matrix |
| `latency_token_usage_summary.csv` | Report supplement | official dev/test generation 로그의 latency/token usage 요약 |
| `hallucination_stress_questions.csv` | Stress supplement | unsupported/환각 유발 질문 10개 |
| `artifacts/evaluation/hallucination_stress_questions_eval.json` | Stress supplement | stress run용 eval JSON |
| `artifacts/generation/hallucination_stress_router_utility.jsonl` | Stress supplement | 현재 Utility Router stress 응답 로그 |
| `artifacts/generation/hallucination_stress_router_utility_rules.json` | Stress supplement | stress run에 사용된 router rules snapshot |
| `hallucination_stress_results.csv` | Stress supplement | 문항별 보류/환각 위험 판정표 |
| `hallucination_stress_summary.md` | Stress supplement | stress test 요약과 한계 |
| `artifacts/generation/router_utility_config.json` | Official config | dev-only calibration으로 고정된 Utility Router 설정 |
| `artifacts/evaluation/final_utility_comparison_table.csv` | Official result | dev/test 전체/by-type/by-route 비교표 |
| `artifacts/evaluation/final_utility_comparison_summary.md` | Official result | 최종 utility 비교 요약 |
| `artifacts/evaluation/final_utility_case_analysis.csv` | Official result | 대표 success/failure 사례 표 |
| `artifacts/evaluation/final_utility_case_analysis_summary.md` | Official result | 대표 사례 해석 요약 |
| `README.md` | Submission guide | 제출용 프로젝트/산출물 안내 |
| `ARTIFACT_INDEX.md` | Submission guide | artifact 색인 |

## Official Question Files

| path | count | note |
|---|---:|---|
| `artifacts/question_audit/questions_final_official.csv` | 41 | full official set |
| `artifacts/question_audit/questions_final_official_dev.csv` | 27 | dev-only calibration/evaluation split |
| `artifacts/question_audit/questions_final_official_test.csv` | 14 | frozen test split |

## Official Generation Logs

| path | split/system |
|---|---|
| `artifacts/generation/final_dev_llm_only.jsonl` | dev LLM Only |
| `artifacts/generation/final_dev_always_rag_dense.jsonl` | dev Always RAG dense |
| `artifacts/generation/final_dev_always_rag_rerank.jsonl` | dev Always RAG rerank |
| `artifacts/generation/final_dev_router_utility.jsonl` | dev Router utility |
| `artifacts/generation/final_test_llm_only.jsonl` | test LLM Only |
| `artifacts/generation/final_test_always_rag_dense.jsonl` | test Always RAG dense |
| `artifacts/generation/final_test_always_rag_rerank.jsonl` | test Always RAG rerank |
| `artifacts/generation/final_test_router_utility.jsonl` | test Router utility |

## Caution

- `question_type_classifier_rules.md`와 hallucination stress artifacts는 보고서 보강용이며, official test tuning에는 사용하지 않았다.
- `latency_token_usage_summary.csv`의 router latency는 cached baseline reuse 여부를 고려해 참고 지표로만 해석한다.
- Answer-level evaluation은 heuristic scaffold다.
