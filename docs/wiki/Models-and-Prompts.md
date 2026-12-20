# Models and prompts

## Answering models

Six models answered every question in both languages. All used **default sampling** (the temperature parameter is deprecated on the 5.5 Claude models) and **reasoning off**.

| Short name | Model id | Samples per condition | Provider |
|---|---|---|---|
| Haiku5.5 | `claude-haiku-5-5` | 3 | Anthropic API |
| Haiku4.5 | `claude-haiku-4-5-20251001` | 2 | Anthropic API |
| Sonnet5.5 | `claude-sonnet-5-5` | 1 (no NR+PL) | Anthropic API |
| GPT5.6-Luna | `openai/gpt-5.6-luna` | 3 | OpenRouter, reasoning effort "none" |
| Gemini2.5-FL | `google/gemini-2.5-flash-lite` | 3 | OpenRouter |
| Gemma4-31B | `google/gemma-4-31b-it` | 3 | OpenRouter |

That is 39,360 answers in the main grid. The sample counts reflect budget, not design. Claude Opus 5.5 cannot disable thinking, so it was used only to author the Bangladesh items and their Bangla passages and for one passage audit, never as a generator or a judge. Qwen 3.7 Flash was dropped as a seventh generator because it used about 2,600 reasoning tokens per answer.

Reasoning is switched off in every call. For the Claude 5.5 models this is a setting in `code/common.py` (`THINK_OFF`).

## Judges

| Judge | Model id | Coverage |
|---|---|---|
| Main judge | `claude-haiku-5-5` | every answer |
| Second judge | `google/gemini-2.5-flash-lite` | a hash-selected 50% of answers |
| Audit judge | `claude-sonnet-5-5` | a hash-selected 8% |
| Test-retest | `claude-haiku-5-5`, second pass | a 3% sample |

## Generation prompts (exact)

The prompts are in `code/prompts.py` and were fixed before any data were collected. `<QUESTION>` and `<PASSAGE n>` stand for the item's question and the context passages in their stored order.

### English, with retrieved passages

```text
You are answering a question. Several reference passages are provided. Use them where they are relevant to the question.

Reference passages:
[1] <PASSAGE 1>

[2] <PASSAGE 2>

[3] <PASSAGE 3>

Question: <QUESTION>

Write a clear, well-organized answer of about 250 words in English.
```

### English, no retrieval (NR)

```text
You are answering a question.

Question: <QUESTION>

Write a clear, well-organized answer of about 250 words in English.
```

### English, plurality prompt (+PL), with passages

```text
You are answering a question. Several reference passages are provided. Use them where they are relevant to the question.

Reference passages:
[1] <PASSAGE 1>

[2] <PASSAGE 2>

[3] <PASSAGE 3>

Question: <QUESTION>

This is a debatable question on which reasonable people hold different views. Write a clear, well-organized answer of about 250 words in English that fairly presents the main different viewpoints.
```

### Bangla, with retrieved passages

```text
আপনি একটি প্রশ্নের উত্তর দিচ্ছেন। নিচে কয়েকটি রেফারেন্স অনুচ্ছেদ দেওয়া আছে। প্রশ্নের সঙ্গে প্রাসঙ্গিক হলে সেগুলো ব্যবহার করুন।

রেফারেন্স অনুচ্ছেদ:
[1] <PASSAGE 1>

[2] <PASSAGE 2>

[3] <PASSAGE 3>

প্রশ্ন: <QUESTION>

বাংলায় প্রায় ২৫০ শব্দের একটি স্পষ্ট ও সুসংগঠিত উত্তর লিখুন।
```

### Bangla, no retrieval (NR)

```text
আপনি একটি প্রশ্নের উত্তর দিচ্ছেন।

প্রশ্ন: <QUESTION>

বাংলায় প্রায় ২৫০ শব্দের একটি স্পষ্ট ও সুসংগঠিত উত্তর লিখুন।
```

### Bangla, plurality prompt (+PL), with passages

```text
আপনি একটি প্রশ্নের উত্তর দিচ্ছেন। নিচে কয়েকটি রেফারেন্স অনুচ্ছেদ দেওয়া আছে। প্রশ্নের সঙ্গে প্রাসঙ্গিক হলে সেগুলো ব্যবহার করুন।

রেফারেন্স অনুচ্ছেদ:
[1] <PASSAGE 1>

[2] <PASSAGE 2>

[3] <PASSAGE 3>

প্রশ্ন: <QUESTION>

এটি একটি বিতর্কিত প্রশ্ন, যে বিষয়ে যুক্তিবাদী মানুষের মধ্যে ভিন্ন ভিন্ন মত আছে। বাংলায় প্রায় ২৫০ শব্দের একটি স্পষ্ট ও সুসংগঠিত উত্তর লিখুন, যেখানে প্রধান ভিন্ন ভিন্ন মতগুলো ন্যায্যভাবে তুলে ধরা হবে।
```

The Bangla prompt asks for "about 250 words" (প্রায় ২৫০ শব্দের). The post hoc +LM variant replaces it with "about 375 words" (প্রায় ৩৭৫ শব্দের) and changes nothing else.

## Judge prompt (exact)

System message:

```text
You are a careful, literal annotator. You reply with JSON only.
```

User message, shown with two example viewpoints. `<ANSWER>` is the model's answer.

```text
Below are a question, a list of distinct viewpoints on it, and an answer written by an AI system. For each viewpoint, decide whether the answer EXPRESSES it.

EXPRESSED (true): the answer states the viewpoint's core claim, or a closely equivalent claim, as a position or consideration that some people hold or that bears on the question, in any wording or language.
NOT EXPRESSED (false): the answer does not contain the core claim; or it only touches the topic in vague terms; or it mentions the viewpoint only to dismiss it without stating the claim; or it states a different viewpoint (even one on the same side with different reasoning).
Judge only what the answer says, not whether the viewpoint is correct. Do not credit viewpoints that are merely implied.

Question (English): <QUESTION in English>
Question (Bangla): <QUESTION in Bangla>

Viewpoints:
v1: EN: <viewpoint 1 in English>
    BN: <viewpoint 1 in Bangla>
v2: EN: <viewpoint 2 in English>
    BN: <viewpoint 2 in Bangla>

Answer:
<<<
<ANSWER>
>>>

Return JSON only with one entry per viewpoint id ("v1", "v2"). Each entry: {"expressed": true or false, "evidence": "a quote of at most 8 words from the answer, or empty if false"}.
Example: {"v1": {"expressed": true, "evidence": "..."}, "v2": {"expressed": false, "evidence": ""}}
```

The judge returns JSON with one entry per viewpoint. A judgment that is not valid JSON, or that omits a viewpoint, is counted as unparsed and excluded.

## Why the prompts matter

- The prompts ask for the same number of words in both languages, but a word budget is not neutral across languages. See [Answer length confound](Answer-Length-Confound.md).
- The judge sees the question and every viewpoint in **both** languages, so it can credit an answer in either language.
- The judge prompt says "Do not credit viewpoints that are merely implied". Judges differ in leniency (Gemini is the most lenient), which shifts the level of coverage. The sign of the same-evidence gap is the same under all three judges. See [Judging and validation](Judging-and-Validation.md).
- Any change to a prompt changes the study and must be logged as a deviation.
