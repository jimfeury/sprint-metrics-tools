import tempfile
import unittest
from pathlib import Path

import sprint_metrics


SAMPLE = """sprint,ticket_id,title,status,story_points,start_date,done_date,assignee
Sprint 24,T-101,Add password reset flow,Done,5,2026-10-13,2026-10-17,Alex Rivera
Sprint 24,T-104,Document billing API,In Progress,5,2026-10-16,,Sam Chen
Sprint 25,T-108,Design review for checkout,Done,1,2026-10-30,2026-10-30,Jordan Lee
Sprint 25,T-110,Improve mobile nav,In Progress,3,2026-10-28,,Morgan Blake
Sprint 26,T-119,Spike on cache invalidation,In Progress,,2026-11-14,,Sam Chen
"""


class SprintMetricsTests(unittest.TestCase):
    def setUp(self):
        handle = tempfile.NamedTemporaryFile(
            "w", suffix=".csv", delete=False, encoding="utf-8"
        )
        handle.write(SAMPLE)
        handle.close()
        self.path = Path(handle.name)
        self.rows = sprint_metrics.load_rows(self.path)

    def tearDown(self):
        self.path.unlink(missing_ok=True)

    def test_velocity_and_carryover(self):
        stats, blank_points = sprint_metrics.summarize_sprints(self.rows)
        self.assertEqual(stats["Sprint 24"]["velocity"], 5)
        self.assertEqual(stats["Sprint 24"]["carryover"], 5)
        self.assertEqual(stats["Sprint 25"]["velocity"], 1)
        self.assertEqual(stats["Sprint 25"]["carryover"], 3)
        self.assertEqual(stats["Sprint 26"]["velocity"], 0)
        self.assertEqual(stats["Sprint 26"]["carryover"], 0)
        self.assertEqual(blank_points, ["T-119"])

    def test_same_day_cycle_time_is_one(self):
        self.assertEqual(
            sprint_metrics.cycle_time_days("2026-10-30", "2026-10-30"),
            1,
        )

    def test_average_cycle_time_is_inclusive(self):
        stats, _ = sprint_metrics.summarize_sprints(self.rows)
        self.assertEqual(stats["Sprint 24"]["cycle_times"], [5])
        self.assertEqual(stats["Sprint 25"]["cycle_times"], [1])
        self.assertEqual(sprint_metrics.average(stats["Sprint 25"]["cycle_times"]), 1)

    def test_missing_file_raises(self):
        with self.assertRaises(FileNotFoundError):
            sprint_metrics.load_rows("no_such_file.csv")


if __name__ == "__main__":
    unittest.main()
