#!/usr/bin/env python3
"""Load the evidence into SQLite, then export it for the map.

    data/*.csv --> data/evidence.db (schema.sql checks every row) --> data.js

The map reads only what the database accepted. A bad value, a missing
source or an unused source stops the build.
"""
import csv
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DB = DATA / "evidence.db"


def rows(name):
    with open(DATA / f"{name}.csv", newline="", encoding="utf-8") as f:
        # Blank cells become NULL.
        return [{k: v or None for k, v in r.items()} for r in csv.DictReader(f)]


def insert(db, table, row):
    marks = ",".join("?" * len(row))
    return db.execute(f"INSERT INTO {table} ({','.join(row)}) VALUES ({marks})", list(row.values())).lastrowid


def load_cited(db, name, table, link, key):
    """Load rows whose `sources` column lists source ids, split by ';'."""
    for row in rows(name):
        cited = row.pop("sources").split(";")
        rid = insert(db, table, row)

        for sid in cited:
            insert(db, link, {key: rid, "source_id": sid})


def load():
    DB.unlink(missing_ok=True)
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    db.executescript((DATA / "schema.sql").read_text())

    for row in rows("sources"):
        insert(db, "source", row)
    load_cited(db, "people", "person", "person_source", "person_id")
    load_cited(db, "counts", "local_count", "count_source", "count_id")

    for row in rows("claims"):
        row["source_id"] = row.pop("source")
        insert(db, "claim", row)
    for row in rows("model_country"):
        insert(db, "model_country", row)

    unused = db.execute("""SELECT id FROM source WHERE id NOT IN (
        SELECT source_id FROM person_source UNION SELECT source_id FROM count_source
        UNION SELECT source_id FROM claim UNION SELECT source_id FROM model_country)""").fetchall()
    if unused:
        raise SystemExit(f"Unused sources: {[r[0] for r in unused]}")
    db.commit()
    return db


def cited(db, table, link, key):
    out = []
    for r in db.execute(f"SELECT * FROM {table} ORDER BY month, id"):
        row = dict(r)
        row["sources"] = [s[0] for s in db.execute(f"SELECT source_id FROM {link} WHERE {key} = ? ORDER BY rowid", (r["id"],))]
        out.append(row)
    return out


def export(db):
    data = {
        "people": cited(db, "person", "person_source", "person_id"),
        "counts": cited(db, "local_count", "count_source", "count_id"),
        "claims": [dict(r) for r in db.execute("SELECT * FROM claim ORDER BY month, id")],
        "sources": {r["id"]: dict(r) for r in db.execute("SELECT * FROM source")},
        "model": {r["polygon"]: dict(r) for r in db.execute("SELECT * FROM model_country")},
    }
    (ROOT / "data.js").write_text("var DATA = " + json.dumps(data, ensure_ascii=False, indent=1) + ";\n", encoding="utf-8")
    return data


if __name__ == "__main__":
    d = export(load())
    print(len(d["people"]), "people,", len(d["counts"]), "local counts,", len(d["sources"]), "sources,", len(d["model"]), "modeled countries")
