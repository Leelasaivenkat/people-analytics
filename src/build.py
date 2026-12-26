"""Run the synthetic dataset and SQLite analysis, then build an offline dashboard."""
import argparse
import csv
import json
from pathlib import Path
from .analytics import ROOT, analyze, read_csv, load_db, query


def write_csv(rows, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        raise ValueError("Cannot write empty output")
    with destination.open("w", newline="", encoding="utf-8") as out:
        writer = csv.DictWriter(out, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ROOT / "data/employment.csv")
    parser.add_argument("--output", type=Path, default=ROOT / "reports")
    args = parser.parse_args()
    records = read_csv(args.input)
    metrics, reasons = analyze(records)
    with load_db(records) as con:
        cohorts = query(con, "onboarding_cohorts.sql")
    args.output.mkdir(parents=True, exist_ok=True)
    write_csv(metrics, args.output / "monthly_metrics.csv")
    write_csv(reasons, args.output / "exit_reasons.csv")
    write_csv(cohorts, args.output / "onboarding_cohorts.csv")
    payload = json.dumps({"metrics": metrics, "reasons": reasons, "cohorts": cohorts}, separators=(",", ":"), ensure_ascii=True)
    template = (ROOT / "src/dashboard.html").read_text(encoding="utf-8")
    (args.output / "dashboard.html").write_text(template.replace("__WORKFORCE_JSON__", payload), encoding="utf-8")
    print(f"Validated {len(records):,} employment episodes and {len(metrics)} department-month observations.")
    print(f"Reports: {args.output}")


if __name__ == "__main__":
    main()
