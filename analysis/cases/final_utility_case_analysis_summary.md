# Final Utility Case Analysis

This case analysis uses the final utility-router official dev/test outputs only.

## Category Coverage

- Router success: a005, n010, a004
- Router failure: q016, n007, q007
- Dense better than rerank: q007, q016
- Rerank better than dense: n010, n007
- LLM Only clear failure: a004, a005

## Representative Cases

| rank | split | qid | roles | route | failure | router_c | dense_c | rerank_c | llm_c | question |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | dev | a005 | router_good;llm_only_failure | rag_dense | none | 1.000 | 1.000 | 1.000 | 0.000 | 연잉군초상과 영조어진은 인물 표현 방식과 복식에서 어떻게 다르게 보인다고 설명돼? |
| 2 | dev | n010 | router_good;rerank_better_than_dense;llm_only_failure | rag_rerank | none | 1.000 | 0.500 | 1.000 | 0.000 | 책가도병풍 작품군을 찾아 병풍 형식과 화면에 반복되는 핵심 요소를 함께 정리해줘. |
| 3 | test | a004 | router_good;llm_only_failure | rag_dense | none | 1.000 | 1.000 | 1.000 | 0.000 | 영친왕의 망건과 탕건은 재료와 형태 설명에서 어떤 차이가 있어? |
| 4 | dev | q016 | router_bad;dense_better_than_rerank;generation_failure;llm_only_failure | rag_rerank | routing;generation | 0.000 | 0.500 | 0.000 | 0.000 | 두루주머니류 유물을 찾아 유형별 특징을 정리해줘. |
| 5 | test | n007 | router_bad;rerank_better_than_dense;llm_only_failure | rag_dense | routing | 0.500 | 0.500 | 1.000 | 0.000 | 모란도병풍 해설에서 공통적으로 강조되는 시각적 특징과 상징을 요약해줘. |
| 6 | test | q007 | router_bad;dense_better_than_rerank;llm_only_failure | rag_rerank | routing | 0.500 | 1.000 | 0.500 | 0.000 | 매화·대나무 중심 화면과 수묵 난초 중심 화면의 표현 기법 차이를 비교해줘. |
| 7 | dev | a002 | retrieval_failure | rag_rerank | retrieval | 0.000 | 0.000 | 0.000 | 0.000 | 장생도 계열 장지문 유물들을 찾아줘. |
| 8 | dev | n006 | retrieval_failure;evaluation_artifact | rag_rerank | retrieval;evaluation_artifact | 0.500 | 0.500 | 0.500 | 0.500 | 명성황후 한글편지 유물군을 모두 찾아줘. |
| 9 | dev | n004 | generation_failure;evaluation_artifact | rag_rerank | generation;evaluation_artifact | 0.000 | 0.000 | 0.000 | 0.000 | 일월오봉도 장지문 형식 유물들을 찾아줘. |
| 10 | test | n005 | generation_failure;retrieval_failure | rag_rerank | retrieval;generation | 0.000 | 0.000 | 0.000 | 0.000 | 책가도병풍 작품군을 찾아 병풍 폭수를 함께 알려줘. |

## Taxonomy

| type | representative cases | interpretation |
| --- | --- | --- |
| retrieval failure | a002, n006, n005 | Gold-id coverage is weak or incomplete, especially for family/list questions. |
| generation failure | q016, n004, n005 | Retrieved evidence may be available, but final answer grouping/listing misses gold criteria. |
| routing failure | q016, n007, q007 | Utility argmax selected a route that underperformed another frozen baseline path. |
| evaluation artifact | n006, n004 | Same-title alternatives, partial lists, or over-inclusive lists need manual review. |

### 1. a005 (dev, router_success)

- Question: 연잉군초상과 영조어진은 인물 표현 방식과 복식에서 어떻게 다르게 보인다고 설명돼?
- Chosen route: `rag_dense`
- Gold ids: `121,122`
- Used ids: `121,122,124,123,118`
- Why: Utility router chose rag_dense and matched the best baseline score while LLM Only over-generalized beyond CSV evidence.
- Failure type: `none`
- Report line: Utility routing works well for stable named comparisons with direct dense evidence.

| system | correctness | faithfulness | relevancy | ctx_gold | answer summary |
| --- | --- | --- | --- | --- | --- |
| LLM Only | 0.000 | 0.714 | 0.509 | 0.000 | 연잉군초상과 영조어진은 보통 다음처럼 인물 표현 방식 과 복식 에서 차이가 난다고 설명됩니다. - 인물 표현 방식 - 연잉군초상 : 왕이 되기 전의 모습이라 비교적 담담하고 절제된 초상 으로 보이며, 얼굴 표정·기세가 과도하게 강조되기보다 개인 초상에 가까운 분위기 로 설명됩니다. |
| Always RAG dense | 1.000 | 1.000 | 0.828 | 1.000 | 문맥 설명에 따르면 두 작품은 인물 표현 방식(구도·시선·얼굴 묘사) 과 복식(관복 vs 왕의 복식) 에서 다음처럼 다르게 보입니다. 1) 인물 표현 방식(구도·자세·시선) - 연잉군초상(연잉군 시절) : 좌안분면의 전신 교의좌상 으로, 공수 자세로 앉아 있는 전신 초상 입니다. 즉 몸 전체와 좌정 자세가 중심이 되게 그려졌다고 설명됩니다. |
| Always RAG rerank | 1.000 | 1.000 | 0.687 | 1.000 | 문맥에서 설명된 차이는 크게 인물 표현 방식(구도·표정 묘사) 과 복식(신분을 드러내는 옷차림) 에서 드러납니다. 1) 인물 표현 방식(구도·표정) - 연잉군초상 : 연잉군 시절의 초상으로, 좌안분면의 전신 교의좌상 (전신이 보이고 의자에 앉은 형식)이며 공수 자세 로 앉아 있는 모습으로 설명됩니다. |
| Router utility | 1.000 | 1.000 | 0.828 | 1.000 | 문맥 설명에 따르면 두 작품은 인물 표현 방식(구도·시선·얼굴 묘사) 과 복식(관복 vs 왕의 복식) 에서 다음처럼 다르게 보입니다. 1) 인물 표현 방식(구도·자세·시선) - 연잉군초상(연잉군 시절) : 좌안분면의 전신 교의좌상 으로, 공수 자세로 앉아 있는 전신 초상 입니다. 즉 몸 전체와 좌정 자세가 중심이 되게 그려졌다고 설명됩니다. |

### 2. n010 (dev, router_success)

- Question: 책가도병풍 작품군을 찾아 병풍 형식과 화면에 반복되는 핵심 요소를 함께 정리해줘.
- Chosen route: `rag_rerank`
- Gold ids: `42,43,44,45`
- Used ids: `44,43,45,42,109`
- Why: Utility router chose rag_rerank; rerank reached full heuristic correctness while dense was partial.
- Failure type: `none`
- Report line: Rerank is useful for family-set questions that require focused multi-record evidence.

| system | correctness | faithfulness | relevancy | ctx_gold | answer summary |
| --- | --- | --- | --- | --- | --- |
| LLM Only | 0.000 | 0.353 | 0.597 | 0.000 | 다음은 책가도병풍(冊架圖屛風) 작품군 을 묶어 볼 때, 공통적으로 확인되는 병풍 형식(구성) 과 화면에 반복되는 핵심 요소(도상) 를 함께 정리한 내용입니다. (개별 작품·소장처에 따라 예외가 있을 수 있습니다.) 1) 책가도병풍 작품군(유형) 정리 A. 책가도(책거리) 병풍 – ‘책장/선반’ 중심형 - 정의 : 화면에 책장(책가) 구조가 뚜렷하고, 칸칸이 물건이 진열된 형태가 중심. |
| Always RAG dense | 0.500 | 1.000 | 0.678 | 1.000 | 아래 문맥에서 ‘책가도병풍’(및 동의 범주인 책거리 그림 병풍) 작품군을 추려, 병풍/가리개 형식 과 화면에 반복되는 핵심 요소 를 함께 정리했습니다. 1) 작품군 목록(형식 중심 정리) record id 작품명 형식·폭수(크기) 기법 화면 구성/특징(문맥 근거) ---: --- --- --- --- 45 책가도병풍 10폭 병풍 / 각 39.5 × 161. |
| Always RAG rerank | 1.000 | 0.950 | 0.809 | 1.000 | 아래 문맥에서 작품명 ‘책가도병풍’으로 묶이는 작품군 (record id 42, 43, 44, 45)을 찾아, 형식(폭수/가리개 여부) 과 화면에 반복적으로 언급되는 핵심 요소 를 함께 정리했습니다. |
| Router utility | 1.000 | 0.950 | 0.809 | 1.000 | 아래 문맥에서 작품명 ‘책가도병풍’으로 묶이는 작품군 (record id 42, 43, 44, 45)을 찾아, 형식(폭수/가리개 여부) 과 화면에 반복적으로 언급되는 핵심 요소 를 함께 정리했습니다. |

### 3. a004 (test, router_success)

- Question: 영친왕의 망건과 탕건은 재료와 형태 설명에서 어떤 차이가 있어?
- Chosen route: `rag_dense`
- Gold ids: `146,147`
- Used ids: `147,146,159,155,149`
- Why: Utility router chose a RAG path and matched best baseline; LLM Only gave generic material distinctions.
- Failure type: `none`
- Report line: Closed-corpus grounding prevents familiar artifact terms from drifting into generic explanations.

| system | correctness | faithfulness | relevancy | ctx_gold | answer summary |
| --- | --- | --- | --- | --- | --- |
| LLM Only | 0.000 | 0.667 | 0.568 | 0.000 | 영친왕 망건 과 탕건 은 둘 다 머리 모양을 정리할 때 쓰는 관모류지만, 재료와 형태 설명의 초점이 다릅니다. - 재료 차이 - 망건 : 보통 말총(말의 털) 같은 가는 섬유를 엮어 만든 그물 형태 가 핵심 재료로 설명됩니다. |
| Always RAG dense | 1.000 | 1.000 | 0.689 | 1.000 | 영친왕 망건 과 탕건 은 둘 다 말총을 쓰지만, 재료 구성 과 형태(기능) 설명 에서 차이가 있습니다. 1) 재료(기법) 차이 - 영친왕 탕건(문서 1) : 말총 만으로 제작됨. - 영친왕 망건(문서 2) : 말총 + 호박 + 은 - 상부 중앙에 풍잠 장식 이 있고, 하부 좌우에 은으로 만든 관자 가 부착되어 있다고 설명됨. |
| Always RAG rerank | 1.000 | 1.000 | 0.707 | 1.000 | 영친왕의 탕건 과 망건 은 재료(기법)와 형태/구성 설명에서 다음 차이가 있습니다. 1) 재료(기법) 차이 - 영친왕 탕건(문서 1) : 말총 으로 제작 - 영친왕 망건(문서 2) : 말총 + 호박 + 은 - 특히 하부 좌우에 은으로 만든 관자 가 부착되어 있고, 상부 중앙에 풍잠 장식 이 있다고 설명됩니다. |
| Router utility | 1.000 | 1.000 | 0.689 | 1.000 | 영친왕 망건 과 탕건 은 둘 다 말총을 쓰지만, 재료 구성 과 형태(기능) 설명 에서 차이가 있습니다. 1) 재료(기법) 차이 - 영친왕 탕건(문서 1) : 말총 만으로 제작됨. - 영친왕 망건(문서 2) : 말총 + 호박 + 은 - 상부 중앙에 풍잠 장식 이 있고, 하부 좌우에 은으로 만든 관자 가 부착되어 있다고 설명됨. |

### 4. q016 (dev, router_failure)

- Question: 두루주머니류 유물을 찾아 유형별 특징을 정리해줘.
- Chosen route: `rag_rerank`
- Gold ids: `199,200,201,202,205`
- Used ids: `201,200,199,205,202`
- Why: Utility router chose rag_rerank, but dense scored higher; rerank had full context but weaker gold-answer coverage.
- Failure type: `routing;generation`
- Report line: Routing can fail when rerank retrieves right records but generation groups details in a way the gold scaffold under-credits.

| system | correctness | faithfulness | relevancy | ctx_gold | answer summary |
| --- | --- | --- | --- | --- | --- |
| LLM Only | 0.000 | 0.263 | 0.420 | 0.000 | 두루주머니류(허리띠나 옷고름 등에 달아 소지품을 넣던 주머니) 유물은 형태·용도·장식 방식에 따라 몇 가지 유형으로 정리할 수 있습니다. 아래는 박물관·유물 분류에서 흔히 쓰는 기준을 바탕으로 한 유형별 특징 요약 입니다. (기관/소장처에 따라 명칭이 조금씩 다를 수 있습니다. |
| Always RAG dense | 0.500 | 1.000 | 0.436 | 0.800 | 아래는 제공 문맥에서 “두루주머니(두루주머니류)” 로 확인되는 유물 5건을 추려, 유형별(장식·기법 중심) 특징을 정리한 내용입니다. --- 1) 금속 장식 부착형 두루주머니 해당 유물 - 금장식두루주머니 (record id=200) 유형 특징(문맥 근거) - 바탕/문양 : 홍색 화문단 바탕에 바위·파도·연꽃·불로초·원앙새 등을 오색실로 자수. |
| Always RAG rerank | 0.000 | 1.000 | 0.266 | 1.000 | 아래는 제공된 문맥(문서 1~5)에 등장하는 두루주머니류 유물 을 “유형(장식·기법·문양 중심)”으로 나누어 특징을 정리 한 것입니다. (문맥에 있는 정보만 정리) --- 1) 금·은사 징금수 중심의 문양형 두루주머니(궁낭 포함) ① 원수문두루주머니 (record id=201) - 바탕/재료 : 홍색 무문단(견) / 산호·나무·견사·은사·금사 사용 - 문양/기법 : - 중앙 원수문 을 금사·... |
| Router utility | 0.000 | 1.000 | 0.266 | 1.000 | 아래는 제공된 문맥(문서 1~5)에 등장하는 두루주머니류 유물 을 “유형(장식·기법·문양 중심)”으로 나누어 특징을 정리 한 것입니다. (문맥에 있는 정보만 정리) --- 1) 금·은사 징금수 중심의 문양형 두루주머니(궁낭 포함) ① 원수문두루주머니 (record id=201) - 바탕/재료 : 홍색 무문단(견) / 산호·나무·견사·은사·금사 사용 - 문양/기법 : - 중앙 원수문 을 금사·... |

### 5. n007 (test, router_failure)

- Question: 모란도병풍 해설에서 공통적으로 강조되는 시각적 특징과 상징을 요약해줘.
- Chosen route: `rag_dense`
- Gold ids: `53,54,55,56,59,60,61,62,63,64,65,66,67,68,69`
- Used ids: `53,66,65,64,63`
- Why: Utility router chose rag_dense, but rerank achieved higher correctness for the broad 모란도병풍 summary.
- Failure type: `routing`
- Report line: Broad summary questions may still need rerank even when dense looks stable.

| system | correctness | faithfulness | relevancy | ctx_gold | answer summary |
| --- | --- | --- | --- | --- | --- |
| LLM Only | 0.000 | 0.300 | 0.627 | 0.000 | 모란도병풍 해설에서 공통적으로 강조되는 내용은 대체로 다음으로 요약됩니다. - 시각적 특징(형식·표현) - 병풍의 연속 화면 을 따라 모란 가지와 꽃이 크게 펼쳐지며, 화면을 가득 채우는 장식성 이 두드러짐. - 만개한 큰 꽃송이 , 굵은 줄기와 풍성한 잎 등으로 화려함·풍요로움 을 시각적으로 강조. |
| Always RAG dense | 0.500 | 0.875 | 0.721 | 0.333 | 모란도병풍 해설에서 공통적으로 강조되는 시각적 특징 과 상징 은 다음과 같습니다. 1) 공통 시각적 특징 - 크고 화려한 모란꽃송이 를 중심으로, 화면(각 폭)을 가득 채우듯 크게 그려 넣어 장식성이 매우 강하게 느껴진다고 설명합니다. - 비단 바탕에 설채 로 그린 화훼화 병풍이라는 점이 반복됩니다. |
| Always RAG rerank | 1.000 | 1.000 | 0.758 | 0.267 | 모란도병풍 해설에서 공통적으로 강조되는 시각적 특징과 상징 은 다음처럼 요약할 수 있습니다. 1) 공통 시각적 특징(화면 구성·표현) - 크고 화려한 모란꽃송이 를 강조: 어른 손보다 더 크게(문서 1) 혹은 “크고 화려하게” 그려 화폭을 가득 채우는 방식이 반복적으로 언급됩니다(문서 1, 3, 4, 5). |
| Router utility | 0.500 | 0.875 | 0.721 | 0.333 | 모란도병풍 해설에서 공통적으로 강조되는 시각적 특징 과 상징 은 다음과 같습니다. 1) 공통 시각적 특징 - 크고 화려한 모란꽃송이 를 중심으로, 화면(각 폭)을 가득 채우듯 크게 그려 넣어 장식성이 매우 강하게 느껴진다고 설명합니다. - 비단 바탕에 설채 로 그린 화훼화 병풍이라는 점이 반복됩니다. |

### 6. q007 (test, router_failure)

- Question: 매화·대나무 중심 화면과 수묵 난초 중심 화면의 표현 기법 차이를 비교해줘.
- Chosen route: `rag_rerank`
- Gold ids: `9,10,11`
- Used ids: `10,9,11,109,46`
- Why: Utility router chose rag_rerank, but dense kept all gold evidence and scored higher.
- Failure type: `routing`
- Report line: Compact comparison questions can be better served by dense when top dense hits already cover the needed records.

| system | correctness | faithfulness | relevancy | ctx_gold | answer summary |
| --- | --- | --- | --- | --- | --- |
| LLM Only | 0.000 | 0.250 | 0.556 | 0.000 | 매화·대나무 중심 화면과 수묵 난초 중심 화면은 같은 문인화 계열이라도 붓질(필법), 먹의 운용, 화면 구성 에서 차이가 두드러집니다. 1) 붓질(필법) 차이 - 매화·대나무 중심 화면 - 대나무 : 줄기는 비교적 곧고 단단한 선으로 “쭉 뻗는” 필선이 강조되고, 마디(절) 표현이 리듬을 만듭니다. 잎은 짧고 날카로운 붓질이 여러 번 겹쳐 방향성과 속도를 드러냅니다. |
| Always RAG dense | 1.000 | 1.000 | 0.767 | 1.000 | 문맥에 근거해 보면, 매화·대나무 중심 화면(〈매죽도〉) 과 수묵 난초 중심 화면(〈묵란도〉) 은 재료 자체는 모두 “비단 바탕에 먹(수묵)” 계열이지만, 화면 구성(구도)과 함께 그려 넣는 요소, 먹 사용 방식의 강조점 에서 차이가 드러납니다. |
| Always RAG rerank | 0.500 | 1.000 | 0.682 | 1.000 | 매화·대나무 중심 화면(〈매죽도〉)과 수묵 난초 중심 화면(〈묵란도〉)은 같은 ‘비단 바탕에 수묵(먹)’ 기반 이지만, 문맥에서 확인되는 표현 기법·구성 방식에는 다음 차이가 드러납니다. 1) 화면 구성(구도) 방식의 차이 - 매화·대나무(〈매죽도〉) : - 2폭에 대나무(왼쪽 폭) , 매화(오른쪽 폭) 를 대상별로 분리 해 배치합니다. |
| Router utility | 0.500 | 1.000 | 0.682 | 1.000 | 매화·대나무 중심 화면(〈매죽도〉)과 수묵 난초 중심 화면(〈묵란도〉)은 같은 ‘비단 바탕에 수묵(먹)’ 기반 이지만, 문맥에서 확인되는 표현 기법·구성 방식에는 다음 차이가 드러납니다. 1) 화면 구성(구도) 방식의 차이 - 매화·대나무(〈매죽도〉) : - 2폭에 대나무(왼쪽 폭) , 매화(오른쪽 폭) 를 대상별로 분리 해 배치합니다. |

### 7. a002 (dev, retrieval_failure)

- Question: 장생도 계열 장지문 유물들을 찾아줘.
- Chosen route: `rag_rerank`
- Gold ids: `92,93,94,95,96,97,98,99`
- Used ids: `103,102,99,108,100`
- Why: RAG retrieved only a fraction of the gold 장생도장지문 family, so the answer under-lists the target group.
- Failure type: `retrieval`
- Report line: Family/list questions expose gold-record coverage limits even when answers are faithful to retrieved context.

| system | correctness | faithfulness | relevancy | ctx_gold | answer summary |
| --- | --- | --- | --- | --- | --- |
| LLM Only | 0.000 | 0.182 | 0.350 | 0.000 | “장생도(長生圖) 계열 장지문(障紙門)”은 보통 십장생(해·산·물·구름·소나무·거북·학·사슴·불로초·바위 등 장수 상징) 이나 장생(불로장생) 도상을 문짝(장지문) 화면에 그린/붙인 유형을 말합니다. |
| Always RAG dense | 0.000 | 1.000 | 0.400 | 0.375 | 제공된 문맥에서 ‘장생도 계열’의 ‘장지문’ 유물 로 확인되는 것은 모두 〈장생도장지문〉 이며, 다음 5건 이 검색됩니다(작품명 동일, record id만 다름). |
| Always RAG rerank | 0.000 | 1.000 | 0.400 | 0.125 | 제공된 문맥에서 ‘장생도 계열’의 ‘장지문’ 유물 로 확인되는 것은 모두 〈장생도장지문〉 이며, 다음 5건(record) 이 있습니다. - record id=99 작품명: 장생도장지문 (기법: 청록 산수법) - record id=100 작품명: 장생도장지문 (기법: 청록 산수법) - record id=102 작품명: 장생도장지문 (기법: 청록 산수법) - record id=103 작품명: 장... |
| Router utility | 0.000 | 1.000 | 0.400 | 0.125 | 제공된 문맥에서 ‘장생도 계열’의 ‘장지문’ 유물 로 확인되는 것은 모두 〈장생도장지문〉 이며, 다음 5건(record) 이 있습니다. - record id=99 작품명: 장생도장지문 (기법: 청록 산수법) - record id=100 작품명: 장생도장지문 (기법: 청록 산수법) - record id=102 작품명: 장생도장지문 (기법: 청록 산수법) - record id=103 작품명: 장... |

### 8. n006 (dev, retrieval_failure)

- Question: 명성황후 한글편지 유물군을 모두 찾아줘.
- Chosen route: `rag_rerank`
- Gold ids: `265,266,267,268,269,270`
- Used ids: `307,304,297,316,323`
- Why: Retrieved ids do not overlap gold ids, but many same-title 명성황후 한글편지 records appear outside the frozen gold set.
- Failure type: `retrieval;evaluation_artifact`
- Report line: Same-title clusters can make strict gold-id coverage look worse than semantic answer quality.

| system | correctness | faithfulness | relevancy | ctx_gold | answer summary |
| --- | --- | --- | --- | --- | --- |
| LLM Only | 0.500 | 0.429 | 0.640 | 0.000 | 현재 대화에 유물 DB(목록/메타데이터)나 검색 가능한 자료 가 연결되어 있지 않아, 제가 여기서 “명성황후 한글편지 유물군”을 전부 특정해 나열해 드리기는 어렵습니다(추측을 하면 오류 가능성이 큽니다). 대신, 아래 중 하나를 주시면 해당 범위 안에서 ‘명성황후 한글편지’ 유물군을 모두 추출 해 정리해 드릴게요. |
| Always RAG dense | 0.500 | 1.000 | 0.640 | 0.000 | 제공된 문맥에서 확인되는 「명성황후 한글편지」 유물군 은 총 5건 입니다(모두 작품명이 동일하며 record id로 구분됨). 1) record id=316 작품명=명성황후 한글편지 22.2 × 12.8 cm 2) record id=304 작품명=명성황후 한글편지 22.4 × 12.4 cm 3) record id=295 작품명=명성황후 한글편지 25.7 × 8. |
| Always RAG rerank | 0.500 | 1.000 | 0.640 | 0.000 | 제공된 문맥에서 확인되는 「명성황후 한글편지」 유물군 은 총 5건 입니다(모두 작품명이 동일하며 record id로 구분됨). 1. record id=297 작품명=명성황후 한글편지 - 크기: 22.5 × 12.4 cm 2. record id=304 작품명=명성황후 한글편지 - 크기: 22.4 × 12.4 cm 3. record id=307 작품명=명성황후 한글편지 - 크기: 22. |
| Router utility | 0.500 | 1.000 | 0.640 | 0.000 | 제공된 문맥에서 확인되는 「명성황후 한글편지」 유물군 은 총 5건 입니다(모두 작품명이 동일하며 record id로 구분됨). 1. record id=297 작품명=명성황후 한글편지 - 크기: 22.5 × 12.4 cm 2. record id=304 작품명=명성황후 한글편지 - 크기: 22.4 × 12.4 cm 3. record id=307 작품명=명성황후 한글편지 - 크기: 22. |

### 9. n004 (dev, generation_failure)

- Question: 일월오봉도 장지문 형식 유물들을 찾아줘.
- Chosen route: `rag_rerank`
- Gold ids: `88,89,90`
- Used ids: `91,90,89,88,100`
- Why: Gold context is present, but the generated list over-includes a related record and gets zero correctness.
- Failure type: `generation;evaluation_artifact`
- Report line: Generation/listing behavior remains a bottleneck after retrieval succeeds.

| system | correctness | faithfulness | relevancy | ctx_gold | answer summary |
| --- | --- | --- | --- | --- | --- |
| LLM Only | 0.000 | 0.000 | 0.312 | 0.000 | 일월오봉도(해·달·다섯 봉우리 도상)가 ‘장지문(障子門, 병풍처럼 세우는 문/가림문 계열)’ 형식 으로 제작·전승된 유물은 기관별로 명칭이 ‘장지문’, ‘장지’, ‘장지(문)’, ‘장지문형 병풍’ 등으로 다르게 등록되는 경우가 많습니다. |
| Always RAG dense | 0.000 | 1.000 | 0.388 | 1.000 | 제공된 문맥에서 ‘장지문’ 형식의 일월오봉도 유물 은 아래 4건입니다(모두 작품명: 일월오봉도장지문 ). - record id=88 일월오봉도장지문 - record id=89 일월오봉도장지문 - record id=90 일월오봉도장지문 - record id=91 일월오봉도장지문 참고로 record id=77 ‘일월오봉도병풍’ 은 장지문이 아니라 병풍 형식 이라 질문하신 “장지문 형식”에는 해당... |
| Always RAG rerank | 0.000 | 1.000 | 0.388 | 1.000 | 제공된 문맥에서 ‘일월오봉도’이면서 ‘장지문 형식’ 으로 확인되는 유물은 모두 「일월오봉도장지문」 이며, 다음 4건이 있습니다. - record id=88 작품명=일월오봉도장지문 - record id=89 작품명=일월오봉도장지문 - record id=90 작품명=일월오봉도장지문 - record id=91 작품명=일월오봉도장지문 참고로 문서 5의 「장생도장지문」(record id=100) 은... |
| Router utility | 0.000 | 1.000 | 0.388 | 1.000 | 제공된 문맥에서 ‘일월오봉도’이면서 ‘장지문 형식’ 으로 확인되는 유물은 모두 「일월오봉도장지문」 이며, 다음 4건이 있습니다. - record id=88 작품명=일월오봉도장지문 - record id=89 작품명=일월오봉도장지문 - record id=90 작품명=일월오봉도장지문 - record id=91 작품명=일월오봉도장지문 참고로 문서 5의 「장생도장지문」(record id=100) 은... |

### 10. n005 (test, generation_failure)

- Question: 책가도병풍 작품군을 찾아 병풍 폭수를 함께 알려줘.
- Chosen route: `rag_rerank`
- Gold ids: `42,43,44,45`
- Used ids: `45,44,43,35,37`
- Why: RAG lists three 책가도병풍 records and misses one gold record, combining retrieval miss and incomplete final enumeration.
- Failure type: `retrieval;generation`
- Report line: Closed-family list questions are brittle: one missing member can collapse the heuristic score.

| system | correctness | faithfulness | relevancy | ctx_gold | answer summary |
| --- | --- | --- | --- | --- | --- |
| LLM Only | 0.000 | 0.375 | 0.492 | 0.000 | 현재 질문만으로는 “어느 소장처/전시/DB(예: 국립고궁박물관, 국립중앙박물관, 문화재청 국가유산포털 등)”에서 책가도병풍 ‘작품군’ 을 찾는지 기준이 없어, 특정 작품군을 단정해 폭수(몇 폭)를 함께 목록화하기가 어렵습니다. 기관·DB마다 ‘작품군’ 분류와 표기(예: 책가도 8폭, 10폭 등)가 다를 수 있습니다. |
| Always RAG dense | 0.000 | 1.000 | 0.492 | 0.750 | 문맥에서 확인되는 책가도병풍 작품군 과 병풍 폭수 는 다음과 같습니다. - record id=45 책가도병풍 : 10폭 병풍 (각 39.5 × 161.7 cm) - record id=44 책가도병풍 : 6폭 병풍 - record id=43 책가도병풍 : 6폭 병풍 |
| Always RAG rerank | 0.000 | 1.000 | 0.492 | 0.750 | 문맥에서 확인되는 책가도병풍 작품군 과 병풍 폭수 는 다음과 같습니다. - record id=45 책가도병풍 : 10폭 병풍 (각 39.5 × 161.7 cm) - record id=44 책가도병풍 : 6폭 병풍 - record id=43 책가도병풍 : 6폭 병풍 |
| Router utility | 0.000 | 1.000 | 0.492 | 0.750 | 문맥에서 확인되는 책가도병풍 작품군 과 병풍 폭수 는 다음과 같습니다. - record id=45 책가도병풍 : 10폭 병풍 (각 39.5 × 161.7 cm) - record id=44 책가도병풍 : 6폭 병풍 - record id=43 책가도병풍 : 6폭 병풍 |

