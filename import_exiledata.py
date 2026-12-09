"""Download documented ExileData tables for an explicitly selected patch."""
import argparse
import json
import re
from pathlib import Path
from urllib.request import urlopen
from theorycraft import connect, ingest

TABLES = ("skills", "skill_gems", "ascendancies", "keywords", "mods", "uniques")

def download(patch, table, root):
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]+)+", patch):
        raise ValueError("Specify an exact numeric patch, not latest")
    url = f"https://data.exiledata.dev/poe2/{patch}/{table}.min.json"
    with urlopen(url, timeout=90) as response:
        if response.headers.get("x-exiledata-patch") != patch:
            raise ValueError(f"Patch header missing or mismatched: {url}")
        raw = response.read()
    data = json.loads(raw)
    if not isinstance(data, (dict, list)) or not data:
        raise ValueError(f"Unexpected or empty dataset: {table}")
    path = root / patch / (table + ".json")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)
    return path, url

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--patch", required=True)
    parser.add_argument("--db", default="game.db")
    parser.add_argument("--root", type=Path, default=Path("data/raw"))
    parser.add_argument("--tables", nargs="+", choices=TABLES, default=TABLES)
    args = parser.parse_args()
    with connect(args.db) as db:
        for table in args.tables:
            path, url = download(args.patch, table, args.root)
            print(table, ingest(db, path, args.patch, table, url), "records")

if __name__ == "__main__":
    main()
