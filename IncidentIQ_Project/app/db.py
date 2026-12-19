import sqlite3, uuid
from datetime import datetime, timezone
from .config import DB_PATH

def connect():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c

def init_db():
    with connect() as c:
        c.execute('''CREATE TABLE IF NOT EXISTS incidents (
          id TEXT PRIMARY KEY, title TEXT, service TEXT, severity TEXT, symptoms TEXT,
          logs TEXT, root_cause TEXT, resolution TEXT, created_at TEXT)''')

def add_incident(x):
    iid = str(uuid.uuid4())[:8].upper()
    with connect() as c:
        c.execute("INSERT INTO incidents VALUES (?,?,?,?,?,?,?,?,?)",
          (iid,x["title"],x["service"],x["severity"],x["symptoms"],x.get("logs",""),
           x["root_cause"],x["resolution"],datetime.now(timezone.utc).isoformat()))
    return get_incident(iid)

def get_incident(iid):
    with connect() as c:
        r = c.execute("SELECT * FROM incidents WHERE id=?", (iid,)).fetchone()
        return dict(r) if r else None

def list_incidents():
    with connect() as c:
        return [dict(r) for r in c.execute("SELECT * FROM incidents ORDER BY created_at DESC")]

def find_similar(query):
    words = [w for w in query.lower().split() if len(w)>3]
    scored = []
    for item in list_incidents():
        hay = " ".join(str(item.get(k,"")) for k in ("title","service","symptoms","logs","root_cause","resolution")).lower()
        score = sum(w in hay for w in words)
        if score: scored.append((score,item))
    return [x[1] for x in sorted(scored,key=lambda x:x[0],reverse=True)[:5]]
