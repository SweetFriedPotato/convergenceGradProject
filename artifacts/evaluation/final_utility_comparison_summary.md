# Final Utility Comparison Summary

This summary uses the utility-router official run. Pre-utility test artifacts were archived and excluded from official results.

## Utility Formula

- `U_dense`: `alpha*T + beta*R + eta*Gap + delta*E - gamma*C`
- `U_rerank`: `alpha*T + beta*(1-Gap) + mu*M - gamma*C`
- `U_llm`: `lambda_llm*L - alpha*T - 0.05*E`
- `route`: `argmax(U_llm, U_dense, U_rerank)`

## Selected Coefficients

- `alpha`: 0.4
- `beta`: 0.2
- `eta`: 0.1
- `delta`: 0.1
- `mu`: 0.2
- `gamma`: 0.0
- `lambda_llm`: 0.5

## Dev Overall

| split | system | n | correctness | faithfulness | relevancy | latency_sec | ctx_gold |
| --- | --- | --- | --- | --- | --- | --- | --- |
| dev | LLM Only | 27 | 0.204 | 0.471 | 0.530 | 7.726 | 0.000 |
| dev | Always RAG dense | 27 | 0.463 | 0.947 | 0.593 | 6.805 | 0.731 |
| dev | Always RAG rerank | 27 | 0.444 | 0.943 | 0.586 | 6.557 | 0.622 |
| dev | Router utility | 27 | 0.444 | 0.943 | 0.591 | 6.675 | 0.622 |

## Test Overall

| split | system | n | correctness | faithfulness | relevancy | latency_sec | ctx_gold |
| --- | --- | --- | --- | --- | --- | --- | --- |
| test | LLM Only | 14 | 0.071 | 0.469 | 0.555 | 12.230 | 0.000 |
| test | Always RAG dense | 14 | 0.500 | 0.963 | 0.622 | 9.244 | 0.804 |
| test | Always RAG rerank | 14 | 0.500 | 0.982 | 0.621 | 10.501 | 0.745 |
| test | Router utility | 14 | 0.464 | 0.971 | 0.619 | 10.275 | 0.750 |

## Route Distribution

- Dev utility router: {'rag_rerank': 23, 'rag_dense': 4}
- Test utility router: {'rag_rerank': 9, 'rag_dense': 5}

## Difference From Previous Router V2

- Previous router v2 was threshold/rule based; utility router uses argmax over route utilities.
- Dev utility correctness 0.444 vs router v2 0.500.
- Dev utility route distribution {'rag_rerank': 23, 'rag_dense': 4}; v2 route distribution {'rag_rerank': 17, 'rag_dense': 10}.

## Dense vs Rerank

- dev: dense correctness 0.463 vs rerank 0.444; dense ctx gold 0.731 vs rerank 0.622.
- test: dense correctness 0.500 vs rerank 0.500; dense ctx gold 0.804 vs rerank 0.745.

## Safe Interpretation

- The utility router is better aligned with the report design because each route is selected by an explicit utility score.
- Coefficients were selected using official dev only; official test was run once after freezing the config.
- Test results should be interpreted as directional because the answer evaluation remains heuristic and the test set is small.
- Router latency is still a reference metric because router runs reused cached baseline generations while computing retrieval/routing overhead.
