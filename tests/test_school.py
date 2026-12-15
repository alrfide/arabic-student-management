import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from school import School, page  # noqa: E402


class SchoolTest(unittest.TestCase):
    def setUp(self):
        self.s = School(":memory:")
        self.a = self.s.add_student("أحمد", "أول أ")
        self.b = self.s.add_student("سارة", "أول أ")

    def test_weighted_average(self):
        self.s.add_grade(self.a, "رياضيات", 80, 100, weight=2)
        self.s.add_grade(self.a, "عربي", 45, 50, weight=1)
        # (0.8*2 + 0.9*1) / 3 = 83.33%
        self.assertEqual(self.s.average(self.a), 83.33)
        self.assertIsNone(self.s.average(self.b))

    def test_grade_out_of_range(self):
        with self.assertRaises(ValueError):
            self.s.add_grade(self.a, "رياضيات", 120, 100)
        with self.assertRaises(ValueError):
            self.s.add_grade(999, "رياضيات", 10)

    def test_attendance_rate(self):
        for day, present in [("2026-12-01", True), ("2026-12-02", True),
                             ("2026-12-03", False), ("2026-12-04", True)]:
            self.s.mark_attendance(self.a, day, present)
        self.assertEqual(self.s.attendance_rate(self.a), 75.0)
        self.assertIsNone(self.s.attendance_rate(self.b))

    def test_ranking_order(self):
        self.s.add_grade(self.a, "رياضيات", 70)
        self.s.add_grade(self.b, "رياضيات", 95)
        ranks = self.s.ranking("أول أ")
        self.assertEqual([r["name"] for r in ranks], ["سارة", "أحمد"])

    def test_fees_partial_and_overpay(self):
        fee = self.s.add_fee(self.a, 500, "فصل أول")
        r = self.s.pay_fee(fee, 200)
        self.assertEqual(r["remaining"], "300")
        with self.assertRaises(ValueError):
            self.s.pay_fee(fee, 400)

    def test_report(self):
        self.s.add_grade(self.a, "رياضيات", 80)
        self.s.add_grade(self.b, "رياضيات", 100)
        self.s.add_fee(self.a, 500)
        rep = self.s.report("أول أ")
        self.assertEqual(rep["students"], 2)
        self.assertEqual(rep["class_average"], 90.0)
        self.assertEqual(rep["top"]["name"], "سارة")
        self.assertEqual(rep["fees_due"], "500.00")

    def test_page_escaping(self):
        self.s.add_student("<b>x</b>", "أول أ")
        self.assertNotIn("<b>x</b>", page(self.s))


if __name__ == "__main__":
    unittest.main()
