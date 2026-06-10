# Question Type Classification Summary

## 결론

- 대상: official final question set 41문항
- Gold label 출처: `artifacts/question_audit/questions_final_official.csv`의 수작업 `question_type`
- 분류기: `question_type_classifier_rules.md`의 deterministic lexical rules
- Accuracy: 41/41 = 1.000

## Confusion Matrix

| gold \ predicted | FACT | SEARCH | COMPARE | SUMMARY | MIXED |
|---|---:|---:|---:|---:|---:|
| FACT | 7 | 0 | 0 | 0 | 0 |
| SEARCH | 0 | 8 | 0 | 0 | 0 |
| COMPARE | 0 | 0 | 9 | 0 | 0 |
| SUMMARY | 0 | 0 | 0 | 7 | 0 |
| MIXED | 0 | 0 | 0 | 0 | 10 |

## 해석

- 현재 공식 라우터는 이 분류기를 호출하지 않는다. 라우터 입력 `question_type`은 질문셋 제작/audit 단계에서 기록된 수작업 라벨이다.
- 본 규칙 분류기는 교수 피드백 대응을 위한 보강 실험이며, official dev/test QA 성능 튜닝에는 사용하지 않았다.
- 41문항에서는 문장 패턴이 비교적 명확해 수작업 라벨을 모두 재현했지만, 새로운 자연 질문에 대한 일반화 성능은 별도 검증이 필요하다.
