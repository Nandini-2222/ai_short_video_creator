"""Persistent, bounded research cache. No credentials are stored."""
import hashlib
import json
import os
import time
import tempfile
from pathlib import Path

TTL_SECONDS = 3600
CACHE_VERSION = 8

def _path(topic):
    key = hashlib.sha256(topic.strip().encode("utf-8")).hexdigest()
    return Path(os.environ.get("STEM_RESEARCH_CACHE", str(Path.home() / ".stem_research_cache"))) / (key + ".json")

def load_report(topic):
    try:
        data = json.loads(_path(topic).read_text(encoding="utf-8"))
        age = time.time() - data["created"]
        if data["version"] == CACHE_VERSION and data["topic"] == topic and 0 <= age < TTL_SECONDS and isinstance(data["report"], str) and data["report"].strip():
            return data["report"]
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return None

def store_report(topic, report):
    path = _path(topic)
    tmp = None
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as f:
            tmp = Path(f.name)
            json.dump(dict(version=CACHE_VERSION, topic=topic, created=time.time(), report=report), f, ensure_ascii=False)
        os.replace(tmp, path)
    except OSError as exc:
        print("[RESEARCH CACHE] Write skipped:", exc)
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)
