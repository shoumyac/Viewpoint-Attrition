import json, sys, time
import numpy as np
import os as _os; sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from common import ROOT
import torch
torch.set_num_threads(2)
from sentence_transformers import SentenceTransformer

items = json.load(open(ROOT / 'data/items.json'))
docs = []  # (doc_id, text)
for it in items:
    q = it['qid']
    for v in it['viewpoints']:
        docs.append((f"{q}|en|{v['vid']}", v['pass_en'])); docs.append((f"{q}|bn|{v['vid']}", v['pass_bn']))
    for g in it['background']:
        docs.append((f"{q}|en|{g['bid']}", g['en'])); docs.append((f"{q}|bn|{g['bid']}", g['bn']))
queries = []
for it in items:
    queries.append((f"{it['qid']}|en|Q", it['question_en'])); queries.append((f"{it['qid']}|bn|Q", it['question_bn']))
print('docs', len(docs), 'queries', len(queries), flush=True)
m = SentenceTransformer('BAAI/bge-m3', device='cpu')
m.max_seq_length = 512
# sort by length for efficient batching
order = sorted(range(len(docs)), key=lambda i: len(docs[i][1]))
emb = np.zeros((len(docs), 1024), dtype=np.float32)
t0 = time.time(); B = 16
for s in range(0, len(order), B):
    idx = order[s:s + B]
    e = m.encode([docs[i][1] for i in idx], batch_size=B, normalize_embeddings=True, show_progress_bar=False)
    emb[idx] = e
    if (s // B) % 25 == 0:
        print(f'{s}/{len(order)} {time.time()-t0:.0f}s', flush=True)
qe = m.encode([t for _, t in queries], batch_size=16, normalize_embeddings=True, show_progress_bar=False)
np.save(ROOT / 'data/doc_emb.npy', emb); np.save(ROOT / 'data/q_emb.npy', qe)
json.dump({'docs': [d for d, _ in docs], 'queries': [q for q, _ in queries]}, open(ROOT / 'data/emb_index.json', 'w'))
print('EMBED DONE', time.time() - t0, flush=True)
