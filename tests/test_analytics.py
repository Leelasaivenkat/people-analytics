import tempfile
import unittest
from pathlib import Path

from src.analytics import analyze, load_db, query, read_csv, validate
from src.generate_data import simulate, write_csv


def episode(i, start, end="", kind="", reason=""):
    return {"employee_id": i, "department": "Sales", "site": "Pune",
            "job_level": "Associate", "hire_date": start,
            "termination_date": end, "exit_type": kind, "exit_reason": reason}


class WorkforceTests(unittest.TestCase):
    def test_deterministic_dataset(self):
        self.assertEqual(simulate(42), simulate(42))
        self.assertNotEqual(simulate(42), simulate(43))

    def test_csv_roundtrip(self):
        records = simulate()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "episodes.csv"
            write_csv(records, path)
            self.assertEqual(records, read_csv(path))

    def test_rejects_duplicate_ids(self):
        item = episode("E00001", "2023-12-31")
        with self.assertRaisesRegex(ValueError, "duplicate"):
            validate([item, item.copy()])

    def test_rejects_exit_before_hire(self):
        with self.assertRaisesRegex(ValueError, "invalid termination"):
            validate([episode("E1", "2024-02-01", "2024-01-31", "Voluntary", "Personal")])

    def test_rejects_active_exit_details(self):
        with self.assertRaisesRegex(ValueError, "active employee"):
            validate([episode("E2", "2024-02-01", "", "Voluntary", "Personal")])

    def test_headcount_same_day_hire_and_exit(self):
        records = [
            episode("E1", "2023-01-01", "2024-01-01", "Voluntary", "Career move"),
            episode("E2", "2024-01-31"),
            episode("E3", "2024-01-15", "2024-01-15", "Involuntary", "Performance"),
        ]
        with load_db(records) as conn:
            rows = query(conn, "monthly_metrics.sql")
        jan = next(r for r in rows if r["department"] == "Sales" and r["month_start"] == "2024-01-01")
        self.assertEqual((jan["opening_hc"], jan["hires"], jan["exits"], jan["closing_hc"]), (1, 2, 2, 1))
        self.assertEqual(jan["voluntary_exits"], 1)
        self.assertEqual(jan["exits_under_year"], 1)  # Jan 1 to Jan 1 is 365 days, excluded.

    def test_rolling_rate_suppressed_for_first_11_months(self):
        records = [
            episode("E1", "2023-01-01"),
            episode("E2", "2023-01-01", "2024-12-31", "Voluntary", "Personal"),
        ]
        rows, _ = analyze(records)
        sales = [r for r in rows if r["department"] == "Sales"]
        self.assertTrue(all(r["trailing_12m_exit_pct"] is None for r in sales[:11]))
        self.assertAlmostEqual(sales[11]["trailing_12m_exit_pct"], 51.06, places=2)

    def test_full_simulation_reconciles(self):
        rows, reasons = analyze(simulate())
        self.assertEqual(len(rows), 24 * 6)
        for r in rows:
            self.assertEqual(r["opening_hc"] + r["hires"] - r["exits"], r["closing_hc"])
            self.assertLessEqual(r["voluntary_exits"], r["exits"])
            self.assertLessEqual(r["exits_under_year"], r["exits"])
        company_exits = sum(r["exits"] for r in rows if r["department"] == "All departments")
        self.assertEqual(company_exits, sum(r["exits"] for r in reasons))


    def test_onboarding_cohort_excludes_incomplete_follow_up_and_counts_day_90(self):
        records = [
            episode("E1", "2025-01-01", "2025-04-01", "Voluntary", "Personal"),
            episode("E2", "2025-01-01", "2025-04-02", "Voluntary", "Personal"),
            episode("E3", "2025-12-01", "2025-12-20", "Voluntary", "Personal"),
            episode("E4", "2024-12-01"),  # Prior window: excluded.
        ]
        with load_db(records) as conn:
            result = query(conn, "onboarding_cohorts.sql")
        dec = next(r for r in result if r["department"] == "All departments" and r["month_start"] == "2025-12-01")
        self.assertEqual((dec["eligible_hires"], dec["early_exits"], dec["exit_90d_pct"]), (2, 1, 50.0))
        jan = next(r for r in result if r["department"] == "All departments" and r["month_start"] == "2024-01-01")
        self.assertIsNone(jan["exit_90d_pct"])

    def test_onboarding_cohort_reconciles_department_counts(self):
        with load_db(simulate()) as conn:
            result = query(conn, "onboarding_cohorts.sql")
        for company in (r for r in result if r["department"] == "All departments"):
            peers = [r for r in result if r["month_start"] == company["month_start"] and r["department"] != "All departments"]
            self.assertEqual(company["eligible_hires"], sum(r["eligible_hires"] for r in peers))
            self.assertEqual(company["early_exits"], sum(r["early_exits"] for r in peers))

if __name__ == "__main__":
    unittest.main()
