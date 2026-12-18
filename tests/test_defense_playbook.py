import sys
from pathlib import Path
import unittest

# Ensure root directory is on sys.path
repo_root = Path(__file__).resolve().parent.parent
if str(repo_root) not in sys.path:
    sys.path.insert(0, str(repo_root))

from src.agent.defense_playbook import CandidateDefensePlaybook, defense_playbook


class TestCandidateDefensePlaybook(unittest.TestCase):
    def setUp(self):
        self.playbook = CandidateDefensePlaybook()

    def test_generate_recruiter_screening_questions_structure(self):
        job_title = "Senior Software Engineer"
        company_name = "Tech Global"
        days_live = 45.0
        questions = self.playbook.generate_recruiter_screening_questions(
            job_title=job_title,
            company_name=company_name,
            days_live=days_live,
            is_ghost_suspect=True
        )

        self.assertIsInstance(questions, list)
        self.assertEqual(len(questions), 5)
        for item in questions:
            self.assertIn("question", item)
            self.assertIn("objective", item)
            self.assertIn("green_flag_answer", item)
            self.assertIn("red_flag_answer", item)

        self.assertIn(job_title, questions[0]["question"])
        self.assertIn("45 days live", questions[2]["question"])

    def test_generate_hiring_manager_outreach_content(self):
        job_title = "Data Engineer"
        company_name = "Data Corp"
        key_skills = "Python, SQL, PySpark"

        message = self.playbook.generate_hiring_manager_outreach(
            job_title=job_title,
            company_name=company_name,
            key_skills=key_skills
        )

        self.assertIsInstance(message, str)
        self.assertIn(job_title, message)
        self.assertIn(company_name, message)
        self.assertIn(key_skills, message)

    def test_singleton_instance(self):
        self.assertIsInstance(defense_playbook, CandidateDefensePlaybook)


if __name__ == "__main__":
    unittest.main()
