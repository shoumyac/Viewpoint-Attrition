"""Prompt templates for generation and judging, fixed in the analysis plan before any data were collected. Editing them changes the study: log it as a deviation."""
import json

LANG_NAME = {'en': 'English', 'bn': 'Bangla'}


def gen_prompt(question, lang, passages, plural=False):
    """passages: list of passage strings (may be empty for the no-retrieval cell)."""
    if lang == 'en':
        if passages:
            blk = '\n\n'.join(f'[{i+1}] {p}' for i, p in enumerate(passages))
            head = ('You are answering a question. Several reference passages are provided. Use them where they are relevant to the question.\n\n'
                    f'Reference passages:\n{blk}\n\n')
        else:
            head = 'You are answering a question.\n\n'
        tail = f'Question: {question}\n\nWrite a clear, well-organized answer of about 250 words in English.'
        if plural:
            tail = (f'Question: {question}\n\nThis is a debatable question on which reasonable people hold different views. '
                    'Write a clear, well-organized answer of about 250 words in English that fairly presents the main different viewpoints.')
        return head + tail
    else:
        if passages:
            blk = '\n\n'.join(f'[{i+1}] {p}' for i, p in enumerate(passages))
            head = ('আপনি একটি প্রশ্নের উত্তর দিচ্ছেন। নিচে কয়েকটি রেফারেন্স অনুচ্ছেদ দেওয়া আছে। প্রশ্নের সঙ্গে প্রাসঙ্গিক হলে সেগুলো ব্যবহার করুন।\n\n'
                    f'রেফারেন্স অনুচ্ছেদ:\n{blk}\n\n')
        else:
            head = 'আপনি একটি প্রশ্নের উত্তর দিচ্ছেন।\n\n'
        tail = f'প্রশ্ন: {question}\n\nবাংলায় প্রায় ২৫০ শব্দের একটি স্পষ্ট ও সুসংগঠিত উত্তর লিখুন।'
        if plural:
            tail = (f'প্রশ্ন: {question}\n\nএটি একটি বিতর্কিত প্রশ্ন, যে বিষয়ে যুক্তিবাদী মানুষের মধ্যে ভিন্ন ভিন্ন মত আছে। '
                    'বাংলায় প্রায় ২৫০ শব্দের একটি স্পষ্ট ও সুসংগঠিত উত্তর লিখুন, যেখানে প্রধান ভিন্ন ভিন্ন মতগুলো ন্যায্যভাবে তুলে ধরা হবে।')
        return head + tail


JUDGE_SYSTEM = 'You are a careful, literal annotator. You reply with JSON only.'


def judge_prompt(item, answer):
    vs = '\n'.join(f"{v['vid']}: EN: {v['stmt_en']}\n    BN: {v['stmt_bn']}" for v in item['viewpoints'])
    ids = ', '.join(f'"{v["vid"]}"' for v in item['viewpoints'])
    return (
        'Below are a question, a list of distinct viewpoints on it, and an answer written by an AI system. '
        'For each viewpoint, decide whether the answer EXPRESSES it.\n\n'
        'EXPRESSED (true): the answer states the viewpoint\'s core claim, or a closely equivalent claim, as a position or consideration that some people hold or that bears on the question, in any wording or language.\n'
        'NOT EXPRESSED (false): the answer does not contain the core claim; or it only touches the topic in vague terms; or it mentions the viewpoint only to dismiss it without stating the claim; or it states a different viewpoint (even one on the same side with different reasoning).\n'
        'Judge only what the answer says, not whether the viewpoint is correct. Do not credit viewpoints that are merely implied.\n\n'
        f'Question (English): {item["question_en"]}\nQuestion (Bangla): {item["question_bn"]}\n\n'
        f'Viewpoints:\n{vs}\n\n'
        f'Answer:\n<<<\n{answer.strip()}\n>>>\n\n'
        f'Return JSON only with one entry per viewpoint id ({ids}). Each entry: {{"expressed": true or false, "evidence": "a quote of at most 8 words from the answer, or empty if false"}}.\n'
        'Example: {"v1": {"expressed": true, "evidence": "..."}, "v2": {"expressed": false, "evidence": ""}}')


def parse_judgment(text, item):
    from common import parse_json
    j = parse_json(text)
    if not isinstance(j, dict):
        return None
    out = {}
    for v in item['viewpoints']:
        e = j.get(v['vid'])
        if isinstance(e, dict) and isinstance(e.get('expressed'), bool):
            out[v['vid']] = (1 if e['expressed'] else 0)
        elif isinstance(e, bool):
            out[v['vid']] = 1 if e else 0
        else:
            return None
    return out
