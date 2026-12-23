"""Persistent, owner-scoped conversation history; SQLite for the local demo."""
import sqlite3
from pathlib import Path
from datetime import datetime, timezone, timedelta
import json
import uuid


class SessionStore:
    def __init__(self,path,ttl_hours=24):
        self.path=str(path); self.ttl_hours=ttl_hours; Path(path).parent.mkdir(parents=True,exist_ok=True)
        with sqlite3.connect(self.path) as db:
            db.execute('CREATE TABLE IF NOT EXISTS sessions (id TEXT PRIMARY KEY, owner TEXT NOT NULL, claim TEXT NOT NULL, updated TEXT NOT NULL, turns TEXT NOT NULL)')

    def now(self): return datetime.now(timezone.utc).isoformat()

    def _read(self,db,owner,sid,claim=None):
        row=db.execute('SELECT claim,turns,updated FROM sessions WHERE id=? AND owner=?',(sid,owner)).fetchone()
        if not row or row[2] < (datetime.now(timezone.utc)-timedelta(hours=self.ttl_hours)).isoformat(): raise ValueError('Session not found or expired')
        if claim is not None and row[0]!=claim: raise ValueError('Session belongs to a different claim')
        return row[0],json.loads(row[1])

    def create(self,owner,claim):
        sid=str(uuid.uuid4())
        with sqlite3.connect(self.path) as db:
            db.execute('DELETE FROM sessions WHERE updated < ?',((datetime.now(timezone.utc)-timedelta(hours=self.ttl_hours)).isoformat(),))
            db.execute('INSERT INTO sessions VALUES (?,?,?,?,?)',(sid,owner,claim,self.now(),'[]'))
        return sid

    def history(self,owner,sid,claim):
        with sqlite3.connect(self.path) as db: return self._read(db,owner,sid,claim)[1]

    def append(self,owner,sid,claim,question,result):
        with sqlite3.connect(self.path) as db:
            db.execute('BEGIN IMMEDIATE'); _,turns=self._read(db,owner,sid,claim)
            turns.append({'question':question,'result':result,'at':self.now()})
            db.execute('UPDATE sessions SET turns=?,updated=? WHERE id=? AND owner=?',(json.dumps(turns[-8:],ensure_ascii=False),self.now(),sid,owner))

    def close(self,owner,sid):
        with sqlite3.connect(self.path) as db:
            self._read(db,owner,sid)
            db.execute('DELETE FROM sessions WHERE id=? AND owner=?',(sid,owner))
