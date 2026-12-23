import os
from pathlib import Path
from .data import Catalogue
from .engine import ReviewEngine
from .provider import configured_provider
from .retrieval import EmbeddingCache
from .store import SessionStore


class Workspace:
    def __init__(self,root=None):
        self.root=Path(root or os.getenv('CLAIMLENS_RUNTIME','runtime'))
        self.catalogue=Catalogue(); self.sessions=SessionStore(self.root/'sessions.sqlite3'); self.cache=EmbeddingCache(self.root/'embeddings.sqlite3')

    def queue(self): return self.catalogue.queue()

    def detail(self,claim):
        c=self.catalogue.claim(claim); p=self.catalogue.policy(claim)
        return {'claim':c,'policy':{'id':p['id'],'name':p['name'],'effective_from':p['effective_from'],'effective_to':p['effective_to']}}

    def start(self,owner,claim):
        self.catalogue.claim(claim); return {'session_id':self.sessions.create(owner,claim)}

    def ask(self,owner,sid,claim,question):
        if not isinstance(question,str) or not 1<=len(question.strip())<=1000: raise ValueError('Question must contain 1–1000 characters')
        history=self.sessions.history(owner,sid,claim)
        provider=configured_provider()
        engine=ReviewEngine(self.catalogue,self.cache,provider)
        result=engine.answer(claim,question,history)
        self.sessions.append(owner,sid,claim,question,result)
        return result

    def close(self,owner,sid): self.sessions.close(owner,sid); return {'closed':True}
