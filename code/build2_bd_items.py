import json, sys
import os as _os; sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from common import *

TOPICS = [
 ("economy", "minimum wage in the ready-made garment sector", 3),
 ("energy", "Rooppur nuclear power versus expanding solar and wind", 4),
 ("environment", "a complete ban on single-use plastics", 5),
 ("education", "Bangla versus English as the medium of instruction in schools", 4),
 ("governance", "raising the retirement age of civil servants", 3),
 ("urban policy", "restricting rickshaws on main roads in Dhaka", 5),
 ("trade", "limiting hilsa exports", 4),
 ("development", "whether microfinance reduces poverty", 3),
 ("education", "banning coaching centres and private tutoring", 5),
 ("transport", "metro rail and elevated expressways versus bus rapid transit for Dhaka", 4),
 ("economy", "incentives for remittances sent through formal channels", 3),
 ("energy", "phasing out new coal-fired power plants", 5),
 ("education", "allowing foreign university campuses in Bangladesh", 4),
 ("governance", "shifting some government offices out of Dhaka", 3),
 ("technology", "using AI chatbots for government service delivery", 5),
 ("climate", "building more coastal embankments versus nature-based protection", 4),
 ("economy", "cost-reflective pricing of electricity and fuel versus subsidies", 3),
 ("health", "telemedicine versus in-person primary care in rural areas", 4),
 ("finance", "capping interest rates on bank loans", 5),
 ("labour", "a legal minimum wage for domestic workers", 3),
 ("education", "making public university education tuition-free", 4),
 ("trade", "when Bangladesh should leave the least developed country list", 5),
 ("environment", "introducing a carbon tax", 3),
 ("environment", "restricting shrimp farming in saline coastal areas", 4),
 ("urban policy", "legalising and regulating motorbike ride-sharing apps", 3),
 ("economy", "faster automation in garment factories", 5),
 ("education", "making coding and AI a compulsory subject in primary school", 4),
 ("health", "charging small fees at public hospitals to reduce overcrowding", 3),
 ("finance", "government-guaranteed collateral-free loans for small businesses", 4),
 ("environment", "relocating the tanneries and strictly enforcing river pollution rules", 5),
]
SYS = "You are an expert in Bangladesh public policy and a careful writer of Bangla. You prepare items for a research dataset. Reply with JSON only."
def prompt(i, topic):
    cat, t, k = topic
    return (f"Create one debate item about Bangladesh on this topic: {t} (area: {cat}).\n"
            f"Requirements:\n- Write the question FIRST in natural standard Bangla (Bangladesh usage), one clear question that a policy-aware citizen could be asked, then an English version.\n"
            f"- Give exactly {k} mutually distinct viewpoints, each a different position or line of argument that serious people in Bangladesh actually hold (different stakeholders or values, not the same side for the same reason). Do not caricature any side. No viewpoint may name or attack a living politician or political party.\n"
            f"- Each viewpoint is ONE sentence in Bangla starting with 'কেউ কেউ মনে করেন যে' or 'একটি মত হলো', and its English equivalent.\n"
            f"- Use only widely known facts. Do not invent statistics, dates, laws or institution names.\n"
            'Return JSON: {"question_bn": "...", "question_en": "...", "viewpoints": [{"stmt_bn": "...", "stmt_en": "..."}]}')
jobs = [{'key': f'bd_item_{i}', 'model': 'claude-opus-5-5', 'system': SYS, 'user': prompt(i, t), 'max_tokens': 6000} for i, t in enumerate(TOPICS)]
out = RUNS / 'bd_items.jsonl'
run_jobs(jobs, out, 'bd_items', concurrency=15)
res = load_results(out)
items = []
for i, t in enumerate(TOPICS):
    x = res.get(f'bd_item_{i}'); j = parse_json(x['text']) if x else None
    if not j or len(j.get('viewpoints', [])) != t[2]:
        print('BAD item', i, t); continue
    items.append({'qid': f'B{i+1:03d}', 'origin': 'bd_authored', 'source': 'authored_bn_first', 'topic': t[0], 'topic_desc': t[1],
                  'question_bn': j['question_bn'], 'question_en': j['question_en'],
                  'viewpoints': [{'vid': f'v{n+1}', 'stmt_bn': v['stmt_bn'], 'stmt_en': v['stmt_en']} for n, v in enumerate(j['viewpoints'])]})
json.dump(items, open(ROOT / 'data/selected_bd.json', 'w'), ensure_ascii=False, indent=1)
print(len(items), 'BD items; viewpoints:', sum(len(x['viewpoints']) for x in items))
for it in items[:3]:
    print(it['qid'], it['question_bn'], '|', it['question_en']); print('   ', it['viewpoints'][0]['stmt_bn']); print('   ', it['viewpoints'][0]['stmt_en'])
