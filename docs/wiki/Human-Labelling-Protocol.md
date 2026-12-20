# Human labelling protocol

The study needs human labels to validate the model judge. This page describes the labelling workbook and how to fill it in. The workbook itself is **not in this repository**, because it contains text adapted from DebateQA and model answers.

## Who should label

- A **native or fluent Bangla reader** for the Bangla items, since half of the answers are in Bangla and the judge's possible weakness in Bangla is exactly what is being tested.
- Someone who has **not seen the AI judge's output**. Do not open any judge file, and do not discuss the items with anyone who has.
- A second annotator on a subset is welcome, to measure human-human agreement.

Expect about 3 to 4 hours.

## The workbook

An Excel file with four sheets.

| Sheet | Rows | What to fill in |
|---|---|---|
| README | 1 | Instructions (this page, in short) |
| Items | 150 | Which viewpoints each answer expresses |
| PassageQuality | 50 | Fluency, meaning and neutrality of a Bangla passage |
| BD_Questions | 30 | Whether each Bangladesh-specific question is natural and balanced |

The 150 items are 90 Bangla answers and 60 English answers, stratified across the six models and the evidence conditions, with at most two answers per question and language. The workbook builder is `code/build_human_sheet.py`.

### Items sheet

Columns: `item_id`, `answer_language`, `question (answer language)`, `question (other language)`, `viewpoints (EN | BN)`, `ANSWER`, `v1` to `v5`.

For each viewpoint column, enter:

- **1** if the ANSWER **expresses** that viewpoint
- **0** if it does not
- leave the cell **blank** if the question has no such viewpoint (for example `v5` on a question with four viewpoints)

Use the same definitions as the judge, so the labels are comparable:

- **Expressed (1).** The answer states the viewpoint's core claim, or a closely equivalent claim, as a position or consideration that some people hold or that bears on the question, in any wording.
- **Not expressed (0).** The core claim is absent, the topic is touched only vaguely, the viewpoint is mentioned only to dismiss it without stating the claim, or a different viewpoint is stated, even one on the same side with different reasoning.
- Judge only what the answer says, not whether the viewpoint is correct. Do not credit a viewpoint that is merely implied.

### PassageQuality sheet

For each of 50 passages: **fluency** from 1 to 5, **meaning matches English** from 1 to 5, **only ONE viewpoint** (y or n), and notes. This is the native-speaker check that the study lacks.

### BD_Questions sheet

For each of the 30 Bangladesh-specific questions: **natural Bangla** from 1 to 5, **balanced** (y or n: does the question favour one side?), and any **factual or sensitivity problem**.

## Returning the workbook

Return the workbook with every `item_id` unchanged. Do not sort or delete rows.

## What happens to the labels

1. Cohen's kappa between the human labels and the Haiku judge, overall and by answer language. Gate: 0.70.
2. Sensitivity and specificity of the judge, per language.
3. Rogan-Gladen correction of the headline gaps. See [Judging and validation](Judging-and-Validation.md).
4. If a second annotator is available, human-human kappa on the shared items.

## The answer key

A separate file holds the model judge's labels for the 150 items, for scoring. **It must never be given to an annotator.** It is not in this repository.
