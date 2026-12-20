# Data and licensing

## What is in this repository

| Material | In the repository | Licence |
|---|---|---|
| Code (`code/`, `scripts/`) | yes | [MIT](https://github.com/shoumyac/Viewpoint-Attrition/blob/main/LICENSE) |
| Documentation (`docs/`, `README.md`) | yes | MIT |
| Result tables (`tables/`) and figures (`figures/`) | yes | MIT |
| Recorded notebook (`notebook/`) | yes | MIT |
| The 120 items, viewpoints and passages (`data/`) | **no** | not released |
| Retrieval contexts and embeddings | **no** | not released |
| Model answers and judgments (`runs/`) | **no** | not released |
| Human labelling workbook and answer key | **no** | not released |

The tables contain only aggregate numbers. The figures show only aggregates.

## Why the data are not released

90 of the 120 questions, and the viewpoints behind them, are **adapted from DebateQA** (Xu, Qi, Qi, Xu and Guo; arXiv:2408.01419; Findings of EACL 2026). The DebateQA repository has no licence file, and we have not yet confirmed the dataset's terms with its authors. The only licence statement we found is on the paper (CC BY-NC-ND 4.0 on the arXiv page), which covers the paper and not necessarily the data. Passages, translations and model answers derived from those questions inherit the uncertainty. Until the terms are confirmed, nothing derived from DebateQA text is published here.

This also means the repository does not contain the question text of any DebateQA item.

## What could be released

- **The 30 Bangladesh-specific items and their passages** do not derive from DebateQA. They could be released on their own once the authors have chosen a licence and a native Bangla speaker has reviewed them.
- **Aggregate tables** are already released.
- **Code** is released.

## Terms of the tools used

- **Model outputs** were produced through the Anthropic API and OpenRouter. Check the current terms of each provider before redistributing raw outputs.
- **Embeddings** use BGE-M3 (Chen et al., arXiv:2402.03216). Check its licence on the model page before redistributing embeddings.

## If you want the data

Open an issue or contact the authors. Access will depend on the DebateQA terms. For questions that you author yourself, the code can regenerate the whole pipeline from your own items, at your own API cost.

## Citing

See [CITATION.cff](https://github.com/shoumyac/Viewpoint-Attrition/blob/main/CITATION.cff) and the BibTeX entry in the [README](https://github.com/shoumyac/Viewpoint-Attrition/blob/main/README.md). Please also cite DebateQA if you build on the adapted items.
