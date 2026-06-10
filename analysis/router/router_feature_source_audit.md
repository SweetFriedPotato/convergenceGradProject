# Router Feature Source Audit

## 확인 범위

이 문서는 현재 코드/아티팩트 기준으로 Utility Router의 feature가 어디서 산출되는지 확인한 보강 감사 기록이다. 라우터 계수는 수정하지 않았고, 공식 test 결과를 calibration에 사용하지 않았다.

## 코드 기준 결론

- `question_type`은 자동 분류 결과가 아니라 official question CSV에 들어 있는 수작업 라벨이다.
- `scripts/convert_final_questions_to_eval_json.py:40-43`에서 CSV의 `question_type` 값을 eval JSON으로 그대로 복사한다.
- `src/router.py:32-38`의 `RouterFeatures`가 라우터 입력 feature 스키마를 정의한다.
- `src/router.py:53-81`의 `type_scores`, `llm_scores`, `rerank_type_needs`가 질문 유형별 prior table이다.
- `src/router.py:109-126`의 `feature_values()`가 `T`, `L`, `R`, `Gap`, `E`, `C`, `M`을 계산/정규화한다.
- `src/router.py:128-148`의 `utility_scores()`가 `U_llm`, `U_dense`, `U_rerank`를 계산한다.
- `src/router.py:150-169`의 `decide()`가 utility argmax로 route를 선택한다.
- `src/router.py:178-205`의 `build_router_features()`가 retrieval 결과와 질문 문자열에서 feature를 구성한다.

## Utility 식

- `U_dense = alpha*T + beta*R + eta*Gap + delta*E - gamma*C`
- `U_rerank = alpha*T + beta*(1-Gap) + mu*M - gamma*C`
- `U_llm = lambda_llm*L - alpha*T - 0.05*E`
- `route = argmax(U_llm, U_dense, U_rerank)`

## 최종 계수

| coefficient | value |
|---|---:|
| alpha | 0.4 |
| beta | 0.2 |
| eta | 0.1 |
| delta | 0.1 |
| mu | 0.2 |
| gamma | 0.0 |
| lambda_llm | 0.5 |
| gap_scale | 0.12 |
| context_budget_tokens | 900 |

## Feature 출처

| feature | 코드 출처 | 의미 | 비고 |
|---|---|---|---|
| `question_type` | `questions_final_official*.csv` -> `convert_final_questions_to_eval_json.py:42` | 수작업 질문 유형 라벨 | 자동 분류기 없음 |
| `T` | `src/router.py:53-61`, `src/router.py:119` | question_type 기반 RAG 필요도 | `type_scores` table |
| `L` | `src/router.py:63-71`, `src/router.py:120` | question_type 기반 LLM-only 허용도 | `llm_scores` table |
| `R` | `src/router.py:185`, `src/router.py:113` | dense top-1 similarity | [0,1] clamp |
| `Gap` | `src/router.py:186-187`, `src/router.py:114` | top1-top2 similarity gap / gap_scale | 높을수록 dense 안정성 큼 |
| `E` | `src/router.py:203`, `src/router.py:116` | 질문에 corpus title이 직접 포함되는지 | title direct signal |
| `C` | `src/router.py:189-191`, `src/router.py:115` | retrieved context length / budget | cost proxy |
| `M` | `src/router.py:193-196`, `src/router.py:117` | rerank 필요도 | 유형 prior + 낮은 gap + broad/list lexical signal |

## T, L, M 상세

### T(q): question-type RAG need score

`T`는 질문 문장의 자동 분석 결과가 아니라 `question_type` 수작업 라벨을 `type_scores` table에 매핑한 값이다.

### L(q): question-type LLM-only allowance score

`L`도 `question_type` 수작업 라벨을 `llm_scores` table에 매핑한 값이다. FACT는 상대적으로 높고 SEARCH/COMPARE/MIXED는 낮게 설정되어 있다.

### M(q): rerank need score

`M`은 `build_router_features()`에서 계산되는 `rerank_need_score`이다.

`M = clamp01(0.55 * rerank_type_prior + 0.30 * (1 - normalized_gap) + 0.15 * broad_signal)`

여기서 `broad_signal`은 질문에 `찾`, `모두`, `계열`, `유물군`, `공통`, `요약`, `비교` 중 하나가 포함되면 1이다.

## question_type 자동 분류기 여부

코드 검색 결과, official pipeline 안에는 `question_type`을 LLM 또는 규칙으로 자동 분류하는 별도 모듈이 없다. 따라서 현재 공식 Utility Router의 `question_type` 입력은 질문셋 제작/audit 과정에서 CSV에 기록된 수작업 라벨로 해석해야 한다.

## Calibration 출처

`artifacts/generation/router_utility_config.json`에는 `"Utility router config selected using official dev only. Test files were not read."`와 `strict_note`가 기록되어 있다. 선택된 dev objective는 `1.063426166751773`이며 dev route distribution은 `{'rag_rerank': 23, 'rag_dense': 4}`이다.
