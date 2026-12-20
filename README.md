<div align="center">

# Where Do Viewpoints Die?

**Perspective attrition from evidence to answer in Bangla and English retrieval-augmented generation**

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25443154.svg)](https://doi.org/10.5281/zenodo.25443154)
![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)
![Status: draft analysis](https://img.shields.io/badge/status-draft%20analysis-orange.svg)
![Peer review: not yet](https://img.shields.io/badge/peer%20review-not%20yet-lightgrey.svg)
![Human validation: pending](https://img.shields.io/badge/human%20validation-pending-yellow.svg)
![Data: not released](https://img.shields.io/badge/data-not%20released-lightgrey.svg)

Shoumya Chowdhury and Anmita Das

[Report](docs/REPORT.md) · [Analysis plan and deviations](docs/ANALYSIS_PLAN_AND_DEVIATIONS.md) · [Documentation index](docs/README.md) · [Wiki pages](docs/wiki/Home.md)

</div>

---

When a retrieval-augmented system answers a contested question, which viewpoints make it from the evidence into the answer, and does that depend on the language of the question? This repository holds a controlled study of that question for English and Bangla: **120 contested questions, 450 planted viewpoints, six answering models, 11 evidence conditions and 39,360 answers**, each labelled by a model judge.

Instead of scoring only the final answer, the study follows every viewpoint through the pipeline.

```mermaid
flowchart LR
    A["Planted viewpoints<br/>3 to 5 per question"] --> B["Evidence pool<br/>English and Bangla passages"]
    B -->|"retrieval, top 5"| C["Retrieved context<br/>IC = share present"]
    C -->|"model writes the answer"| D["Answer in English or Bangla<br/>AC = share expressed"]
    D -->|"judge labels each viewpoint"| E["Viewpoint kept or lost"]
```

Answer coverage splits exactly into what reaches the context (IC), what the model keeps when the viewpoint is present (R) and what it voices when the viewpoint is absent (L): `AC = L + IC (R - L)`. This lets the English minus Bangla gap be attributed to a stage. See [Metrics and decomposition](docs/wiki/Metrics-and-Decomposition.md).

## Headline results

Gaps are English minus Bangla, in percentage points of viewpoint coverage, with 95% cluster-bootstrap intervals over the 120 questions. Positive means English answers keep more viewpoints. Judge: Claude Haiku 5.5. Pooled over six models with equal weight.

| Question | Result |
|---|---|
| Same evidence in both languages: do English answers keep more viewpoints? (P1) | **+3.3 [+2.2, +4.4]** (Holm p <0.001) |
| Does the language of the evidence matter? (reading effect, P3) | +0.2 [-0.4, +0.8] |
| Does the language of the answer matter? (writing effect, W3, post hoc) | **+3.4 [+2.7, +4.3]** |
| Does retrieval cover Bangla viewpoints worse? (P2) | -1.6 [-4.5, +1.3] |
| Gap in the full retrieval pipeline (P4) | +1.2 [-1.4, +3.8] |
| Same writing gap when the Bangla prompt asks for 375 words instead of 250 (post hoc) | -0.1 [-0.7, +0.6] |

1. With identical evidence, English answers keep more viewpoints than Bangla answers. The effect sits mostly in the Claude models (+5.6 [+4.2, +7.0]) and is small for GPT, Gemini and Gemma (+1.1 [-0.2, +2.4]).
2. The gap is made when the answer is written, not when evidence is retrieved or read.
3. Most of the writing gap is answer length. Under the same "about 250 words" instruction several models write shorter Bangla answers, and a longer Bangla word budget removes the pooled gap. This check was run after seeing the main results.
4. A language-balanced pool and a plurality prompt do not narrow the gap.
5. The judge has not yet been checked against human labels, so every number here is conditional on the model judge.

<div align="center">

![English minus Bangla viewpoint coverage per model](figures/fig1_language_gap_forest.png)

*English minus Bangla viewpoint coverage per model and pooled. Panel a: same evidence in both languages. Panel b: full retrieval pipeline.*

</div>

## Repository layout

```text
Viewpoint-Attrition/
├── README.md                 this file
├── LICENSE                   MIT
├── CITATION.cff              citation metadata
├── CHANGELOG.md
├── CONTRIBUTING.md
├── requirements.txt
├── code/                     dataset construction, generation, judging, analysis (see code/README.md)
├── docs/
│   ├── README.md             documentation index
│   ├── REPORT.md             full results
│   ├── ANALYSIS_PLAN_AND_DEVIATIONS.md
│   └── wiki/                 wiki page sources (design, metrics, prompts, results, limits)
├── figures/                  the three report figures
├── notebook/                 recorded analysis notebook
├── scripts/publish_wiki.ps1  copies docs/wiki into the GitHub wiki
└── tables/                   every number in the report, as CSV
```

## Quick start

Reading needs nothing: open [docs/REPORT.md](docs/REPORT.md) and browse [tables/](tables/).

Re-running the analysis needs the study data (the 120 items, all passages, retrieval contexts and every model answer and judgment). Those files are **not in this repository** because the questions are adapted from DebateQA, whose licence is unconfirmed. See [Data and licensing](docs/wiki/Data-and-Licensing.md) and [Reproducing the analysis](docs/wiki/Reproducing-the-Analysis.md).

```bash
pip install -r requirements.txt
export VA_ROOT=/path/to/folder/with/data-and-runs     # optional, defaults to this repository
export ANTHROPIC_API_KEY=...                          # only to regenerate or re-judge answers
export OPENROUTER_API_KEY=...                         # only for the cross-family models and embeddings
```

Re-running generation or judging spends money. Every runner keeps a spend ledger and stops at a hard cap.

## Study at a glance

| | |
|---|---|
| Questions | 120 (90 adapted from DebateQA, 30 Bangladesh-specific, written Bangla-first) |
| Planted viewpoints | 450 (3, 4 or 5 per question) |
| Evidence | one English and one Bangla passage per viewpoint, plus 26 to 30 viewpoint-neutral background passages per question and language |
| Answering models | Claude Haiku 5.5, Claude Haiku 4.5, Claude Sonnet 5.5, GPT 5.6 Luna, Gemini 2.5 Flash Lite, Gemma 4 31B |
| Evidence conditions | 11 (no retrieval, full evidence in either language, BM25 and dense retrieval from same-language, other-language and mixed pools, a balanced pool, a plurality prompt) |
| Answers | 39,360 in the main grid, 7,200 more in the post hoc length check |
| Judges | Claude Haiku 5.5 on every answer, Gemini 2.5 Flash Lite on 50%, Claude Sonnet 5.5 on 8%, Haiku test-retest on 3% |
| Inference | cluster bootstrap over questions (10,000 resamples), Holm correction over four primary contrasts |

## Status and limits

This is a draft analysis, not a peer-reviewed paper. Read these before citing any number.

- **No human labels yet.** The judge is validated only against other model judges (Haiku against Sonnet kappa 0.746). The human gate of kappa 0.70 is still to be measured. See [Judging and validation](docs/wiki/Judging-and-Validation.md).
- **Passages are LLM-generated**, mostly by Claude, and no native Bangla speaker has read them. Claude models may answer Claude-written passages more fluently, and Haiku judges Haiku answers.
- **The length confound is large**, and the length experiment is post hoc. See [Answer length confound](docs/wiki/Answer-Length-Confound.md).
- **Retrieval is near ceiling** in this controlled arm. A naturalistic arm built from real passages could not be run.
- **120 questions.** Differences smaller than about 3 points cannot be resolved for a single model.
- **The study was not publicly registered.** It followed an internal analysis plan that was lost and reconstructed. We describe it as pre-specified in an internal analysis plan, reconstructed here. See [Limitations and deviations](docs/wiki/Limitations-and-Deviations.md).

## Documentation

| Start here | |
|---|---|
| [docs/REPORT.md](docs/REPORT.md) | Full results, tables and figures |
| [docs/ANALYSIS_PLAN_AND_DEVIATIONS.md](docs/ANALYSIS_PLAN_AND_DEVIATIONS.md) | What was specified, what changed, what is post hoc |
| [docs/wiki/Home.md](docs/wiki/Home.md) | Wiki home: design, metrics, prompts, conditions, results, limits, related work, glossary, FAQ |
| [code/README.md](code/README.md) | Script order and environment variables |

## Citation

If you use this work, please cite it as below. A machine-readable version is in [CITATION.cff](CITATION.cff). Release v0.1.0 is archived on Zenodo. The DOI [10.5281/zenodo.25443154](https://doi.org/10.5281/zenodo.25443154) covers all versions and always resolves to the latest one. The DOI of v0.1.0 itself is [10.5281/zenodo.25443155](https://doi.org/10.5281/zenodo.25443155).

```bibtex
@misc{chowdhury2026viewpoint,
  title        = {Where Do Viewpoints Die? Perspective Attrition from Evidence to Answer in Bangla and English RAG},
  author       = {Chowdhury, Shoumya and Das, Anmita},
  year         = {2026},
  howpublished = {Software, archived on Zenodo},
  doi          = {10.5281/zenodo.25443154},
  url          = {https://github.com/shoumyac/Viewpoint-Attrition},
  note         = {Draft analysis, not peer reviewed}
}
```

## Authors

- **Shoumya Chowdhury**, Ministry of Public Administration, Dhaka, Bangladesh. [ORCID 0009-0005-5552-1094](https://orcid.org/0009-0005-5552-1094)
- **Anmita Das**, Lecturer (ICT), Directorate of Secondary and Higher Education (DSHE), Bangladesh

## Licence

Code, documentation, tables and figures in this repository are released under the [MIT licence](LICENSE). The study data are not part of this repository and are not covered by it.

## Acknowledgements

- Questions adapted from **DebateQA**: Xu, Qi, Qi, Xu and Guo, *DebateQA: Evaluating Question Answering on Debatable Knowledge*, arXiv:2408.01419, Findings of EACL 2026. Repository: github.com/pillowsofwind/DebateQA.
- Dense retrieval uses **BGE-M3**: Chen, Xiao, Zhang, Luo, Lian and Liu, *M3-Embedding: Multi-Linguality, Multi-Functionality, Multi-Granularity Text Embeddings Through Self-Knowledge Distillation*, arXiv:2402.03216.
- Models were called through the Anthropic API and OpenRouter.
- The pipeline code, the analysis and first drafts of the documentation were produced with Claude (Anthropic) under the authors' direction. The authors are responsible for the study design and for every claim.
