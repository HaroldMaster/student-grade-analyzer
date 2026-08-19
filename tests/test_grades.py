"""Unit tests for src/grades/grades.py.

Covers load_grades, average_score, highest_score, lowest_score,
count_passed and count_failed: normal cases, edge cases and error
conditions, per the approved test plan.
"""

import tempfile
import unittest
from pathlib import Path

from grades.grades import (
    average_score,
    count_failed,
    count_passed,
    highest_score,
    load_grades,
    lowest_score,
)


class CSVFixtureTestCase(unittest.TestCase):
    """Base test case that writes throwaway CSV files for load_grades tests."""

    def setUp(self) -> None:
        self._tmp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp_dir.cleanup)

    def _write_csv(self, content: str, filename: str = "grades.csv") -> Path:
        path = Path(self._tmp_dir.name) / filename
        path.write_text(content, encoding="utf-8")
        return path


class LoadGradesTests(CSVFixtureTestCase):
    def test_loads_valid_csv_with_multiple_rows(self):
        path = self._write_csv(
            "student_id,name,score\n"
            "STU001,Ana Garcia,62\n"
            "STU002,Luis Garcia,84\n"
        )

        records = load_grades(path)

        self.assertEqual(
            records,
            [
                {"student_id": "STU001", "name": "Ana Garcia", "score": 62.0},
                {"student_id": "STU002", "name": "Luis Garcia", "score": 84.0},
            ],
        )
        self.assertIsInstance(records[0]["score"], float)

    def test_loads_valid_csv_with_single_row(self):
        path = self._write_csv("student_id,name,score\nSTU001,Ana Garcia,62\n")

        records = load_grades(path)

        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["student_id"], "STU001")

    def test_accepts_str_path(self):
        path = self._write_csv("student_id,name,score\nSTU001,Ana Garcia,62\n")

        records = load_grades(str(path))

        self.assertEqual(len(records), 1)

    def test_accepts_path_object(self):
        path = self._write_csv("student_id,name,score\nSTU001,Ana Garcia,62\n")

        records = load_grades(path)

        self.assertEqual(len(records), 1)

    def test_ignores_extra_columns_and_column_order(self):
        path = self._write_csv(
            "score,extra,student_id,name\n70,ignored,STU001,Ana Garcia\n"
        )

        records = load_grades(path)

        self.assertEqual(
            records,
            [{"student_id": "STU001", "name": "Ana Garcia", "score": 70.0}],
        )

    def test_missing_required_column_raises_value_error(self):
        path = self._write_csv("student_id,name\nSTU001,Ana Garcia\n")

        with self.assertRaises(ValueError):
            load_grades(path)

    def test_empty_file_raises_value_error(self):
        path = self._write_csv("")

        with self.assertRaises(ValueError):
            load_grades(path)

    def test_header_only_no_data_rows_raises_value_error(self):
        path = self._write_csv("student_id,name,score\n")

        with self.assertRaises(ValueError):
            load_grades(path)

    def test_non_numeric_score_raises_value_error(self):
        path = self._write_csv("student_id,name,score\nSTU001,Ana Garcia,not-a-number\n")

        with self.assertRaises(ValueError):
            load_grades(path)

    def test_negative_score_raises_value_error(self):
        path = self._write_csv("student_id,name,score\nSTU001,Ana Garcia,-1\n")

        with self.assertRaises(ValueError):
            load_grades(path)

    def test_score_above_100_raises_value_error(self):
        path = self._write_csv("student_id,name,score\nSTU001,Ana Garcia,101\n")

        with self.assertRaises(ValueError):
            load_grades(path)

    def test_score_boundary_zero_is_accepted(self):
        path = self._write_csv("student_id,name,score\nSTU001,Ana Garcia,0\n")

        records = load_grades(path)

        self.assertEqual(records[0]["score"], 0.0)

    def test_score_boundary_hundred_is_accepted(self):
        path = self._write_csv("student_id,name,score\nSTU001,Ana Garcia,100\n")

        records = load_grades(path)

        self.assertEqual(records[0]["score"], 100.0)

    def test_missing_file_raises_file_not_found_error(self):
        missing_path = Path(self._tmp_dir.name) / "does-not-exist.csv"

        with self.assertRaises(FileNotFoundError):
            load_grades(missing_path)


class AverageScoreTests(unittest.TestCase):
    def test_average_of_multiple_records(self):
        records = [{"score": 60.0}, {"score": 80.0}, {"score": 100.0}]

        self.assertEqual(average_score(records), 80.0)

    def test_average_of_single_record(self):
        records = [{"score": 42.0}]

        self.assertEqual(average_score(records), 42.0)

    def test_average_of_empty_list_raises_zero_division_error(self):
        with self.assertRaises(ZeroDivisionError):
            average_score([])


class HighestScoreTests(unittest.TestCase):
    def test_returns_record_with_highest_score(self):
        records = [
            {"student_id": "STU001", "score": 62.0},
            {"student_id": "STU002", "score": 84.0},
            {"student_id": "STU003", "score": 45.0},
        ]

        self.assertEqual(highest_score(records), {"student_id": "STU002", "score": 84.0})

    def test_returns_first_record_on_tie(self):
        records = [
            {"student_id": "STU001", "score": 90.0},
            {"student_id": "STU002", "score": 90.0},
        ]

        self.assertEqual(highest_score(records)["student_id"], "STU001")

    def test_single_record_is_returned(self):
        records = [{"student_id": "STU001", "score": 55.0}]

        self.assertEqual(highest_score(records), records[0])

    def test_empty_list_raises_value_error(self):
        with self.assertRaises(ValueError):
            highest_score([])


class LowestScoreTests(unittest.TestCase):
    def test_returns_record_with_lowest_score(self):
        records = [
            {"student_id": "STU001", "score": 62.0},
            {"student_id": "STU002", "score": 84.0},
            {"student_id": "STU003", "score": 45.0},
        ]

        self.assertEqual(lowest_score(records), {"student_id": "STU003", "score": 45.0})

    def test_returns_first_record_on_tie(self):
        records = [
            {"student_id": "STU001", "score": 30.0},
            {"student_id": "STU002", "score": 30.0},
        ]

        self.assertEqual(lowest_score(records)["student_id"], "STU001")

    def test_single_record_is_returned(self):
        records = [{"student_id": "STU001", "score": 55.0}]

        self.assertEqual(lowest_score(records), records[0])

    def test_empty_list_raises_value_error(self):
        with self.assertRaises(ValueError):
            lowest_score([])


class CountPassedFailedTests(unittest.TestCase):
    def setUp(self) -> None:
        self.records = [
            {"student_id": "STU001", "score": 59.0},
            {"student_id": "STU002", "score": 60.0},
            {"student_id": "STU003", "score": 75.0},
            {"student_id": "STU004", "score": 100.0},
        ]

    def test_count_passed_with_default_threshold(self):
        self.assertEqual(count_passed(self.records), 3)

    def test_count_failed_with_default_threshold(self):
        self.assertEqual(count_failed(self.records), 1)

    def test_score_equal_to_default_threshold_counts_as_passed(self):
        records = [{"score": 60.0}]

        self.assertEqual(count_passed(records), 1)
        self.assertEqual(count_failed(records), 0)

    def test_count_passed_with_custom_threshold(self):
        self.assertEqual(count_passed(self.records, passing_score=70.0), 2)

    def test_count_failed_with_custom_threshold(self):
        self.assertEqual(count_failed(self.records, passing_score=70.0), 2)

    def test_all_records_pass(self):
        records = [{"score": 90.0}, {"score": 95.0}]

        self.assertEqual(count_passed(records), 2)
        self.assertEqual(count_failed(records), 0)

    def test_all_records_fail(self):
        records = [{"score": 10.0}, {"score": 20.0}]

        self.assertEqual(count_passed(records), 0)
        self.assertEqual(count_failed(records), 2)

    def test_empty_list_counts_are_zero(self):
        self.assertEqual(count_passed([]), 0)
        self.assertEqual(count_failed([]), 0)

    def test_passed_and_failed_are_consistent_across_thresholds(self):
        for threshold in (0.0, 50.0, 60.0, 100.0):
            with self.subTest(threshold=threshold):
                passed = count_passed(self.records, passing_score=threshold)
                failed = count_failed(self.records, passing_score=threshold)
                self.assertEqual(passed + failed, len(self.records))


if __name__ == "__main__":
    unittest.main()
