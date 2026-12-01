import unittest
from app import (
    assign_grade,
    calculate_percentage,
    evaluate_attendance_status,
    evaluate_pass_fail,
)


class TestAcademicAlgorithms(unittest.TestCase):
    def test_percentage_calculation(self):
        self.assertEqual(calculate_percentage(85, 100), 85.0)
        self.assertEqual(calculate_percentage(0, 0), 0.0)

    def test_grade_boundaries(self):
        self.assertEqual(assign_grade(95.0), "O")
        self.assertEqual(assign_grade(90.0), "O")
        self.assertEqual(assign_grade(80.0), "A+")
        self.assertEqual(assign_grade(70.0), "A")
        self.assertEqual(assign_grade(60.0), "B+")
        self.assertEqual(assign_grade(50.0), "B")
        self.assertEqual(assign_grade(40.0), "C")
        self.assertEqual(assign_grade(39.9), "F")

    def test_pass_fail_evaluation(self):
        self.assertEqual(evaluate_pass_fail([75.0, 62.0, 50.0], 62.33), "Pass")
        # Fails if any single subject is below 40%
        self.assertEqual(evaluate_pass_fail([90.0, 88.0, 35.0], 71.0), "Fail")
        self.assertEqual(evaluate_pass_fail([], 0.0), "Pending")

    def test_attendance_eligibility(self):
        self.assertEqual(evaluate_attendance_status(30, 40), (75.0, "Eligible"))
        self.assertEqual(evaluate_attendance_status(27, 40), (67.5, "Warning"))
        self.assertEqual(evaluate_attendance_status(20, 40), (50.0, "Detained"))
        self.assertEqual(evaluate_attendance_status(0, 0), (0.0, "No Records"))


if __name__ == "__main__":
    unittest.main()
