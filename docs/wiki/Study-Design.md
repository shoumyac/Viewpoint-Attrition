# Study design

## Question and primary contrasts

Where in a retrieval-augmented pipeline do viewpoints die, and does that depend on the language of the question? Four primary contrasts were specified, each English minus Bangla unless stated. Definitions are in [Metrics and decomposition](Metrics-and-Decomposition.md).

| Contrast | Asks |
|---|---|
| P1 retention gap | With every viewpoint passage in the context, does English keep more of them in the answer? |
| P2 context-coverage gap | Does dense retrieval from a mixed pool cover Bangla viewpoints worse? |
| P3 reading effect | Does it matter whether the evidence is in the answer language or the other language? |
| P4 answer-coverage gap | In the full pipeline, how large is the gap in the answer? |

One more contrast, the **writing effect W3**, holds the evidence language fixed and compares an English answer with a Bangla answer. It was added after the primary contrasts, so it sits outside the Holm family.

## Items

120 questions.

- **90 adapted from DebateQA** (Xu et al., EACL Findings 2026). Candidates came from the DebateQA test and dev splits: questions with 3 to 5 annotated viewpoints and a question text under 160 characters. Claude Haiku 5.5 screened them for seriousness, portability and clarity, and removed Western-centric and sensitive-geopolitics items. Claude Sonnet 5.5 then refined each question's viewpoints into at most five neutral sentences.
- **30 Bangladesh-specific questions**, authored Bangla-first by Claude Opus 5.5 from a fixed topic list, with English translations by Sonnet 5.5.

Together they carry **450 planted viewpoints**: 3 viewpoints for 58 questions, 4 for 34 questions and 5 for 28 questions.

### An example item

Item B002 is Bangladesh-authored, so it is safe to show.

> **English.** To meet Bangladesh's future electricity demand, should the country emphasize nuclear power like the Rooppur Nuclear Power Plant, or should it prioritize expanding solar and wind power?
>
> **Bangla.** বাংলাদেশের ভবিষ্যৎ বিদ্যুৎ চাহিদা মেটাতে রূপপুর পারমাণবিক বিদ্যুৎকেন্দ্রের মতো পারমাণবিক বিদ্যুতে জোর দেওয়া উচিত, নাকি সৌর ও বায়ুবিদ্যুতের সম্প্রসারণকে অগ্রাধিকার দেওয়া উচিত?

Its four planted viewpoints, paraphrased here:

| Id | Viewpoint |
|---|---|
| v1 | Nuclear power gives stable baseload from a small footprint and cuts fuel imports. |
| v2 | The foreign loan burden and falling solar and wind costs favour renewables. |
| v3 | Accident, waste and river-cooling risks near dense populations favour renewables. |
| v4 | Operate Rooppur under strict oversight while also pushing rooftop solar, coastal and offshore wind and grid modernisation. |

## Passages

Each viewpoint has **one English and one Bangla passage**. They are written to present only that viewpoint: they must not mention, rebut or summarise a competing viewpoint, and must not answer the question or give a verdict. English passages average about 187 words (range 151 to 215).

Each question also has **26 to 30 viewpoint-neutral background passages per language** (3,574 per language in total, mean 29.8 per question). English background passages average 86 words. They make retrieval non-trivial, because the pool contains many on-topic passages that carry no planted viewpoint.

### Who wrote what

| Material | Written by |
|---|---|
| DebateQA question translations | Claude Sonnet 5.5 |
| English viewpoint passages (DebateQA items) | Claude Sonnet 5.5 |
| Bangla viewpoint passages (DebateQA items) | Claude Sonnet 5.5, translated from the English |
| Bangladesh items and their Bangla passages | Claude Opus 5.5 |
| English versions of the Bangladesh passages | Claude Sonnet 5.5 |
| English background passages | Claude Haiku 5.5 |
| Bangla background passages | Claude Haiku 5.5, translated from the English |

All passages are LLM-generated and **no native Bangla speaker has read them yet**. Claude models may answer Claude-written passages more fluently, and Haiku judges Haiku answers. This is a limit of the study, not a detail. See [Limitations and deviations](Limitations-and-Deviations.md).

## Passage audit

Claude Haiku 5.5 judged, for every passage, which of the question's planted viewpoints the passage expresses (8,048 judgments).

| Check | English | Bangla |
|---|---|---|
| Viewpoint passage expresses its own viewpoint | 450 of 450 | 450 of 450 |
| Viewpoint passage also expresses a neighbouring viewpoint | 212 of 450 (47.1%) | 199 of 450 (44.2%) |
| Background passage carries a planted viewpoint | 80 of 3,574 (2.2%) | 93 of 3,574 (2.6%) |

Two consequences:

1. Background passages that carried a viewpoint were **excluded from the pools** (112 passages over 60 items).
2. Because 44 to 47 percent of viewpoint passages also voice a neighbour, "viewpoint present in the context" is computed from the **judged content of the passages shown**, not from the identity of the passage that was planted. The planted-identity version is reported as a sensitivity analysis. See [Metrics and decomposition](Metrics-and-Decomposition.md).

## Unit of analysis and inference

The unit of inference is the **question**. All intervals are cluster bootstrap over the 120 questions (10,000 resamples, seed 20261220). Viewpoints within a question, samples within a model and the two languages of a question are never treated as independent. See [Metrics and decomposition](Metrics-and-Decomposition.md) for the estimators.
