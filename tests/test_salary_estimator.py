import unittest
from src.analytics.salary_estimator import SalaryFairPayEstimator

class TestSalaryFairPayEstimator(unittest.TestCase):
    def setUp(self):
        self.estimator = SalaryFairPayEstimator()

    def test_estimate_fair_compensation_default(self):
        result = self.estimator.estimate_fair_compensation(job_title="Software Engineer", city="Bangalore", years_exp=3.0)
        self.assertEqual(result["matched_role_archetype"], "Software Engineer")
        self.assertGreater(result["estimated_median_lpa"], 0)
        self.assertTrue(result["is_realistic_range"])

    def test_estimate_fair_compensation_with_listed_salary(self):
        result = self.estimator.estimate_fair_compensation(
            job_title="Data Scientist",
            city="Mumbai",
            years_exp=4.0,
            listed_min=1_400_000.0,
            listed_max=2_000_000.0
        )
        self.assertEqual(result["matched_role_archetype"], "Data Scientist")
        self.assertIn("Realistic Market Range", result["audit_verdict"])
        self.assertTrue(result["is_realistic_range"])

    def test_estimate_fair_compensation_clickbait_spread(self):
        result = self.estimator.estimate_fair_compensation(
            job_title="Data Analyst",
            city="Pune",
            years_exp=2.0,
            listed_min=300_000.0,
            listed_max=2_000_000.0
        )
        self.assertFalse(result["is_realistic_range"])
        self.assertIn("Suspiciously Wide Clickbait Spread", result["audit_verdict"])

    def test_estimate_fair_compensation_lowball(self):
        result = self.estimator.estimate_fair_compensation(
            job_title="Product Manager",
            city="Bangalore",
            years_exp=5.0,
            listed_min=500_000.0,
            listed_max=600_000.0
        )
        self.assertFalse(result["is_realistic_range"])
        self.assertIn("Severe Lowball", result["audit_verdict"])

if __name__ == "__main__":
    unittest.main()
