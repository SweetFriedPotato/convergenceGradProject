# Utility Router Dev-Only Calibration

This calibration used official dev only. Test generation/evaluation files were not read or used.

## Final Utility Formula

- `U_dense = alpha*T + beta*R + eta*Gap + delta*E - gamma*C`
- `U_rerank = alpha*T + beta*(1-Gap) + mu*M - gamma*C`
- `U_llm = lambda_llm*L - alpha*T - 0.05*E`
- Route = argmax over `llm_only`, `rag_dense`, `rag_rerank`.

## Feature Definitions

- `T`: question-type RAG need score from type_scores
- `R`: top1 dense similarity clamped to [0,1]
- `Gap`: top1-top2 dense similarity gap normalized by gap_scale and clamped to [0,1]
- `E`: 1 when the question directly contains a corpus title, else 0
- `C`: retrieved context length divided by context_budget_tokens and clamped to [0,1]
- `M`: rerank_need_score computed from question type prior, low-gap signal, and broad/list-query lexical signal
- `L`: question-type LLM-only allowance score from llm_scores

## Selected Coefficients

- `alpha`: 0.4
- `beta`: 0.2
- `eta`: 0.1
- `delta`: 0.1
- `mu`: 0.2
- `gamma`: 0.0
- `lambda_llm`: 0.5

## Dev Objective Result

- `avg_objective`: 1.063426
- `avg_correctness`: 0.444444
- `avg_faithfulness`: 0.942534
- `avg_relevancy`: 0.590859
- `avg_latency_sec`: 6.563186
- route distribution: `{'rag_rerank': 23, 'rag_dense': 4}`

## Difference From Router V2

Router v2 used explicit threshold/rule branches by question type and retrieval signals. The utility router computes comparable route utilities for `llm_only`, `rag_dense`, and `rag_rerank`, then selects the route with the maximum utility. Coefficients were selected by dev-only objective search.

## Test Isolation

No test result, test answer evaluation, or test question performance information was used in this calibration.
