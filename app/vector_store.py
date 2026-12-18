"""Persistent SQLite vector store with character n-gram TF-IDF embeddings."""
import hashlib
import json
import math
import re
import sqlite3
from collections import Counter
from pathlib import Path
from .config import ROOT, RUNTIME

def tokens(text):
    # Chinese segmentation is approximated with overlapping character n-grams.
    clean = re.sub(r"[^\w\u3400-\u9fff]+", "", text.lower())
    return [clean[i:i+n] for n in (1,2,3) for i in range(len(clean)-n+1)]

def embed(text, idf):
    counts = Counter(tokens(text))
    raw = {t: (1 + math.log(c))*idf[t] for t,c in counts.items() if t in idf}
    norm = math.sqrt(sum(x*x for x in raw.values()))
    return {t:v/norm for t,v in raw.items()} if norm else {}

class VectorStore:
    def __init__(self, db_path=None):
        self.path = Path(db_path or RUNTIME / "vectors.db")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.build()

    def build(self):
        source = (ROOT / "knowledge/rubric.json").read_bytes()
        version = hashlib.sha256(source+b"tfidf-char-1-2-3-v1").hexdigest()
        docs = json.loads(source)
        with sqlite3.connect(self.path, timeout=15) as db:
            db.execute("CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT)")
            db.execute("CREATE TABLE IF NOT EXISTS vectors (id TEXT PRIMARY KEY,title TEXT,content TEXT,source TEXT,embedding TEXT)")
            row = db.execute("SELECT value FROM meta WHERE key='version'").fetchone()
            if row and row[0] == version:
                return
            texts = [d["id"]+" "+ d["title"]+" "+d["text"] for d in docs]
            freq = Counter(t for text in texts for t in set(tokens(text)))
            idf = {t:math.log((len(docs)+1)/(n+1))+1 for t,n in freq.items()}
            db.execute("DELETE FROM vectors")
            for doc, text in zip(docs,texts):
                db.execute("INSERT INTO vectors VALUES (?,?,?,?,?)", (doc["id"],doc["title"],doc["text"],doc["source"],json.dumps(embed(text,idf),ensure_ascii=False)))
            db.execute("INSERT OR REPLACE INTO meta VALUES ('idf',?)",(json.dumps(idf,ensure_ascii=False),))
            db.execute("INSERT OR REPLACE INTO meta VALUES ('version',?)",(version,))

    def search(self, query, version="improved", k=3):
        if version not in {"baseline","improved"}:
            raise ValueError("unknown version")
        if version == "improved":
            aliases=json.loads((ROOT/"skills/research/aliases.json").read_text(encoding="utf-8"))
            query += " "+" ".join(v for a,v in aliases.items() if a in query)
        with sqlite3.connect(self.path, timeout=15) as db:
            idf=json.loads(db.execute("SELECT value FROM meta WHERE key='idf'").fetchone()[0])
            q=embed(query,idf)
            rows=db.execute("SELECT id,title,content,source,embedding FROM vectors").fetchall()
        ranked=[]
        for doc_id,title,content,source,embedding in rows:
            vec=json.loads(embedding)
            score=sum(value*vec.get(token,0) for token,value in q.items())
            ranked.append(dict(id=doc_id,title=title,text=content,source=source,score=round(score,5)))
        return sorted(ranked,key=lambda r:(-r["score"],r["id"]))[:k]
