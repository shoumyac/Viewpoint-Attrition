# Where Do Viewpoints Die?

**Perspective attrition from evidence to answer in Bangla and English retrieval-augmented generation.**

A controlled study by Shoumya Chowdhury and Anmita Das. Run on 20 December 2026. **Draft analysis, not peer reviewed, not yet validated against human labels.**

## The question

A retrieval-augmented system answers a contested question. Some viewpoints are in the evidence it retrieves, and only some of those appear in the answer. Do the viewpoints that survive depend on the language of the question? And at which stage are viewpoints lost: when evidence is retrieved, when it is read, or when the answer is written?

## The design in one paragraph

120 contested questions with 450 planted viewpoints (3 to 5 per question). Each viewpoint is written as an English and a Bangla passage. Six models answered every question in both languages under 11 evidence conditions, 39,360 answers in all. A model judge labelled which viewpoints each answer expresses. Because every viewpoint is planted, the study can say exactly which ones were in the context and which ones reached the answer. See [Study design](Study-Design.md).

## What was found

Gaps are English minus Bangla in percentage points of viewpoint coverage, pooled over six models, with 95% bootstrap intervals over questions.

| | |
|---|---|
| Same evidence in both languages (P1) | +3.3 [+2.2, +4.4] |
| Reading effect, the language of the evidence (P3) | +0.2 [-0.4, +0.8] |
| Writing effect, the language of the answer (W3, post hoc) | +3.4 [+2.7, +4.3] |
| Retrieval coverage gap (P2) | -1.6 [-4.5, +1.3] |
| Full pipeline gap (P4) | +1.2 [-1.4, +3.8] |
| Writing effect with a 375-word Bangla prompt (post hoc) | -0.1 [-0.7, +0.6] |

The gap is made when the answer is written, it is concentrated in the Claude models, and most of it is explained by answer length. Details and caveats: [Results](Results.md) and [Answer length confound](Answer-Length-Confound.md).

## Where to go next

| I want to | Page |
|---|---|
| Understand how the data were built | [Study design](Study-Design.md) |
| See exactly what the model was given | [Evidence conditions](Evidence-Conditions.md), [Models and prompts](Models-and-Prompts.md) |
| Understand IC, AC, R, L and the decomposition | [Metrics and decomposition](Metrics-and-Decomposition.md) |
| Read the numbers | [Results](Results.md) |
| Judge how far to trust them | [Judging and validation](Judging-and-Validation.md), [Limitations and deviations](Limitations-and-Deviations.md) |
| Label answers by hand | [Human labelling protocol](Human-Labelling-Protocol.md) |
| Re-run the analysis | [Reproducing the analysis](Reproducing-the-Analysis.md) |
| Know what is released | [Data and licensing](Data-and-Licensing.md) |
| Look up a term | [Glossary](Glossary.md), [FAQ](FAQ.md) |

Repository: [github.com/shoumyac/Viewpoint-Attrition](https://github.com/shoumyac/Viewpoint-Attrition)
