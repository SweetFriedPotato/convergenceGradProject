# Appendix Materials Index

최종보고서 및 제출 패키지에 포함하거나 참조할 산출물 목록이다. 각 항목은 역할, 보고서 사용 위치, 재현/검토 필요성을 함께 적었다.

| 파일명 | 역할 | 보고서 사용 절 | 재현 또는 검토 필요 여부 |
|---|---|---|---|
| `terminology_mapping.md` | 용어 표준표 | 서론/방법/용어 정의 | 검토 필요 |
| `router_feature_source_audit.md` | Utility Router feature 출처 감사 | 방법: Router 설계 | 검토 필요 |
| `artifacts/generation/router_utility_config.json` | 고정된 Utility Router config 및 계수 | 방법/실험 설정 | 재현 필요 |
| `artifacts/evaluation/router_utility_dev_calibration_summary.md` | dev-only calibration 요약 | 실험 설정/Dev calibration | 검토 필요 |
| `artifacts/evaluation/router_utility_dev_calibration.csv` | dev grid search 결과 | 부록/재현 자료 | 재현 필요 |
| `artifacts/evaluation/final_utility_comparison_table.csv` | 공식 dev/test 성능 비교 원표 | 결과 | 재현 필요 |
| `artifacts/evaluation/final_utility_comparison_summary.md` | 공식 utility 결과 요약 | 결과/논의 | 검토 필요 |
| `artifacts/evaluation/test_answer_eval_utility_summary.json` | test answer eval summary 및 metric 한계 | 평가 방법/결과 | 재현 필요 |
| `artifacts/evaluation/test_answer_eval_utility_per_question.csv` | test 문항별 answer eval | 부록/오류 분석 | 재현 필요 |
| `artifacts/question_audit/questions_final_official.csv` | official full question set 41문항 | 데이터/질문셋 | 재현 필요 |
| `artifacts/question_audit/questions_final_official_dev.csv` | official dev set 27문항 | 데이터/질문셋 | 재현 필요 |
| `artifacts/question_audit/questions_final_official_test.csv` | official test set 14문항 | 데이터/질문셋 | 재현 필요 |
| `question_type_classifier_rules.md` | 보강용 질문 유형 규칙 분류기 | 방법 보강/한계 | 검토 필요 |
| `question_type_classification_result.csv` | official 41문항 유형 분류 점검 결과 | 부록/질문셋 검증 | 검토 필요 |
| `question_type_classification_summary.md` | 질문 유형 분류 accuracy/confusion matrix | 질문셋 검증 | 검토 필요 |
| `latency_token_usage_summary.csv` | latency/token usage 집계 | 결과/효율성 분석 | 검토 필요 |
| `hallucination_stress_questions.csv` | 환각 유발 stress 질문 10개 | 부록/Robustness 점검 | 검토 필요 |
| `artifacts/evaluation/hallucination_stress_questions_eval.json` | stress run eval JSON | 부록/재현 자료 | 재현 필요 |
| `artifacts/generation/hallucination_stress_router_utility.jsonl` | stress 질문에 대한 현재 Router 응답 로그 | 부록/Robustness 점검 | 검토 필요 |
| `hallucination_stress_results.csv` | stress 문항별 보류/환각 위험 판정 | 결과 보강/논의 | 검토 필요 |
| `hallucination_stress_summary.md` | 환각 유발 테스트 요약 | 논의/한계 | 검토 필요 |
| `artifacts/evaluation/final_utility_case_analysis.csv` | 대표 success/failure 사례 원표 | 오류 분석/논의 | 검토 필요 |
| `artifacts/evaluation/final_utility_case_analysis_summary.md` | 대표 사례 및 taxonomy 요약 | 오류 분석/논의 | 검토 필요 |
| `README.md` | 제출용 프로젝트 안내 | 부록/제출 패키지 설명 | 검토 필요 |
| `ARTIFACT_INDEX.md` | 기존 artifact 색인 | 부록/제출 패키지 설명 | 검토 필요 |
| `report_facts_ko.md` | 최종보고서 작성용 통합 팩트 시트 | 보고서 작성 reference | 검토 필요 |
| `report_tables_ko.md` | 최종보고서 삽입용 표 모음 | 보고서 작성 reference | 검토 필요 |
| `appendix_materials_index.md` | 최종 appendix 제출물 색인 | 부록 | 검토 필요 |

## 제출 시 해석 주의

- 공식 test 결과, Utility 계수, 질문셋, evaluation metric은 이 index 작성 과정에서 수정하지 않았다.
- `question_type_classifier_*`와 hallucination stress 산출물은 보고서 보강용이며 공식 QA 성능 튜닝에는 사용하지 않았다.
- Answer-level evaluation은 heuristic scaffold이므로 manual review와 함께 해석해야 한다.
- Router latency는 cached baseline reuse가 포함된 참고 지표다.
