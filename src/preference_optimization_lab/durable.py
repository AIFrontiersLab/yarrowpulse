"""Local transaction boundary for a deterministic, side-effect-free worker."""
import json
import sqlite3
from contextlib import closing


def submit(path, tenant, key, request, worker):
    """Commit the result and its pending delivery together. Replay by tenant and key."""
    if not all(isinstance(v, str) and v.strip() for v in (tenant, key)):
        raise ValueError("tenant and key required")
    payload = json.dumps(request, sort_keys=True, allow_nan=False)
    with closing(sqlite3.connect(path, timeout=5)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("""CREATE TABLE IF NOT EXISTS jobs(
            tenant TEXT, id TEXT, payload TEXT, result TEXT,
            delivered INTEGER DEFAULT 0, PRIMARY KEY(tenant,id))""")
        prior = db.execute("SELECT payload,result FROM jobs WHERE tenant=? AND id=?",
                           (tenant, key)).fetchone()
        if prior:
            if prior[0] != payload:
                raise ValueError("key reused with different input")
            return json.loads(prior[1])
        result = json.dumps(worker(json.loads(payload)), allow_nan=False)
        db.execute("INSERT INTO jobs(tenant,id,payload,result) VALUES(?,?,?,?)",
                   (tenant, key, payload, result))
        return json.loads(result)


def drain(path, tenant, send):
    """At-least-once delivery. The receiver must deduplicate by (tenant, key)."""
    with closing(sqlite3.connect(path)) as db:
        rows = db.execute("SELECT id,result FROM jobs WHERE tenant=? AND delivered=0 ORDER BY rowid",
                          (tenant,)).fetchall()
        for key, result in rows:
            send(tenant, key, json.loads(result))
            with db:
                db.execute("UPDATE jobs SET delivered=1 WHERE tenant=? AND id=?", (tenant, key))
