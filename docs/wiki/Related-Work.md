# Related work

A short map of neighbouring work. Last checked on 20 December 2026. This is not a literature review, and newer work may exist. Please open an issue if we missed something.

## Data and tools this study uses

| Work | Role here |
|---|---|
| Rongwu Xu, Xuan Qi, Zehan Qi, Wei Xu and Zhijiang Guo. *DebateQA: Evaluating Question Answering on Debatable Knowledge.* arXiv:2408.01419, 2024. Findings of EACL 2026, pages 854 to 885 (ACL Anthology 2026.findings-eacl.44). Repository: github.com/pillowsofwind/DebateQA | Source of 90 of the 120 questions. It contains 2,941 debatable questions with annotated partial answers. |
| Jianlv Chen, Shitao Xiao, Peitian Zhang, Kun Luo, Defu Lian and Zheng Liu. *M3-Embedding: Multi-Linguality, Multi-Functionality, Multi-Granularity Text Embeddings Through Self-Knowledge Distillation.* arXiv:2402.03216, 2024 | The dense retriever (BGE-M3, `baai/bge-m3`) |

## Perspective diversity and language

| Work | What it does | How this study differs |
|---|---|---|
| Wiem Ben Rim, Yao Lu, Pontus Stenetorp and Emine Yilmaz (UCL). *A Russian, a Brazilian, and a German Walk into a Bar, Ask the Same Question, And Get Three Different Answers: Profiling LLM Perspective Diversity on Contested Topics.* arXiv:2610.34278, October 2026 | Introduces PerspectivesQA (1,280 arguments, 20 topics, 18 languages) and the ROOTS framework. Parametric answers only | No retrieval, and Bangla is not among its languages. This study follows viewpoints through a retrieval pipeline. |
| Avijit Roy (John Jay College, CUNY). *Beyond Omission: Measuring Critical-Information Fulfillment of Large Language Models in Bengali and English.* arXiv:2611.29299, November 2026 | 157 matched Bengali and English tasks, three models, no retrieval. Omission is null overall, but Bengali fulfilment deficits appear for the two open-weight models | No retrieval, and it measures information fulfilment, not viewpoint coverage |
| Jebish Purbey, Sanjeeb Prasad Panday, Barnnita Shrestha, Bikash Balami, Aakash Pandey and Bibek Khanal. *Near-Miss Context Contamination and Language-Asymmetric Evidence Arbitration in LLMs.* arXiv:2612.19806, December 2026 | Factual QA (Mintaka, PopQA) in English, Hindi, Arabic, German and Nepali, with templated evidence | Factual questions, no Bangla, no retriever. This study uses contested questions and a retriever. |
| Md Arid Hasan, Ruwad Naswan, Farhan Samir, Sharifa Sultana and Syed Ishtiaque Ahmed (Toronto). *When English Rewrites Local Knowledge: Global Narrative Dominance in Large Language Models.* arXiv:2605.30481, May 2026 | CulturalNB: 717 Bengali cultural items, parallel Bangla and English, question-only and evidence-injected prompting, nine LLMs, an epistemic perspective coverage metric. Reports that English questions reduce local perspective coverage and that local evidence helps but does not remove the shift | The closest neighbour. It injects gold evidence and does not assess retrieval or RAG systems (RAG is listed as future work). This study retrieves from a mixed pool and attributes the gap to a pipeline stage. |

## Statistical methods

- Sture Holm. A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics* 6(2):65 to 70, 1979. Used for the Holm correction over P1 to P4.
- Walter J. Rogan and Beth Gladen. Estimating prevalence from the results of a screening test. *American Journal of Epidemiology* 107(1):71 to 76, 1978. Planned for correcting coverage for judge error once human labels exist.
- Jacob Cohen. A coefficient of agreement for nominal scales. *Educational and Psychological Measurement* 20(1):37 to 46, 1960. Judge agreement.

## What we could not find

In the searches we ran up to 20 December 2026 (arXiv and the web), we found no study that follows planted viewpoints through retrieval, reading and writing for Bangla and English together, with the retrieval stage controlled. That is a statement about our search, not a claim that none exists.
