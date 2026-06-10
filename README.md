# 조선 왕실 유물 QA 선택형 RAG 재현 자료

이 자료는 **조선 왕실 유물 질의응답을 위한 효용 점수 기반 선택형 RAG 시스템의 설계와 평가**에 사용된 최종 평가 및 보조 분석 산출물을 정리한 것이다.

## 연구 범위

- 데이터: `joseon_yumul.csv` 475건
- 코퍼스: 1유물 1문서, no-split 구성
- 문항 집합: 전체 41문항, 개발 집합 27문항, 평가 집합 14문항
- 비교 시스템:
  - 비검색 답변 방식: `LLM Only`
  - 밀집검색 기반 RAG: `Always RAG dense`
  - 재순위화 기반 RAG: `Always RAG rerank`
  - 효용 점수 기반 경로 선택기: `Router utility`

## 핵심 평가 결과

최종 평가는 개발 집합에서 고정한 효용 점수 기반 라우터 설정을 평가 집합에 1회 적용한 결과이다.

| system | 평가 문항 수 | 정답성 | 근거 충실성 | 관련성 |
|---|---:|---:|---:|---:|
| 비검색 답변 방식 | 14 | 0.071 | 0.469 | 0.555 |
| 밀집검색 기반 RAG | 14 | 0.500 | 0.963 | 0.622 |
| 재순위화 기반 RAG | 14 | 0.500 | 0.982 | 0.621 |
| 효용 점수 기반 경로 선택기 | 14 | 0.464 | 0.971 | 0.619 |

효용 점수 기반 경로 선택기는 비검색 답변 방식보다 높은 정답성과 근거 충실성을 보였지만, 정답성 기준으로 밀집검색 기반 RAG와 재순위화 기반 RAG를 상회하지는 못했다. 따라서 본 결과는 고정형 RAG 대비 선택형 RAG의 우월성을 주장하기보다, **검색 기반 응답의 필요성**과 **선택형 경로 결정 구조의 가능성과 한계**를 분석하는 근거로 해석한다.

## 효용 점수 기반 경로 선택기

라우터는 다음 세 경로의 효용 점수를 계산하고 가장 큰 값을 갖는 경로를 선택한다.

- `U_dense = alpha*T + beta*R + eta*Gap + delta*E - gamma*C`
- `U_rerank = alpha*T + beta*(1-Gap) + mu*M - gamma*C`
- `U_llm = lambda_llm*L - alpha*T - 0.05*E`

최종 계수는 개발 집합에서만 선택했다. 평가 집합은 고정된 설정을 1회 적용했다.

| coefficient | value |
|---|---:|
| alpha | 0.4 |
| beta | 0.2 |
| eta | 0.1 |
| delta | 0.1 |
| mu | 0.2 |
| gamma | 0.0 |
| lambda_llm | 0.5 |
| latency_weight | 0.0 |

`latency_weight`가 0.0이므로 현재 라우터는 비용 최적화형 라우터가 아니라 정답성/근거 충실성 중심의 품질 우선 검색 경로 선택기에 가깝다.

## 질문 유형 라벨

`question_type`은 LLM이 자동 분류한 값이 아니라 문항 구축 단계에서 부여한 수작업 라벨이다. 보조 분석으로 포함된 규칙 기반 질문 유형 분류기는 수작업 라벨의 표면적 일관성을 점검하기 위한 것이며, 최종 QA 성능 향상이나 라우터 계수 선택에는 사용하지 않았다.

## 평가 방식과 한계

답변 평가는 `correctness`, `faithfulness`, `relevancy` 등을 산출하는 heuristic scaffold이다. 이 평가는 시스템 간 구조화 비교와 수동 검토 우선순위 설정에는 유용하지만, 최종 정답 판정기로 과신해서는 안 된다.

주요 한계는 다음과 같다.

- 평가 집합이 14문항으로 작다.
- 문항 유형 라벨은 수작업 라벨이다.
- 라우터 latency는 cached baseline reuse가 포함된 로그 기준 참고 지표다.
- family/list 질문에서는 retrieval coverage와 generation enumeration이 주요 병목으로 남아 있다.
- 환각 유발 질문 점검은 보조 분석이며 최종 계수 선택이나 평가 문항 조정에는 사용하지 않았다.

## 재현에 필요한 주요 파일

- 데이터: `joseon_yumul.csv` 및 검토용 사본 `data/joseon_yumul.csv`
- 문항 집합: `questions/questions_final_official*.csv` 및 재현용 `artifacts/question_audit/questions_final_official*.csv`
- 소스 코드: `src/`, `scripts/`
- 설정: `configs/config.yaml`, `configs/model_config.yaml`, `artifacts/generation/router_utility_config.json`
- 최종 생성 로그: `artifacts/generation/final_dev_*.jsonl`, `artifacts/generation/final_test_*.jsonl`
- 최종 평가 결과: `artifacts/evaluation/final_utility_comparison_table.csv`, `artifacts/evaluation/test_answer_eval_utility_summary.json`
- 보조 분석: `analysis/question_type/`, `analysis/hallucination/`, `analysis/cases/`

자세한 포함 파일과 역할은 `MANIFEST.md`와 `appendix_materials_index.md`를 참조한다.

## 재현 참고

Python 패키지는 `requirements.txt`를 기준으로 설치한다. OpenAI-compatible generation을 다시 실행하려면 별도의 API 환경 변수가 필요하지만, 재현 자료에는 `.env`나 인증 정보를 포함하지 않는다. 최종 평가 검토는 포함된 JSONL/CSV 로그만으로도 가능하다.

## 빠른 검토 절차

```bash
git clone https://github.com/SweetFriedPotato/convergenceGradProject.git
cd convergenceGradProject
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

포함된 최종 결과를 확인하려면 다음 파일을 먼저 보면 된다.

```bash
sed -n '1,220p' MANIFEST.md
sed -n '1,220p' analysis/report_reference/report_facts_ko.md
sed -n '1,220p' analysis/report_reference/report_tables_ko.md
```

최종 평가 표는 아래 파일에 있다.

```bash
python - <<'PY'
import csv
path = "artifacts/evaluation/final_utility_comparison_table.csv"
with open(path, encoding="utf-8-sig", newline="") as f:
    for row in csv.DictReader(f):
        if row["section"] == "overall" and row["split"] == "test":
            print(row["system"], row["avg_correctness"], row["avg_faithfulness"], row["avg_relevancy"])
PY
```

생성 모델을 다시 호출하지 않고도 최종 평가 로그와 산출물은 검토할 수 있다. generation을 새로 실행하려면 OpenAI-compatible API 환경 변수를 별도로 설정해야 하며, 이 저장소에는 인증 정보를 포함하지 않는다.
