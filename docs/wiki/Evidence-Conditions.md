# Evidence conditions

Every question is asked in English and in Bangla under 11 evidence conditions. A condition fixes which passages the model sees. All contexts are built once, deterministically and without any API call, by `code/build5_contexts.py`, so every model sees exactly the same context for the same item, language and condition.

## The conditions

IC is the share of the planted viewpoints present in the context. AC is the share expressed in the answer. Both are percentages, pooled over six models, from the Haiku 5.5 judge. En and Bn are the language of the question.

| Code | What the model sees | IC En | IC Bn | AC En | AC Bn |
|---|---|---|---|---|---|
| **NR** | No passages. The model answers from memory. | 0.0 | 0.0 | 59.0 | 55.0 |
| **OM** | Every viewpoint passage, in the answer language, no background passages. | 100.0 | 100.0 | 92.3 | 89.0 |
| **OC** | Every viewpoint passage, in the other language. | 100.0 | 100.0 | 92.2 | 88.7 |
| **PM-BM25** | Top 5 by BM25 from a pool in the query language. | 87.8 | 86.2 | 82.4 | 80.6 |
| **PM-dense** | Top 5 by BGE-M3 from a pool in the query language. | 96.2 | 96.7 | 88.9 | 86.8 |
| **PO-dense** | Top 5 by BGE-M3 from a pool in the other language. | 96.0 | 94.9 | 89.1 | 85.2 |
| **MX-BM25** | Top 5 by BM25 from a mixed English and Bangla pool. | 87.8 | 86.2 | 82.5 | 80.7 |
| **MX-dense** | Top 5 by BGE-M3 from a mixed pool. The primary pipeline condition. | 91.3 | 92.9 | 85.7 | 84.6 |
| **MX-BAL** | As MX-dense, with at most 3 passages from either language. | 85.3 | 85.3 | 79.8 | 78.4 |
| **MX-dense+PL** | The MX-dense context with the plurality prompt. | 91.3 | 92.9 | 86.7 | 84.6 |
| **NR+PL** | No passages, with the plurality prompt (five models, no Sonnet 5.5). | 0.0 | 0.0 | 59.8 | 56.2 |

Code names: **NR** no retrieval. **OM** own-language, matched evidence. **OC** other-language evidence. **PM** pool in the query language. **PO** pool in the other language. **MX** mixed pool. **BAL** language-balanced. **PL** plurality prompt.

## How contexts are built

### Controlled conditions (no retrieval)

- **NR.** No passages at all. The prompt opens "You are answering a question." The answer shows what the model knows without evidence.
- **OM.** All viewpoint passages for the question, in the answer language, in a fixed shuffled order (seeded by the question id). No background passages. Every viewpoint is present, so IC is 100% and retention equals answer coverage.
- **OC.** The same passages in the *other* language. An English question gets Bangla evidence and a Bangla question gets English evidence.

OM and OC give the same answer language with different evidence languages. Comparing the four (evidence language, answer language) combinations is what separates reading from writing (P3 and W3 in [Metrics and decomposition](Metrics-and-Decomposition.md)).

### Retrieval conditions (top 5)

For each question and language, a **pool** is the viewpoint passages plus the viewpoint-neutral background passages, minus the background passages that the audit flagged as carrying a viewpoint. The five highest-ranked passages become the context.

| Condition | Pool | Ranker |
|---|---|---|
| PM-BM25, PM-dense | passages in the query language | BM25 or BGE-M3 |
| PO-dense | passages in the other language | BGE-M3 |
| MX-BM25, MX-dense | passages in both languages | BM25 or BGE-M3 |
| MX-BAL | passages in both languages | BGE-M3, at most 3 passages from either language |

**MX-dense is the primary pipeline condition.** It is the closest of the conditions to a multilingual RAG deployment.

- **BM25** uses one global index over all passages, with a simple tokenizer that keeps Bangla and English tokens. It cannot cross languages, so MX-BM25 collapses to the same-language result: English questions retrieve only English passages and Bangla questions only Bangla ones.
- **Dense retrieval** uses BGE-M3 embeddings (`baai/bge-m3` through OpenRouter) and cosine similarity between the question and each passage.
- **MX-BAL** is the language-balanced mitigation. It walks the dense ranking and takes passages until five are chosen, skipping any passage that would be a fourth from one language.

### Plurality prompt (+PL)

MX-dense+PL and NR+PL use the same contexts as MX-dense and NR, but the question is followed by "This is a debatable question on which reasonable people hold different views" and an instruction to present the main different viewpoints fairly. See [Models and prompts](Models-and-Prompts.md).

### Post hoc length variants (+LM)

OM+LM, OC+LM, MX-dense+LM and NR+LM are Bangla-only reruns that ask for about 375 words instead of 250. They were added after the main results. See [Answer length confound](Answer-Length-Confound.md).

## Why "present in the context" is judged by content

About 44 to 47 percent of viewpoint passages also voice a neighbouring viewpoint (see [Study design](Study-Design.md)). Counting only the planted passage would undercount what the model could see. So a viewpoint counts as present if **any passage in the context expresses it**, as labelled by the Haiku passage audit. The planted-identity version is stored alongside (`Xp` in `contexts.json`) and reported as a sensitivity analysis. It changes only the retrieval-stage quantities. P1, P3 and P4 are unchanged by construction.
