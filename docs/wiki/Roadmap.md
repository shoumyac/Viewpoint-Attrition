# Roadmap

What would make the study stronger, in rough order of value for effort. None of this is done yet. Dates are not promises.

## 1. Validate the judge with humans

- Label the 150-item workbook. See [Human labelling protocol](Human-Labelling-Protocol.md).
- Report Cohen's kappa against the Haiku judge (gate 0.70), the judge's sensitivity and specificity per language, and the Rogan-Gladen corrected gaps.
- If the gate fails, report that first and revise the judge prompt before anything else.

## 2. Check the Bangla text

- A native Bangla speaker reads the 50-passage quality sheet and the 30 Bangladesh-specific questions.
- Replace or repair passages that read as translated or that carry a second viewpoint.

## 3. Make the length-matched prompt the primary design

- Re-run all six models on all conditions with a Bangla word budget that matches English length, or with a matched token budget.
- Treat the current 250-word design as the replication of a fixed word budget, and report both.

## 4. Add a naturalistic retrieval arm

- Real passages in both languages (news or encyclopedia text) instead of generated ones, to test whether the near-ceiling retrieval result survives noise and uneven coverage.
- The first attempt, from Wikipedia, was refused by the API (HTTP 429). Another source or a downloaded dump would work.

## 5. Resolve the data licence

- Confirm the DebateQA terms with its authors, or replace the 90 adapted items with questions authored for this study.
- Once cleared, release the items, passages and contexts, so the analysis can be reproduced end to end.
- Release the 30 Bangladesh-specific items on their own after a native-speaker review.

## 6. Broaden

- A second language pair, to see whether the length effect and the model-family dependence are specific to Bangla.
- More models, including open-weight models run locally.
- Per-question random-effects models alongside the bootstrap over questions.

## 7. Documentation

- Publish the wiki when the repository is public. See [docs/README.md](https://github.com/shoumyac/Viewpoint-Attrition/blob/main/docs/README.md).
- Done: v0.1.0 is archived on Zenodo (DOI for all versions 10.5281/zenodo.25443154). Publish v0.2.0 once the human labels are in.

Suggestions are welcome. See [CONTRIBUTING.md](https://github.com/shoumyac/Viewpoint-Attrition/blob/main/CONTRIBUTING.md).
