"""Patch-isolated JSON ingestion and literal mechanic search (Python 3.10+)."""
import argparse
import hashlib
import json
import sqlite3
from pathlib import Path

def connect(path):
    db = sqlite3.connect(path)
    db.execute("""CREATE TABLE IF NOT EXISTS records (
        patch TEXT NOT NULL, category TEXT NOT NULL, source TEXT NOT NULL,
        digest TEXT NOT NULL, record_id TEXT NOT NULL, payload TEXT NOT NULL,
        PRIMARY KEY(patch, category, source, record_id))""")
    return db

def ingest(db, path, patch, category, source):
    raw = Path(path).read_bytes()
    data = json.loads(raw)
    if isinstance(data, list):
        entries = enumerate(data)
    elif isinstance(data, dict):
        entries = data.items()
    else:
        raise ValueError("Expected an array or object of records")
    digest = hashlib.sha256(raw).hexdigest()
    rows = [(patch, category, source, digest, str(k),
             json.dumps(v, ensure_ascii=False, sort_keys=True))
            for k, v in entries]
    with db:
        db.execute("DELETE FROM records WHERE patch=? AND category=? AND source=?",
                   (patch, category, source))
        db.executemany("INSERT INTO records VALUES (?,?,?,?,?,?)", rows)
    return len(rows)

def search(db, patch, term):
    return db.execute("""SELECT category, source, record_id, payload
        FROM records WHERE patch=? AND instr(lower(payload), lower(?))>0
        ORDER BY category, source, record_id""", (patch, term))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", default="game.db")
    sub = parser.add_subparsers(dest="command", required=True)
    imp = sub.add_parser("import")
    for arg in ("patch", "category", "source", "file"):
        imp.add_argument("--"+arg, required=True)
    query = sub.add_parser("search")
    query.add_argument("--patch", required=True)
    query.add_argument("term")
    args = parser.parse_args()
    with connect(args.db) as db:
        if args.command == "import":
            print(ingest(db, args.file, args.patch, args.category, args.source), "records imported")
        else:
            for category, source, key, payload in search(db, args.patch, args.term):
                print(json.dumps(dict(category=category, source=source,
                                      record_id=key, record=json.loads(payload)),
                                 ensure_ascii=False))

if __name__ == "__main__":
    main()
