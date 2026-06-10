# Question Type Classifier Rules

## 목적

현재 official pipeline에는 `question_type` 자동 분류기가 없고, `question_type`은 official question CSV의 수작업 라벨이다. 이 파일은 보고서 보강용으로, 41개 official 질문의 수작업 라벨을 단순 규칙으로 어느 정도 재현할 수 있는지 확인하기 위한 별도 분류기 정의이다.

이 규칙 분류기는 Utility Router 계수 선택이나 final test 성능 개선에 사용하지 않았다.

## Label Set

- `FACT`: 단일 유물/속성 설명 중심 질문
- `SEARCH`: 유물 또는 작품군을 찾아 나열하는 질문
- `COMPARE`: 둘 이상의 대상의 공통점/차이를 비교하는 질문
- `SUMMARY`: 유물군 해설의 핵심을 요약하는 질문
- `MIXED`: 검색/선택과 설명/정리/비교가 결합된 복합 질문

## Deterministic Rules

규칙은 위에서 아래 순서로 적용한다.

1. `비교`, `차이`, `공통점과 차이`, `어떻게 다른지` 등 명시적 비교 표현이 있으면 `COMPARE`.
2. `유물군을 바탕으로`, `계열 유물을 중심으로`처럼 유물군 근거와 설명 요청이 결합되면 `MIXED`.
3. `찾` 또는 `골라`와 함께 `정리`, `설명`, `함께 설명`, `같이 설명`이 있으면 `MIXED`.
4. `찾아`, `모두 찾아`, `사례들을 찾아`, `작품군을 찾아` 등 찾기/나열 중심 표현이면 `SEARCH`.
5. `요약`, `짧게 요약`, `간단히 요약`이 있으면 `SUMMARY`.
6. 위 조건에 걸리지 않으면 `FACT`.

## 해석 주의

이 규칙은 official 41문항의 표면 표현을 재현하는 보강 분석용이다. 실제 운영 환경에서 새로운 사용자 질문을 안정적으로 분류하려면 별도 held-out 질문셋과 error analysis가 필요하다.
