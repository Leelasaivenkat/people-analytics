"""Deterministically simulate a fictitious employer's employment episodes.

Rates are simulation inputs, not claims about an actual business.
One row represents one employment episode; no PII is generated.
"""
import argparse
import calendar
import csv
import random
from datetime import date, timedelta
from pathlib import Path

FIELDS = (
    "employee_id", "department", "site", "job_level", "hire_date",
    "termination_date", "exit_type", "exit_reason"
)
DEPARTMENTS = ("Customer Operations", "Engineering", "Finance", "People", "Sales")
BASE_COUNTS = (195, 170, 70, 35, 165)
# Monthly exit probability at steady state. Inputs chosen for illustrative variation.
EXIT_PROBABILITY = {
    "Customer Operations": .024, "Engineering": .009, "Finance": .008,
    "People": .009, "Sales": .018,
}
HIRE_COUNTS = (7, 5, 2, 1, 5)
REASONS = {
    "Voluntary": ("Career move", "Compensation", "Work-life balance", "Personal"),
    "Involuntary": ("Performance", "Business restructuring"),
}
SITES = ("Hyderabad", "Bengaluru", "Pune", "Remote")
LEVELS = ("Associate", "Specialist", "Lead", "Manager")


def random_date(rng, start, end):
    return start + timedelta(days=rng.randint(0, (end - start).days))


def simulate(seed=42):
    rng = random.Random(seed)
    records = []

    def hire(dept, hired):
        records.append(dict(
            employee_id=f"E{len(records)+1:05}",
            department=dept,
            site=rng.choices(SITES, weights=(35, 35, 15, 15))[0],
            job_level=rng.choices(LEVELS, weights=(45, 34, 13, 8))[0],
            hire_date=hired.isoformat(),
            termination_date="",
            exit_type="",
            exit_reason="",
        ))

    for dept, count in zip(DEPARTMENTS, BASE_COUNTS):
        for _ in range(count):
            hire(dept, random_date(rng, date(2020, 1, 1), date(2023, 12, 31)))

    for year in (2024, 2025):
        for month in range(1, 13):
            first = date(year, month, 1)
            last = date(year, month, calendar.monthrange(year, month)[1])
            # Simulate exits for employees active at the start of the month.
            for row in records:
                if row["termination_date"]:
                    continue
                tenure = (first - date.fromisoformat(row["hire_date"])).days
                multiplier = 1.6 if tenure < 365 else 1.0
                # Temporary 2025 pressure in the fictional Customer Operations unit.
                period = 1.25 if row["department"] == "Customer Operations" and year == 2025 else 1.0
                if rng.random() < EXIT_PROBABILITY[row["department"]] * multiplier * period:
                    row["termination_date"] = random_date(rng, first, last).isoformat()
                    kind = rng.choices(("Voluntary", "Involuntary"), weights=(82, 18))[0]
                    row["exit_type"] = kind
                    row["exit_reason"] = rng.choice(REASONS[kind])
            for dept, baseline in zip(DEPARTMENTS, HIRE_COUNTS):
                count = max(0, baseline + rng.choice((-2, -1, 0, 0, 1, 2)))
                for _ in range(count):
                    hire(dept, random_date(rng, first, last))
    return records


def write_csv(records, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(records)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", type=Path, default=Path("data/employment.csv"))
    args = parser.parse_args()
    records = simulate(args.seed)
    write_csv(records, args.output)
    print(f"Wrote {len(records):,} synthetic employment episodes to {args.output}")
