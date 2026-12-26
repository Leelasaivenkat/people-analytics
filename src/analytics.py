"""Validate and load employment episodes; calculate workforce metrics in SQLite."""
import csv
import sqlite3
from datetime import date
from pathlib import Path

from .generate_data import DEPARTMENTS, FIELDS, LEVELS, REASONS, SITES

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = """
CREATE TABLE employment (
    employee_id TEXT PRIMARY KEY,
    department TEXT NOT NULL,
    site TEXT NOT NULL,
    job_level TEXT NOT NULL,
    hire_date TEXT NOT NULL,
    termination_date TEXT,
    exit_type TEXT,
    exit_reason TEXT,
    CHECK (termination_date IS NULL OR termination_date >= hire_date),
    CHECK ((termination_date IS NULL AND exit_type IS NULL AND exit_reason IS NULL) OR
           (termination_date IS NOT NULL AND exit_type IN ('Voluntary','Involuntary') AND exit_reason IS NOT NULL))
);
CREATE INDEX employment_department ON employment(department);
CREATE INDEX employment_hire_date ON employment(hire_date);
CREATE INDEX employment_termination_date ON employment(termination_date);
"""


def validate(records):
    """Fail fast on duplicate IDs, bad dates, invalid categories and incomplete exits."""
    visited = set()
    for i, row in enumerate(records, start=2):
        if not row["employee_id"] or row["employee_id"] in visited:
            raise ValueError(f"CSV row {i}: missing or duplicate employee_id")
        visited.add(row["employee_id"])
        if row["department"] not in DEPARTMENTS or row["site"] not in SITES or row["job_level"] not in LEVELS:
            raise ValueError(f"CSV row {i}: invalid category")
        try:
            hire = date.fromisoformat(row["hire_date"])
            termination = date.fromisoformat(row["termination_date"]) if row["termination_date"] else None
        except ValueError as exc:
            raise ValueError(f"CSV row {i}: invalid ISO date") from exc
        if termination is not None:
            if termination < hire or row["exit_type"] not in REASONS or row["exit_reason"] not in REASONS[row["exit_type"]]:
                raise ValueError(f"CSV row {i}: invalid termination episode")
        elif row["exit_type"] or row["exit_reason"]:
            raise ValueError(f"CSV row {i}: active employee has exit metadata")


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as src:
        reader = csv.DictReader(src)
        if tuple(reader.fieldnames or ()) != FIELDS:
            raise ValueError(f"Expected columns {FIELDS}")
        records = list(reader)
    validate(records)
    return records


def load_db(records):
    validate(records)
    connection = sqlite3.connect(":memory:")
    connection.row_factory = sqlite3.Row
    connection.executescript(SCHEMA)
    connection.executemany(
        "INSERT INTO employment VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (tuple(row[name] or None for name in FIELDS) for row in records),
    )
    return connection


def query(connection, filename):
    sql = (ROOT / "sql" / filename).read_text(encoding="utf-8")
    return [dict(row) for row in connection.execute(sql)]


def analyze(records):
    with load_db(records) as con:
        metrics = query(con, "monthly_metrics.sql")
        reasons = query(con, "exit_reasons.sql")
    # Reconcile headcount and exits against departmental roll-ups.
    for row in metrics:
        if row["opening_hc"] + row["hires"] - row["exits"] != row["closing_hc"]:
            raise ValueError(f"Headcount bridge failed for {row['department']}, {row['month_start']}")
    for company in (r for r in metrics if r["department"] == "All departments"):
        departments = [r for r in metrics if r["month_start"] == company["month_start"] and r["department"] != "All departments"]
        for field in ("opening_hc", "hires", "exits", "closing_hc", "voluntary_exits", "exits_under_year"):
            if sum(r[field] for r in departments) != company[field]:
                raise ValueError(f"Department reconciliation failed: {company['month_start']}, {field}")
    return metrics, reasons
