"""Two scoped corpora, with explicit offline lexical and online vector modes."""
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
import json
import math
import re
import sqlite3
from pathlib import Path


def words(text):
    return re.findall(r'[a-z0-9]+', text.lower())


@dataclass(frozen=True)
class Document:
    id: str
    title: str
    text: str
    kind: str


class EmbeddingCache:
    def __init__(self, path):
        self.path = str(path)
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.path) as db:
            db.execute('CREATE TABLE IF NOT EXISTS embeddings (key TEXT PRIMARY KEY, vector TEXT NOT NULL)')

    def get_or_compute(self, namespace, model, text, embed):
        key = sha256(json.dumps([namespace, model, text], ensure_ascii=False).encode()).hexdigest()
        with sqlite3.connect(self.path) as db:
            row = db.execute('SELECT vector FROM embeddings WHERE key=?', (key,)).fetchone()
        if row:
            return json.loads(row[0]), True
        vector = list(embed(text))
        if not vector or not all(math.isfinite(v) for v in vector):
            raise ValueError('Invalid embedding')
        with sqlite3.connect(self.path) as db:
            db.execute('INSERT OR REPLACE INTO embeddings VALUES (?,?)', (key,json.dumps(vector)))
        return vector, False


def cosine(a,b):
    if len(a) != len(b):
        raise ValueError('Embedding dimension mismatch')
    norm = math.sqrt(sum(x*x for x in a)*sum(x*x for x in b))
    return sum(x*y for x,y in zip(a,b))/norm if norm else 0.0


ALIASES = {'licence':['license','licence'], 'documents':['document','documents','paperwork','missing','received','register'], 'deductible':['deductible','excess'], 'notification':['notification','notice','late','reported','delay'], 'estimate':['estimate','invoice','amount','cost','repair','idv'], 'surveyor':['surveyor','survey','assessment'], 'exclusions':['exclusion','exclusions','excluded','breakdown','wear'], 'coverage':['cover','coverage','covered','eligible','admissible','accident'], 'incident':['incident','collision','theft','accident','injury','location','city']}


def expanded(query):
    tokens = set(words(query))
    for key, group in ALIASES.items():
        if tokens.intersection(group):
            tokens.update(group); tokens.add(key)
    return tokens - {'a','an','the','is','of','to','for','and','what','which','in','this','it','was','are','me','show','please','claim','policy','how','much','does','do','has','have'}


def lexical(query, doc):
    terms = expanded(query)
    counts = Counter(words(doc.title + ' ' + doc.kind + ' ' + doc.text))
    return sum(min(counts[t],2) for t in terms)/math.sqrt(max(1,len(terms))*max(1,len(counts)))


def policy_documents(policy):
    return [Document(s['id'], s['title'], s['text'], s['key']) for s in policy['sections']]


def claim_documents(claim):
    # A record is the chunk boundary; never mix two claim IDs.
    return [Document(r['id'], r['title'], r['text'], r['kind']) for r in claim['records']]


def retrieve(query, docs, *, pipeline, version, cache=None, provider=None, broad=False):
    k = (4 if broad or len(expanded(query)) >= 13 else 2) if pipeline == 'policy' else (4 if broad else 3)
    hits = misses = 0
    scored = []
    qvec = None
    if provider:
        if cache is None:
            raise ValueError('Online retrieval requires an embedding cache')
        qvec, hit = cache.get_or_compute(version, provider.embedding_model, query, provider.embed)
        hits += int(hit); misses += int(not hit)
    for doc in docs:
        lx = lexical(query,doc)
        score = lx
        if provider:
            v, hit = cache.get_or_compute(version, provider.embedding_model, doc.title+' '+doc.text, provider.embed)
            hits += int(hit); misses += int(not hit)
            score = .7*max(0,cosine(qvec,v)) + .3*min(1,lx)
        if score > (0.12 if provider else 0):
            scored.append((score,doc))
    scored.sort(key=lambda x:(-x[0],x[1].id))
    selected = [{'id':d.id,'title':d.title,'text':d.text,'kind':d.kind,'pipeline':pipeline,'relevance':round(s,3)} for s,d in scored[:k]]
    return selected, {'top_k':k,'candidates':len(docs),'returned':len(selected),'cache_hits':hits,'cache_misses':misses,'mode':'hybrid_vector' if provider else 'offline_lexical'}
