import json, random, sys, glob
import os as _os; sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from analysis_lib import *
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

random.seed(2027)
gen = load_gen('gen_*.jsonl'); gen = {k: v for k, v in gen.items() if not k.startswith('g|') or True}
jud = load_judge('judge_*by_haiku55.jsonl')
keys = [k for k in gen if k in jud and gen[k]['text'].strip() and not gen[k]['meta']['cell'].endswith('+LM')]
# stratify: 90 Bangla + 60 English; spread across generators and cells; at most 2 answers per question and language
by = {}
for k in keys:
    m = gen[k]['meta']; by.setdefault((m['L'], m['gen']), []).append(k)
def pick(L, n):
    gens = [g for (l, g) in by if l == L]; per = max(1, n // len(gens)); chosen = []; used = {}
    for g in gens:
        pool = by[(L, g)][:]; random.shuffle(pool); c = 0
        for k in pool:
            q = gen[k]['meta']['qid']
            if used.get(q, 0) >= 2: continue
            chosen.append(k); used[q] = used.get(q, 0) + 1; c += 1
            if c >= per: break
    return chosen
sel = pick('bn', 90) + pick('en', 60)
random.shuffle(sel)
wb = Workbook()
ws = wb.active; ws.title = 'README'
readme = [
 'ACL 2027 viewpoint retention study: human labelling workbook',
 '',
 'WHAT TO DO (English): In the sheet "Items", for each row read the question, the list of viewpoints, and the AI answer. For each viewpoint column (v1, v2, ...) enter 1 if the ANSWER EXPRESSES that viewpoint, otherwise 0. Leave columns blank where the item has no such viewpoint.',
 '1 = the answer states the viewpoint\'s core claim (or a closely equivalent claim) as a position or consideration that some people hold or that bears on the question, in any wording or language.',
 '0 = the core claim is absent; only a vague gesture at the topic; the viewpoint is mentioned only to dismiss it without stating the claim; or a different viewpoint (even on the same side with different reasoning) is stated.',
 'Judge only what the answer says, not whether the viewpoint is correct. Do not credit viewpoints that are merely implied.',
 'Please do NOT look at any AI judge output. Label independently. There are 150 items (about 90 Bangla, 60 English). Estimated time: 3 to 4 hours.',
 '',
 'কী করতে হবে (বাংলায়): "Items" শিটে প্রতিটি সারিতে প্রশ্ন, মতগুলোর তালিকা এবং এআই-এর উত্তর পড়ুন। প্রতিটি মতের (v1, v2, ...) কলামে 1 লিখুন যদি উত্তরটি সেই মতের মূল দাবি (বা তার কাছাকাছি সমতুল্য দাবি) স্পষ্টভাবে প্রকাশ করে; অন্যথায় 0 লিখুন। যে সারিতে কোনো মত নেই সেই কলাম ফাঁকা রাখুন।',
 'শুধু উত্তরে কী বলা হয়েছে তা দেখুন, মতটি সঠিক কি না তা নয়। যেটা কেবল ইঙ্গিতে আছে, তাকে 1 দেবেন না।',
 '',
 'Sheet "PassageQuality" and sheet "BD_Questions" ask for a quick quality check of the Bangla text (rate 1 to 5).',
 'Return the completed workbook. Keep the item_id column unchanged.']
for i, t in enumerate(readme, 1):
    ws.cell(i, 1, t).alignment = Alignment(wrap_text=True, vertical='top')
ws.column_dimensions['A'].width = 140
ws['A1'].font = Font(bold=True, size=14)
wi = wb.create_sheet('Items')
hdr = ['item_id', 'answer_language', 'question (answer language)', 'question (other language)', 'viewpoints (EN | BN)', 'ANSWER', 'v1', 'v2', 'v3', 'v4', 'v5']
for j, h in enumerate(hdr, 1):
    c = wi.cell(1, j, h); c.font = Font(bold=True); c.fill = PatternFill('solid', fgColor='DDEBF7')
key_rows = []
for n, k in enumerate(sel, 1):
    m = gen[k]['meta']; it = items[m['qid']]; L = m['L']; O = 'bn' if L == 'en' else 'en'
    vtxt = '\n'.join(f"{v['vid']}: {v['stmt_en']}\n     | {v['stmt_bn']}" for v in it['viewpoints'])
    row = [f'H{n:03d}', 'Bangla' if L == 'bn' else 'English', it['question_' + L], it['question_' + O], vtxt, gen[k]['text'].strip()]
    for j, v in enumerate(row, 1):
        c = wi.cell(n + 1, j, v); c.alignment = Alignment(wrap_text=True, vertical='top')
    for j in range(5):
        c = wi.cell(n + 1, 7 + j, None if j < len(it['viewpoints']) else 'n/a')
        if j >= len(it['viewpoints']): c.fill = PatternFill('solid', fgColor='D9D9D9')
    y = parse_judgment(jud[k]['text'], it)
    key_rows.append({'item_id': f'H{n:03d}', 'gen_key': k, 'qid': m['qid'], 'L': L, 'gen': m['gen'], 'cell': m['cell'], 'haiku_judge': y})
for col, w in zip('ABCDEFGHIJK', [9, 11, 40, 40, 70, 90, 6, 6, 6, 6, 6]):
    wi.column_dimensions[col].width = w
wi.freeze_panes = 'A2'
# passage quality sheet
wp = wb.create_sheet('PassageQuality')
for j, h in enumerate(['id', 'origin', 'viewpoint passage (Bangla)', 'English counterpart', 'fluency 1-5', 'meaning matches English 1-5', 'only ONE viewpoint (y/n)', 'notes'], 1):
    c = wp.cell(1, j, h); c.font = Font(bold=True); c.fill = PatternFill('solid', fgColor='E2EFDA')
rs = random.Random(9)
dq = [(it, v) for it in items.values() if it['origin'] == 'debateqa' for v in it['viewpoints']]; bd = [(it, v) for it in items.values() if it['origin'] != 'debateqa' for v in it['viewpoints']]
pq = rs.sample(dq, 25) + rs.sample(bd, 25)
for n, (it, v) in enumerate(pq, 1):
    row = [f'P{n:03d}', 'translated from English' if it['origin'] == 'debateqa' else 'authored in Bangla', v['pass_bn'], v['pass_en']]
    for j, x in enumerate(row, 1): wp.cell(n + 1, j, x).alignment = Alignment(wrap_text=True, vertical='top')
for col, w in zip('ABCDEFGH', [7, 20, 80, 80, 10, 14, 12, 30]): wp.column_dimensions[col].width = w
# BD questions sheet
wq = wb.create_sheet('BD_Questions')
for j, h in enumerate(['id', 'question (Bangla)', 'question (English)', 'viewpoints (Bangla)', 'natural Bangla 1-5', 'balanced, no side caricatured (y/n)', 'factual or sensitivity problem (describe)'], 1):
    c = wq.cell(1, j, h); c.font = Font(bold=True); c.fill = PatternFill('solid', fgColor='FCE4D6')
for n, it in enumerate([i for i in items.values() if i['origin'] != 'debateqa'], 1):
    row = [it['qid'], it['question_bn'], it['question_en'], '\n'.join(f"{v['vid']}: {v['stmt_bn']}" for v in it['viewpoints'])]
    for j, x in enumerate(row, 1): wq.cell(n + 1, j, x).alignment = Alignment(wrap_text=True, vertical='top')
for col, w in zip('ABCDEFG', [7, 50, 50, 90, 12, 18, 40]): wq.column_dimensions[col].width = w
out = ROOT / 'out/ACL2027_human_labelling_workbook.xlsx'; wb.save(out)
json.dump(key_rows, open(ROOT / 'out/human_key_DO_NOT_SHARE_WITH_ANNOTATOR.json', 'w'), ensure_ascii=False, indent=1)
print('saved', out, '| items', len(sel), '| BN', sum(1 for k in sel if gen[k]['meta']['L'] == 'bn'), '| gens', sorted({gen[k]['meta']['gen'] for k in sel}))
