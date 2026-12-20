# Glossary

| Term | Meaning |
|---|---|
| **Planted viewpoint** | One of the 3 to 5 distinct positions written for a question. Each has an English and a Bangla passage. |
| **Background passage** | A viewpoint-neutral on-topic passage that fills the retrieval pool. |
| **Pool** | The set of passages a retriever ranks. |
| **Context** | The five passages (or all viewpoint passages in OM and OC) the model sees. |
| **Condition (cell)** | A rule for building the context, such as NR, OM, OC or MX-dense. See [Evidence conditions](Evidence-Conditions.md). |
| **NR** | No retrieval. The model answers from memory. |
| **OM** | Own-language matched evidence: every viewpoint passage, in the answer language. |
| **OC** | Other-language evidence: every viewpoint passage, in the other language. |
| **PM, PO, MX** | Pool in the query language, pool in the other language, mixed pool of both languages. |
| **BM25** | A lexical ranking function. It cannot match across languages. |
| **BGE-M3** | A multilingual embedding model used for dense retrieval. |
| **MX-dense** | Dense retrieval from the mixed pool. The primary pipeline condition. |
| **MX-BAL** | The mixed pool with at most three passages from either language. |
| **PL** | Plurality prompt: tells the model the question is debatable and asks for the main different viewpoints. |
| **LM** | Length-matched variant: the Bangla prompt asks for about 375 words instead of 250. Post hoc. |
| **X(v)** | 1 if viewpoint v is present in the context, judged from the content of the passages shown. |
| **Y(v)** | 1 if the answer expresses viewpoint v, as labelled by the judge. |
| **IC** | Context coverage: share of viewpoints present in the context. |
| **AC** | Answer coverage: share of viewpoints expressed in the answer. |
| **R** | Retention: share expressed given present. |
| **L** | Leak: share expressed given absent. |
| **D** | Discrimination: R minus L. |
| **P1 to P4** | The four primary contrasts. See [Metrics and decomposition](Metrics-and-Decomposition.md). |
| **W3** | Writing effect: English answer minus Bangla answer with the evidence language held fixed. Post hoc. |
| **Gap** | English minus Bangla, in percentage points. Positive means English keeps more viewpoints. |
| **Point** | A percentage point of viewpoint coverage. |
| **Cluster bootstrap** | Resampling whole questions with replacement to get intervals that respect the dependence within a question. |
| **Holm correction** | A step-down correction for several tests, used over P1 to P4. |
| **Cohen's kappa** | Agreement between two labellers, corrected for chance. |
| **Rogan-Gladen correction** | A correction of an observed share for a classifier's sensitivity and specificity. |
| **Judge** | A language model that reads an answer and labels which viewpoints it expresses. |
| **Self-preference** | A model favouring text written by itself or by a related model. |
| **Pre-specified** | Fixed in an internal analysis plan before data collection. Not the same as publicly pre-registered. |
