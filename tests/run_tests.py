"""
Automated checks for the hospital database.

There is no MySQL server in CI, so the MySQL scripts are translated to SQLite
with sqlglot and executed in memory. This checks that:
  1. the schema, seed data and views load without errors,
  2. every analytical query in queries/ runs and returns rows,
  3. all data-quality checks (query 13) return 0 problems.
Query results are written to results/<query>.md so they can be read on GitHub.

Run:  pip install sqlglot  &&  python tests/run_tests.py
For a real MySQL 8 run, see README > "Run it yourself".
"""
from __future__ import annotations

import re
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

import logging

import sqlglot

logging.getLogger("sqlglot").setLevel(logging.ERROR)

ROOT = Path(__file__).resolve().parents[1]
SKIP = re.compile(r"^\s*(DROP DATABASE|CREATE DATABASE|USE |SET FOREIGN_KEY_CHECKS)", re.I)


def statements(path: Path) -> list[str]:
    text = re.sub(r"--[^\n]*", "", path.read_text(encoding="utf-8"))
    return [s.strip() for s in text.split(";\n") if s.strip() and not SKIP.match(s.strip())]


def to_sqlite(sql: str) -> str:
    sql = re.sub(r"\bCREATE OR REPLACE VIEW\b", "CREATE VIEW", sql, flags=re.I)
    out = sqlglot.transpile(sql, read="mysql", write="sqlite", unsupported_level=sqlglot.ErrorLevel.IGNORE)
    # sqlglot emits TIMESTAMPDIFF(end, start, UNIT); quote the unit for the SQLite function below
    return re.sub(r",\s*'?(YEAR|MONTH|DAY|HOUR|MINUTE)'?\)", r", '\1')", ";\n".join(out))


def _dt(v: str | None) -> datetime | None:
    if v is None:
        return None
    v = str(v)
    return datetime.fromisoformat(v if len(v) > 10 else v + " 00:00:00")


def mysql_timestampdiff(end: str, start: str, unit: str) -> int | None:
    """MySQL TIMESTAMPDIFF(unit, start, end): whole units from start to end (sqlglot swaps the argument order)."""
    a, b = _dt(start), _dt(end)
    if a is None or b is None:
        return None
    unit = unit.upper()
    if unit in ("YEAR", "MONTH"):
        months = (b.year - a.year) * 12 + (b.month - a.month)
        if (b.day, b.time()) < (a.day, a.time()):
            months -= 1 if months > 0 else 0
        return months // 12 if unit == "YEAR" else months
    seconds = {"DAY": 86400, "HOUR": 3600, "MINUTE": 60}[unit]
    return int((b - a).total_seconds() // seconds)


def register_mysql_functions(con: sqlite3.Connection) -> None:
    con.create_function("TIMESTAMPDIFF", 3, mysql_timestampdiff, deterministic=True)
    con.create_function("YEAR", 1, lambda d: None if d is None else int(str(d)[:4]), deterministic=True)
    con.create_function("MONTH", 1, lambda d: None if d is None else int(str(d)[5:7]), deterministic=True)


def markdown(cur: sqlite3.Cursor, rows: list[tuple], limit: int = 40) -> str:
    head = [d[0] for d in cur.description]
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for r in rows[:limit]:
        lines.append("| " + " | ".join("" if v is None else str(v) for v in r) + " |")
    if len(rows) > limit:
        lines.append(f"\n_{len(rows) - limit} more rows not shown._")
    return "\n".join(lines)


def main() -> int:
    con = sqlite3.connect(":memory:")
    con.execute("PRAGMA foreign_keys = ON")
    register_mysql_functions(con)
    for f in ["01_schema.sql", "02_seed.sql", "03_views.sql"]:
        for s in statements(ROOT / "sql" / f):
            con.executescript(to_sqlite(s) + ";")
        print(f"loaded  sql/{f}")

    failures = 0
    (ROOT / "results").mkdir(exist_ok=True)
    for q in sorted((ROOT / "queries").glob("*.sql")):
        sql = q.read_text(encoding="utf-8")
        question = next((l[3:].strip() for l in sql.splitlines() if l.startswith("-- Q")), q.stem)
        try:
            cur = con.execute(to_sqlite(statements(q)[0]))
            rows = cur.fetchall()
        except Exception as e:  # noqa: BLE001
            print(f"FAIL    {q.name}: {e}")
            failures += 1
            continue
        ok = bool(rows)
        if q.name.startswith("13_"):
            bad = [r for r in rows if r[1] != 0]
            ok = not bad
            if bad:
                print("        data quality problems:", bad)
        print(f"{'ok  ' if ok else 'FAIL'}    {q.name}  ({len(rows)} rows)")
        failures += not ok
        (ROOT / "results" / f"{q.stem}.md").write_text(
            f"# {question}\n\nQuery: [`queries/{q.name}`](../queries/{q.name})\n\n{markdown(cur, rows)}\n",
            encoding="utf-8")
    fk = con.execute("PRAGMA foreign_key_check").fetchall()
    print(f"{'ok  ' if not fk else 'FAIL'}    foreign keys ({len(fk)} violations)")
    failures += bool(fk)
    print("\nALL TESTS PASSED" if not failures else f"\n{failures} FAILURE(S)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
