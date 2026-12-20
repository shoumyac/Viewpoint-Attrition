import json, sys, time, asyncio
import numpy as np, httpx
import os as _os; sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from common import ROOT, read_key
KEYO = read_key('OPENROUTER_API_KEY', 'openrouter_key')
assert KEYO, 'set OPENROUTER_API_KEY or put the key in ~/.secrets/openrouter_key'
items = json.load(open(ROOT / 'data/items.json'))
docs = []
for it in items:
    q = it['qid']
    for v in it['viewpoints']:
        docs.append((f"{q}|en|{v['vid']}", v['pass_en'])); docs.append((f"{q}|bn|{v['vid']}", v['pass_bn']))
    for g in it['background']:
        docs.append((f"{q}|en|{g['bid']}", g['en'])); docs.append((f"{q}|bn|{g['bid']}", g['bn']))
queries = []
for it in items:
    queries.append((f"{it['qid']}|en|Q", it['question_en'])); queries.append((f"{it['qid']}|bn|Q", it['question_bn']))
allx = docs + queries
print('texts', len(allx), flush=True)
B = 32
async def main():
    sem = asyncio.Semaphore(6); out = {}; cost = [0.0]
    async with httpx.AsyncClient() as c:
        async def one(s):
            chunk = allx[s:s + B]
            async with sem:
                for att in range(8):
                    try:
                        r = await c.post('https://openrouter.ai/api/v1/embeddings', json={'model': 'baai/bge-m3', 'input': [t for _, t in chunk]},
                                         headers={'Authorization': 'Bearer ' + KEYO}, timeout=120)
                    except Exception:
                        await asyncio.sleep(2 ** att); continue
                    if r.status_code == 200:
                        d = r.json(); cost[0] += d.get('usage', {}).get('cost', 0) or 0
                        for j, e in enumerate(sorted(d['data'], key=lambda x: x['index'])): out[s + j] = e['embedding']
                        return
                    await asyncio.sleep(min(30, 2 ** att))
                print('FAILED chunk', s, r.status_code, r.text[:200], flush=True)
        await asyncio.gather(*[one(s) for s in range(0, len(allx), B)])
    return out, cost[0]
t0 = time.time(); out, cost = asyncio.run(main())
assert len(out) == len(allx), (len(out), len(allx))
E = np.array([out[i] for i in range(len(allx))], dtype=np.float32); E /= np.linalg.norm(E, axis=1, keepdims=True)
np.save(ROOT / 'data/doc_emb.npy', E[:len(docs)]); np.save(ROOT / 'data/q_emb.npy', E[len(docs):])
json.dump({'docs': [d for d, _ in docs], 'queries': [q for q, _ in queries]}, open(ROOT / 'data/emb_index.json', 'w'))
print('EMBED DONE', f'{time.time()-t0:.0f}s', 'OpenRouter cost $%.4f' % cost, E.shape)
