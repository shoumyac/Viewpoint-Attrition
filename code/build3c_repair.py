import json, sys
import os as _os; sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from common import *
exec(open(ROOT / 'code/build3_passages.py').read().split("# A1 translate")[0].split("dq = json.load")[0])  # imports only
SONNET, OPUS, HAIKU = 'claude-sonnet-5-5', 'claude-opus-5-5', 'claude-haiku-5-5'
RULES_EN = ("Rules: present ONLY this viewpoint; do not mention, rebut or summarise any competing viewpoint; do not answer the question yourself or give an overall verdict; "
            "do not use the words 'viewpoint' or 'perspective'; no headings, bullet points or first person; do not invent statistics, dates, names or citations.")
TRANSL_BN = ("Translate the text into natural, standard Bangla as used in Bangladesh, in a formal explanatory register. Preserve the meaning exactly: no additions, no omissions, no commentary. "
             "Write proper nouns and well-known technical terms in Bangla script (add the English term in parentheses on first use only if no standard Bangla term exists). Output only the Bangla text.")
items = json.load(open(ROOT / 'data/items_raw.json'))
dq = {x['qid']: x for x in json.load(open(ROOT / 'data/selected_debateqa.json'))}
# 1. D008 passages that are missing
jobs = []
for it in items:
    for v in it['viewpoints']:
        if it['origin'] == 'debateqa' and not (v['pass_en'] and len(v['pass_en'].split()) >= 80):
            src = [x for x in dq[it['qid']]['viewpoints'] if x['vid'] == v['vid']][0]
            jobs.append({'key': f"rep_a2_{it['qid']}_{v['vid']}", 'model': SONNET, 'max_tokens': 3000,
                         'user': (f"Question: {it['question_en']}\nViewpoint to present: {v['stmt_en']}\nSource notes (use only claims supported here):\n{src['expl_en'][:1500]}\n\n"
                                  "Write one self-contained passage of 140 to 190 words in the neutral register of an encyclopedia entry or explanatory news article. It presents this viewpoint: its core claim and the main reasoning or evidence behind it, attributing it to supporters, proponents, critics or some researchers as fits. " + RULES_EN + " Output the passage text only.")})
r = load_results(RUNS / 'repair_a2.jsonl'); run_jobs(jobs, RUNS / 'repair_a2.jsonl', 'repair_a2', 10); r = load_results(RUNS / 'repair_a2.jsonl')
jobs = []
for it in items:
    for v in it['viewpoints']:
        k = f"rep_a2_{it['qid']}_{v['vid']}"
        if k in r:
            v['pass_en'] = r[k]['text'].strip()
            jobs.append({'key': f"rep_a3_{it['qid']}_{v['vid']}", 'model': SONNET, 'max_tokens': 6000, 'user': TRANSL_BN + "\n\nText:\n" + v['pass_en']})
run_jobs(jobs, RUNS / 'repair_a3.jsonl', 'repair_a3', 10); r3 = load_results(RUNS / 'repair_a3.jsonl')
for it in items:
    for v in it['viewpoints']:
        k = f"rep_a3_{it['qid']}_{v['vid']}"
        if k in r3: v['pass_bn'] = r3[k]['text'].strip()
# 2. background for items with none
need = [it for it in items if len(it['background']) == 0]
print('need background:', [it['qid'] for it in need])
def bg_prompt(q, n, part):
    return (f"Question under debate: {q}\n\nWrite {n} DIFFERENT short background passages (70 to 110 words each) that a search engine might return for this topic (set {part}): definitions, history, institutions and data sources, terminology, measurement problems, related technologies or programmes, geographic or demographic context, how a policy or practice works in general. "
            "Each must read as neutral, general reference material (no specific statistics or dates unless very well known) and must NOT argue for or against any position on the question, weigh costs and benefits, or reach a conclusion. "
            f"Return a JSON array of exactly {n} strings and nothing else. Do not include any text outside the JSON array.")
jobs = [{'key': f"rep_c_{it['qid']}_{p}", 'model': HAIKU, 'max_tokens': 12000, 'user': bg_prompt(it['question_en'], 15, p)} for it in need for p in (1, 2)]
run_jobs(jobs, RUNS / 'repair_c.jsonl', 'repair_c', 12); rc = load_results(RUNS / 'repair_c.jsonl')
bad = []
for it in need:
    lst = []
    for p in (1, 2):
        j = parse_json(rc.get(f"rep_c_{it['qid']}_{p}", {}).get('text', ''))
        if isinstance(j, list): lst += [str(x).strip() for x in j]
    if len(lst) < 26: bad.append((it['qid'], len(lst)))
    it['_bg_en'] = lst[:30]
print('background shortfalls:', bad)
jobs = []
for it in need:
    lst = it['_bg_en']
    for b in range(0, len(lst), 5):
        jobs.append({'key': f"rep_d_{it['qid']}_{b}", 'model': HAIKU, 'max_tokens': 14000,
                     'user': TRANSL_BN + "\n\nTranslate each of the following passages. Return a JSON array of Bangla strings in the same order and nothing else.\n\n" + json.dumps(lst[b:b + 5], ensure_ascii=False)})
run_jobs(jobs, RUNS / 'repair_d.jsonl', 'repair_d', 20); rd = load_results(RUNS / 'repair_d.jsonl')
for it in need:
    lst = it.pop('_bg_en'); bgs = []
    for b in range(0, len(lst), 5):
        t = parse_json(rd.get(f"rep_d_{it['qid']}_{b}", {}).get('text', ''))
        for n, en in enumerate(lst[b:b + 5]):
            bgs.append({'bid': f'g{b+n+1:02d}', 'en': en, 'bn': t[n] if isinstance(t, list) and n < len(t) else None})
    it['background'] = bgs
json.dump(items, open(ROOT / 'data/items_raw.json', 'w'), ensure_ascii=False, indent=1)
