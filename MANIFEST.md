# MANIFEST

이 저장소는 조선 왕실 유물 QA 선택형 RAG 최종 평가와 재현 검토에 필요한 파일만 모은 것이다. 원본 워크스페이스 파일은 삭제하지 않았고, pre-utility/old/draft/temp/cache/secret 파일은 제외했다.

## 연구 요약

- 제목: 조선 왕실 유물 질의응답을 위한 효용 점수 기반 선택형 RAG 시스템의 설계와 평가
- 데이터: 조선 왕실 유물 475건, 1유물 1문서 코퍼스
- 문항: 전체 41개, 개발 집합 27개, 평가 집합 14개
- 비교 시스템: 비검색 답변 방식, 밀집검색 기반 RAG, 재순위화 기반 RAG, 효용 점수 기반 경로 선택기
- 최종 해석: 검색 기반 응답의 필요성을 확인하고, 선택형 경로 결정 구조의 가능성과 한계를 분석한다. 선택형 RAG가 고정형 RAG보다 우수하다고 주장하지 않는다.

## README 수정 요약

- 선택형 RAG가 고정형 RAG보다 우수하다는 식의 표현을 배제하고, 최종 결과 해석을 검색 기반 응답의 필요성과 선택형 경로 결정 구조의 가능성/한계로 정리함.
- question_type은 LLM 자동 분류가 아니라 문항 구축 단계의 수작업 라벨임을 명시함.
- 규칙 기반 질문 유형 분류기는 수작업 라벨의 표면적 일관성 점검용이며 최종 QA 성능 향상이나 계수 선택에 사용하지 않았다고 명시함.
- latency_weight=0.0을 명시하고 비용 최적화형 라우터가 아니라 품질 우선 검색 경로 선택기라고 설명함.
- 환각 유발 질문 점검은 최종 계수 선택이나 평가 문항 조정에 사용하지 않은 보조 분석임을 명시함.
- 전체 41문항, 개발 27문항, 평가 14문항 및 최종 평가 수치를 최신 결과와 맞춤.
- 클론 후 설치와 최종 평가 표 확인을 위한 빠른 검토 절차를 추가함.

## 포함 파일 목록

| 파일 | 역할 |
|---|---|
| `.gitignore` | GitHub 업로드 제외 규칙 |
| `ARTIFACT_INDEX.md` | 산출물 색인 |
| `FILE_LIST.txt` | 레포 검산용 전체 파일 목록 |
| `MANIFEST.md` | 포함 파일/누락/제외 내역 |
| `README.md` | 재현 자료 안내 및 빠른 검토 절차 |
| `analysis/cases/final_utility_case_analysis.csv` | 검토용 대표 사례 분석 사본 |
| `analysis/cases/final_utility_case_analysis_summary.md` | 검토용 대표 사례 분석 사본 |
| `analysis/hallucination/hallucination_stress_questions.csv` | 환각 유발 질문 보조 분석 |
| `analysis/hallucination/hallucination_stress_results.csv` | 환각 유발 질문 보조 분석 |
| `analysis/hallucination/hallucination_stress_summary.md` | 환각 유발 질문 보조 분석 |
| `analysis/question_type/question_type_classification_result.csv` | 질문 유형 보조 분석 |
| `analysis/question_type/question_type_classification_summary.md` | 질문 유형 보조 분석 |
| `analysis/question_type/question_type_classifier_rules.md` | 질문 유형 보조 분석 |
| `analysis/report_reference/latency_token_usage_summary.csv` | 최종 평가/용어/latency 통합 reference |
| `analysis/report_reference/report_facts_ko.md` | 최종 평가/용어/latency 통합 reference |
| `analysis/report_reference/report_tables_ko.md` | 최종 평가/용어/latency 통합 reference |
| `analysis/report_reference/terminology_mapping.md` | 최종 평가/용어/latency 통합 reference |
| `analysis/router/router_feature_source_audit.md` | Router feature 출처 감사 |
| `appendix_materials_index.md` | 산출물 색인 |
| `artifacts/corpus/chunk_stats.json` | 최종 1유물 1문서 코퍼스 산출물 |
| `artifacts/corpus/corpus.csv` | 최종 1유물 1문서 코퍼스 산출물 |
| `artifacts/corpus/corpus.json` | 최종 1유물 1문서 코퍼스 산출물 |
| `artifacts/embeddings/intfloat_multilingual-e5-base_doc_embeddings.npy` | 검색 재현용 index/embedding artifact |
| `artifacts/embeddings/nlpai-lab_KoE5_doc_embeddings.npy` | 검색 재현용 index/embedding artifact |
| `artifacts/evaluation/dev_answer_eval_utility_by_gold_group.csv` | 최종 answer-level evaluation 산출물 |
| `artifacts/evaluation/dev_answer_eval_utility_by_role.csv` | 최종 answer-level evaluation 산출물 |
| `artifacts/evaluation/dev_answer_eval_utility_by_route.csv` | 최종 answer-level evaluation 산출물 |
| `artifacts/evaluation/dev_answer_eval_utility_by_type.csv` | 최종 answer-level evaluation 산출물 |
| `artifacts/evaluation/dev_answer_eval_utility_per_question.csv` | 최종 answer-level evaluation 산출물 |
| `artifacts/evaluation/dev_answer_eval_utility_summary.json` | 최종 answer-level evaluation 산출물 |
| `artifacts/evaluation/final_utility_case_analysis.csv` | 대표 success/failure 사례 분석 |
| `artifacts/evaluation/final_utility_case_analysis_summary.md` | 대표 success/failure 사례 분석 |
| `artifacts/evaluation/final_utility_comparison_summary.md` | 최종 answer-level evaluation 산출물 |
| `artifacts/evaluation/final_utility_comparison_table.csv` | 최종 answer-level evaluation 산출물 |
| `artifacts/evaluation/hallucination_stress_questions_eval.json` | 환각 stress eval JSON |
| `artifacts/evaluation/model_comparison/embedding_comparison_summary.csv` | KoE5 vs multilingual-e5 임베딩 비교 산출물 |
| `artifacts/evaluation/model_comparison/embedding_comparison_summary.json` | KoE5 vs multilingual-e5 임베딩 비교 산출물 |
| `artifacts/evaluation/model_comparison/intfloat_multilingual-e5-base_details.csv` | KoE5 vs multilingual-e5 임베딩 비교 산출물 |
| `artifacts/evaluation/model_comparison/intfloat_multilingual-e5-base_metrics.json` | KoE5 vs multilingual-e5 임베딩 비교 산출물 |
| `artifacts/evaluation/model_comparison/intfloat_multilingual-e5-base_metrics_by_type.json` | KoE5 vs multilingual-e5 임베딩 비교 산출물 |
| `artifacts/evaluation/model_comparison/nlpai-lab_KoE5_details.csv` | KoE5 vs multilingual-e5 임베딩 비교 산출물 |
| `artifacts/evaluation/model_comparison/nlpai-lab_KoE5_metrics.json` | KoE5 vs multilingual-e5 임베딩 비교 산출물 |
| `artifacts/evaluation/model_comparison/nlpai-lab_KoE5_metrics_by_type.json` | KoE5 vs multilingual-e5 임베딩 비교 산출물 |
| `artifacts/evaluation/retrieval_details.csv` | 검색 평가 로그/요약 |
| `artifacts/evaluation/retrieval_metrics.json` | 검색 평가 로그/요약 |
| `artifacts/evaluation/retrieval_metrics_by_type.json` | 검색 평가 로그/요약 |
| `artifacts/evaluation/router_utility_dev_calibration.csv` | 개발 집합 계수 선택 결과 |
| `artifacts/evaluation/router_utility_dev_calibration_summary.md` | 개발 집합 계수 선택 결과 |
| `artifacts/evaluation/test_answer_eval_utility_by_gold_group.csv` | 최종 answer-level evaluation 산출물 |
| `artifacts/evaluation/test_answer_eval_utility_by_role.csv` | 최종 answer-level evaluation 산출물 |
| `artifacts/evaluation/test_answer_eval_utility_by_route.csv` | 최종 answer-level evaluation 산출물 |
| `artifacts/evaluation/test_answer_eval_utility_by_type.csv` | 최종 answer-level evaluation 산출물 |
| `artifacts/evaluation/test_answer_eval_utility_per_question.csv` | 최종 answer-level evaluation 산출물 |
| `artifacts/evaluation/test_answer_eval_utility_summary.json` | 최종 answer-level evaluation 산출물 |
| `artifacts/generation/final_dev_always_rag_dense.jsonl` | 최종 dev/test generation 및 router 출력 로그 |
| `artifacts/generation/final_dev_always_rag_rerank.jsonl` | 최종 dev/test generation 및 router 출력 로그 |
| `artifacts/generation/final_dev_llm_only.jsonl` | 최종 dev/test generation 및 router 출력 로그 |
| `artifacts/generation/final_dev_router_utility.jsonl` | 최종 dev/test generation 및 router 출력 로그 |
| `artifacts/generation/final_dev_router_utility_rules.json` | 최종 dev/test generation 및 router 출력 로그 |
| `artifacts/generation/final_test_always_rag_dense.jsonl` | 최종 dev/test generation 및 router 출력 로그 |
| `artifacts/generation/final_test_always_rag_rerank.jsonl` | 최종 dev/test generation 및 router 출력 로그 |
| `artifacts/generation/final_test_llm_only.jsonl` | 최종 dev/test generation 및 router 출력 로그 |
| `artifacts/generation/final_test_router_utility.jsonl` | 최종 dev/test generation 및 router 출력 로그 |
| `artifacts/generation/final_test_router_utility_rules.json` | 최종 dev/test generation 및 router 출력 로그 |
| `artifacts/generation/hallucination_stress_router_utility.jsonl` | 환각 stress Router 응답 로그/설정 snapshot |
| `artifacts/generation/hallucination_stress_router_utility_rules.json` | 환각 stress Router 응답 로그/설정 snapshot |
| `artifacts/generation/router_utility_config.json` | dev-only로 고정된 Utility Router 설정 |
| `artifacts/index/intfloat_multilingual-e5-base_faiss.index` | 검색 재현용 index/embedding artifact |
| `artifacts/index/intfloat_multilingual-e5-base_metadata.json` | 검색 재현용 index/embedding artifact |
| `artifacts/index/metadata.json` | 검색 재현용 index/embedding artifact |
| `artifacts/index/nlpai-lab_KoE5_faiss.index` | 검색 재현용 index/embedding artifact |
| `artifacts/index/nlpai-lab_KoE5_metadata.json` | 검색 재현용 index/embedding artifact |
| `artifacts/question_audit/questions_final_official.csv` | 공식 문항 집합 및 eval JSON |
| `artifacts/question_audit/questions_final_official_dev.csv` | 공식 문항 집합 및 eval JSON |
| `artifacts/question_audit/questions_final_official_dev_eval.json` | 공식 문항 집합 및 eval JSON |
| `artifacts/question_audit/questions_final_official_eval.json` | 공식 문항 집합 및 eval JSON |
| `artifacts/question_audit/questions_final_official_test.csv` | 공식 문항 집합 및 eval JSON |
| `artifacts/question_audit/questions_final_official_test_eval.json` | 공식 문항 집합 및 eval JSON |
| `artifacts/question_audit/questions_final_split_summary.md` | 공식 문항 집합 및 eval JSON |
| `configs/config.yaml` | 재현용 설정 파일 |
| `configs/model_config.yaml` | 재현용 설정 파일 |
| `data/joseon_yumul.csv` | 정제 데이터 475건 |
| `joseon_yumul.csv` | 정제 데이터 475건 |
| `questions/questions_final_official.csv` | 검토용 공식 문항 CSV 사본 |
| `questions/questions_final_official_dev.csv` | 검토용 공식 문항 CSV 사본 |
| `questions/questions_final_official_test.csv` | 검토용 공식 문항 CSV 사본 |
| `requirements.txt` | Python 의존성 목록 |
| `router/router.py` | 효용 점수 기반 Router 구현/감사 사본 |
| `router/router_feature_source_audit.md` | 효용 점수 기반 Router 구현/감사 사본 |
| `scripts/build_corpus.py` | 재현용 실행 script |
| `scripts/build_index.py` | 재현용 실행 script |
| `scripts/calibrate_utility_router.py` | 재현용 실행 script |
| `scripts/convert_final_questions_to_eval_json.py` | 재현용 실행 script |
| `scripts/evaluate_answers.py` | 재현용 실행 script |
| `scripts/profile_eval_set.py` | 재현용 실행 script |
| `scripts/run_always_rag.py` | 재현용 실행 script |
| `scripts/run_embedding_comparison.py` | 재현용 실행 script |
| `scripts/run_llm_only.py` | 재현용 실행 script |
| `scripts/run_rerank_eval.py` | 재현용 실행 script |
| `scripts/run_retrieval_eval.py` | 재현용 실행 script |
| `scripts/run_router_eval.py` | 재현용 실행 script |
| `scripts/search_demo.py` | 재현용 실행 script |
| `src/__init__.py` | 재현용 source code |
| `src/answer_eval.py` | 재현용 source code |
| `src/chunking.py` | 재현용 source code |
| `src/config.py` | 재현용 source code |
| `src/corpus_builder.py` | 재현용 source code |
| `src/data_loader.py` | 재현용 source code |
| `src/embedder.py` | 재현용 source code |
| `src/evaluate_retrieval.py` | 재현용 source code |
| `src/generator.py` | 재현용 source code |
| `src/index_builder.py` | 재현용 source code |
| `src/reranker.py` | 재현용 source code |
| `src/retriever.py` | 재현용 source code |
| `src/router.py` | 재현용 source code |
| `src/schemas.py` | 재현용 source code |
| `src/utils.py` | 재현용 source code |

## 누락된 권장 파일

| 파일명 | 역할 | 누락 이유 |
|---|---|---|
| `최신 보고서 PDF` | 보고서 본문 | 현재 워크스페이스에 PDF/DOCX/HWP/HWPX 파일이 없음 |
| `최신 보고서 DOCX 또는 HWP` | 보고서 원본 편집 파일 | 현재 워크스페이스에 PDF/DOCX/HWP/HWPX 파일이 없음 |

## 제외한 주요 폴더 또는 파일 유형

- .git, 가상환경(.venv/venv/env 계열), __pycache__, .ipynb_checkpoints, node_modules
- .env, .env.example, API key/secret/token 파일 및 인증 정보
- artifacts/archive/pre_utility_test 이하 pre-utility 결과
- final_dev_router.jsonl, final_dev_router_v2.jsonl 등 old/v1/v2 router 결과
- always_rag_*_dev.jsonl, llm_only_dev.jsonl, router_dev*.jsonl 등 공식 final prefix가 아닌 중간 generation 로그
- questions_v2*, questions_final_freeze*, manual_review* 등 질문셋 구축 중간 산출물
- rerank/experiments, rerank/analysis의 개별 튜닝 중간 산출물
- 임시/백업/초안/캐시 파일

## 포함 여부 판단 메모

- `artifacts/index/`와 `artifacts/embeddings/`는 최종 검색 재현을 빠르게 확인할 수 있도록 포함했다.
- `artifacts/evaluation/model_comparison/`은 KoE5 vs multilingual-e5 비교 근거로 포함했다.
- `analysis/hallucination/`과 관련 stress generation 로그는 보조 분석이며 최종 계수 선택이나 평가 문항 조정에는 사용하지 않았다.
- pre-utility archive와 router v1/v2 결과는 최종 평가 공식 결과가 아니므로 제외했다.

## 제외 대상 점검

- `.env`, secret/key/token 파일, `__pycache__`, archive/pre-utility, old router 결과는 저장소 파일 목록에서 발견되지 않았다.
