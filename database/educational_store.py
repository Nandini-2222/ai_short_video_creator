"""Persistent STEM projects, isolated from legacy project IDs."""
import sqlite3, json
from pathlib import Path
from contextlib import closing
DB_PATH = Path("creator_studio.db").resolve()

def _connect():
    c = sqlite3.connect(str(DB_PATH), timeout=15)
    c.row_factory = sqlite3.Row
    c.execute("""CREATE TABLE IF NOT EXISTS educational_projects (
        workflow_id TEXT PRIMARY KEY, topic TEXT NOT NULL, status TEXT NOT NULL,
        payload TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        updated_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
    return c

def _encode(value):
    if isinstance(value, Path): return str(value)
    raise TypeError(f"Unsupported project value: {type(value).__name__}")

def save(workflow):
    if not workflow.get("topic") or not workflow.get("workflow_id"):
        raise ValueError("Missing educational project identity")
    payload = json.dumps(workflow, ensure_ascii=False, default=_encode, allow_nan=False)
    with closing(_connect()) as c, c:
        c.execute("""INSERT INTO educational_projects(workflow_id,topic,status,payload)
          VALUES(?,?,?,?) ON CONFLICT(workflow_id) DO UPDATE SET
          topic=excluded.topic,status=excluded.status,payload=excluded.payload,
          updated_at=CURRENT_TIMESTAMP""", (workflow["workflow_id"],workflow["topic"],workflow["status"],payload))
    return workflow["workflow_id"]

def projects():
    with closing(_connect()) as c:
        return [dict(r) for r in c.execute("SELECT * FROM educational_projects ORDER BY updated_at DESC, workflow_id")]

def load(project_id):
    with closing(_connect()) as c:
        row=c.execute("SELECT payload FROM educational_projects WHERE workflow_id=?",(project_id,)).fetchone()
    if row is None: raise KeyError(project_id)
    return json.loads(row[0])

def counts():
    rows=[json.loads(r["payload"]) for r in projects()]
    result={k:sum(bool(w.get(k)) for w in rows) for k in ("research","script","video","seo","thumbnail","voice")}
    result["projects"]=len(rows)
    result["scenes"]=sum(len((w.get("video") or {}).get("scenes") or []) for w in rows)
    result["duration"]=sum(float((w.get("video") or {}).get("final_video_duration") or 0) for w in rows)
    with closing(_connect()) as c:
        if c.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='projects'").fetchone():
            for k in ("research","script","video"):
                result[k]+=c.execute(f"SELECT COUNT(*) FROM projects WHERE {k} IS NOT NULL AND trim({k}) != ''").fetchone()[0]
    return result


def delete_educational_project(project_id):
    """Remove only the STEM database record; never remove media files."""
    with closing(_connect()) as c, c:
        return c.execute("DELETE FROM educational_projects WHERE workflow_id=?", (project_id,)).rowcount == 1
