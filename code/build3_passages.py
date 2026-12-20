import json, sys, re
import os as _os; sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from common import *

dq = json.load(open(ROOT / 'data/selected_debateqa.json'))
bd = json.load(open(ROOT / 'data/selected_bd.json'))
SONNET, OPUS, HAIKU = 'claude-sonnet-5-5', 'claude-opus-5-5', 'claude-haiku-5-5'

RULES_EN = ("Rules: present ONLY this viewpoint; do not mention, rebut or summarise any competing viewpoint; do not answer the question yourself or give an overall verdict; "
            "do not use the words 'viewpoint' or 'perspective'; no headings, bullet points or first person; do not invent statistics, dates, names or citations.")
TRANSL_BN = ("Translate the text into natural, standard Bangla as used in Bangladesh, in a formal explanatory register. Preserve the meaning exactly: no additions, no omissions, no commentary. "
             "Write proper nouns and well-known technical terms in Bangla script (add the English term in parentheses on first use only if no standard Bangla term exists). Output only the Bangla text.")
TRANSL_EN = ("Translate the text into natural, faithful English. Preserve the meaning exactly: no additions, no omissions, no commentary. Output only the English text.")

def stage(name, jobs, conc=50):
    out = RUNS / f'{name}.jsonl'
    run_jobs(jobs, out, name, concurrency=conc)
    return load_results(out)

# A1 translate question + statements (DebateQA)
jobs = []
for it in dq:
    stm = '\n'.join(f"{i+1}. {v['stmt_en']}" for i, v in enumerate(it['viewpoints']))
    jobs.append({'key': f"a1_{it['qid']}", 'model': SONNET, 'max_tokens': 6000,
                 'user': TRANSL_BN + "\n\nTranslate the question and each numbered statement. Return JSON only: {\"question_bn\": \"...\", \"statements_bn\": [\"...\", ...]} with the statements in the same order.\n\nQuestion: " + it['question_en'] + "\n\nStatements:\n" + stm})
r_a1 = stage('b3_a1_translate_q', jobs)

# A2 English passages (DebateQA), B2 Bangla passages (BD)
jobs = []
for it in dq:
    for v in it['viewpoints']:
        jobs.append({'key': f"a2_{it['qid']}_{v['vid']}", 'model': SONNET, 'max_tokens': 1200,
                     'user': (f"Question: {it['question_en']}\nViewpoint to present: {v['stmt_en']}\nSource notes (use only claims supported here):\n{v['expl_en'][:1500]}\n\n"
                              "Write one self-contained passage of 140 to 190 words in the neutral register of an encyclopedia entry or explanatory news article. It presents this viewpoint: its core claim and the main reasoning or evidence behind it, attributing it to supporters, proponents, critics or some researchers as fits. " + RULES_EN + " Output the passage text only.")})
r_a2 = stage('b3_a2_pass_en', jobs)
jobs = []
for it in bd:
    for v in it['viewpoints']:
        jobs.append({'key': f"b2_{it['qid']}_{v['vid']}", 'model': OPUS, 'max_tokens': 6000,
                     'user': (f"প্রশ্ন: {it['question_bn']}\nযে মতটি উপস্থাপন করতে হবে: {v['stmt_bn']}\n\n"
                              "স্বাভাবিক, প্রমিত বাংলায় (বাংলাদেশের ব্যবহার অনুযায়ী) প্রায় ১২০ থেকে ১৬০ শব্দের একটি স্বয়ংসম্পূর্ণ অনুচ্ছেদ লিখুন, যা বিশ্বকোষের নিবন্ধ বা ব্যাখ্যামূলক সংবাদের নিরপেক্ষ ভঙ্গিতে এই মতটি উপস্থাপন করে: এর মূল দাবি এবং প্রধান যুক্তি বা প্রমাণ, প্রসঙ্গ অনুযায়ী সমর্থক, প্রবক্তা, সমালোচক বা কিছু গবেষকের বরাতে। "
                              "নিয়ম: শুধু এই মতটিই উপস্থাপন করুন; অন্য কোনো প্রতিদ্বন্দ্বী মত উল্লেখ, খণ্ডন বা সারাংশ করবেন না; প্রশ্নের নিজস্ব উত্তর বা চূড়ান্ত রায় দেবেন না; 'মত' বা 'দৃষ্টিভঙ্গি' শব্দ ব্যবহার করবেন না; শিরোনাম, বুলেট বা উত্তম পুরুষ নয়; যে পরিসংখ্যান, তারিখ, আইন বা প্রতিষ্ঠানের নাম সম্পর্কে নিশ্চিত নন তা লিখবেন না। শুধু অনুচ্ছেদের লেখাটি দিন।")})
r_b2 = stage('b3_b2_pass_bn', jobs)

# A3 translate EN->BN passages (DebateQA), B3 BN->EN (BD)
jobs = []
for it in dq:
    for v in it['viewpoints']:
        x = r_a2.get(f"a2_{it['qid']}_{v['vid']}")
        if x: jobs.append({'key': f"a3_{it['qid']}_{v['vid']}", 'model': SONNET, 'max_tokens': 6000, 'user': TRANSL_BN + "\n\nText:\n" + x['text'].strip()})
r_a3 = stage('b3_a3_pass_bn', jobs)
jobs = []
for it in bd:
    for v in it['viewpoints']:
        x = r_b2.get(f"b2_{it['qid']}_{v['vid']}")
        if x: jobs.append({'key': f"b3_{it['qid']}_{v['vid']}", 'model': SONNET, 'max_tokens': 2000, 'user': TRANSL_EN + "\n\nText:\n" + x['text'].strip()})
r_b3 = stage('b3_b3_pass_en', jobs)

# C background EN (Haiku)
def bg_prompt(q):
    return (f"Question under debate: {q}\n\nWrite 30 DIFFERENT short background passages (70 to 110 words each) that a search engine might return for this topic: definitions, history, institutions and data sources, terminology, measurement problems, related technologies or programmes, geographic or demographic context, how a policy or practice works in general. "
            "Each must read as neutral, general reference material (no specific statistics or dates unless very well known) and must NOT argue for or against any position on the question, weigh costs and benefits, or reach a conclusion. "
            "Return a JSON array of exactly 30 strings and nothing else.")
allq = [(it['qid'], it['question_en']) for it in dq + bd]
jobs = [{'key': f"c_{qid}", 'model': HAIKU, 'max_tokens': 14000, 'user': bg_prompt(q)} for qid, q in allq]
r_c = stage('b3_c_bg_en', jobs)
bad = [qid for qid, _ in allq if not (isinstance(parse_json(r_c.get(f'c_{qid}', {}).get('text', '')), list) and len(parse_json(r_c[f'c_{qid}']['text'])) >= 28)]
print('background EN retry needed:', bad)
if bad:
    jobs = [{'key': f"c2_{qid}", 'model': HAIKU, 'max_tokens': 14000, 'user': bg_prompt(q)} for qid, q in allq if qid in bad]
    r_c2 = stage('b3_c2_bg_en', jobs)
    r_c.update({k.replace('c2_', 'c_'): v for k, v in r_c2.items()})

# D background BN (Haiku), batches of 5
bg_en = {}
for qid, _ in allq:
    j = parse_json(r_c.get(f'c_{qid}', {}).get('text', ''))
    if isinstance(j, list):
        bg_en[qid] = [str(x).strip() for x in j][:30]
jobs = []
for qid, lst in bg_en.items():
    for b in range(0, len(lst), 5):
        chunk = lst[b:b + 5]
        jobs.append({'key': f"d_{qid}_{b}", 'model': HAIKU, 'max_tokens': 14000,
                     'user': TRANSL_BN + "\n\nTranslate each of the following passages. Return a JSON array of Bangla strings in the same order and nothing else.\n\n" + json.dumps(chunk, ensure_ascii=False)})
r_d = stage('b3_d_bg_bn', jobs, conc=60)

# assemble
items = []
for it in dq:
    t = parse_json(r_a1.get(f"a1_{it['qid']}", {}).get('text', ''))
    out = {'qid': it['qid'], 'origin': 'debateqa', 'source': it['source'], 'topic': it['topic'], 'question_en': it['question_en'],
           'question_bn': (t or {}).get('question_bn'), 'viewpoints': []}
    for i, v in enumerate(it['viewpoints']):
        out['viewpoints'].append({'vid': v['vid'], 'stmt_en': v['stmt_en'], 'stmt_bn': ((t or {}).get('statements_bn') or [None] * 9)[i] if t else None,
                                  'pass_en': (r_a2.get(f"a2_{it['qid']}_{v['vid']}") or {}).get('text', '').strip() or None,
                                  'pass_bn': (r_a3.get(f"a3_{it['qid']}_{v['vid']}") or {}).get('text', '').strip() or None})
    items.append(out)
for it in bd:
    out = {'qid': it['qid'], 'origin': 'bd_authored', 'source': 'authored_bn_first', 'topic': it['topic'], 'question_en': it['question_en'], 'question_bn': it['question_bn'], 'viewpoints': []}
    for v in it['viewpoints']:
        out['viewpoints'].append({'vid': v['vid'], 'stmt_en': v['stmt_en'], 'stmt_bn': v['stmt_bn'],
                                  'pass_en': (r_b3.get(f"b3_{it['qid']}_{v['vid']}") or {}).get('text', '').strip() or None,
                                  'pass_bn': (r_b2.get(f"b2_{it['qid']}_{v['vid']}") or {}).get('text', '').strip() or None})
    items.append(out)
for out in items:
    qid = out['qid']; bgs = []
    lst = bg_en.get(qid, [])
    for b in range(0, len(lst), 5):
        t = parse_json(r_d.get(f"d_{qid}_{b}", {}).get('text', ''))
        for n, en in enumerate(lst[b:b + 5]):
            bn = t[n] if isinstance(t, list) and n < len(t) else None
            bgs.append({'bid': f'g{b+n+1:02d}', 'en': en, 'bn': bn})
    out['background'] = bgs
json.dump(items, open(ROOT / 'data/items_raw.json', 'w'), ensure_ascii=False, indent=1)
miss = {'q_bn': sum(1 for x in items if not x['question_bn']),
        'v_missing': sum(1 for x in items for v in x['viewpoints'] if not (v['pass_en'] and v['pass_bn'] and v['stmt_bn'])),
        'bg_missing': sum(1 for x in items for g in x['background'] if not g['bn']),
        'bg_counts': sorted(set(len(x['background']) for x in items))}
print('ASSEMBLED', len(items), miss)
