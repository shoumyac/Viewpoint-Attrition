# Contributing

Thank you for looking at this study. It is a draft analysis, and careful criticism is the most useful contribution.

## Most useful help

- **Native Bangla readers.** The Bangla passages and the 30 Bangladesh-specific questions were written or translated by language models and have not been read by a native speaker. Corrections to fluency, meaning or neutrality are welcome. Please give the item id (for example B002) and the viewpoint id.
- **Judge checks.** Independent labels for the 150-item workbook (see [Human labelling protocol](docs/wiki/Human-Labelling-Protocol.md)) would let us measure judge-human agreement.
- **Errors in the analysis.** If a table, figure or sentence does not match the code, open an issue with the file and line.
- **Related work we missed.** Please link the paper.

## Ground rules

- Open an issue before a large change.
- Do not commit `data/`, `runs/`, API keys, or any text taken from DebateQA. `.gitignore` already excludes `data/`, `runs/`, `out/`, `.secrets/` and `*.key`.
- Keep prompts in `code/prompts.py` unchanged unless you are deliberately making a new variant. A changed prompt changes the study and must be logged as a deviation in [docs/ANALYSIS_PLAN_AND_DEVIATIONS.md](docs/ANALYSIS_PLAN_AND_DEVIATIONS.md).
- Tables in `tables/` and figures in `figures/` are produced by the notebook. Edit the notebook or the code, not the output files.
- Describe the study as pre-specified in an internal analysis plan, reconstructed here. It was not publicly registered.
