import os
import sys
import unittest

from tools.parser import extract_resume_text, read_text_from_file, extract_candidate_metadata
from tools.keyword_matcher import evaluate_candidate_match, extract_keywords_from_job_description
from tools.save_data import save_candidate_data, get_all_candidates_df, clear_candidates_database

class TestRecruitmentSystem(unittest.TestCase):
    
    def test_parser_metadata(self):
        sample_text = """
        Alex Morgan
        Senior Software Engineer
        Email: alex.morgan@testdomain.com
        Phone: +1 (555) 234-5678
        Location: New York, NY
        Skills: Python, Django, AWS, React, Docker
        """
        metadata = extract_candidate_metadata(sample_text)
        self.assertEqual(metadata["candidate_name"], "Alex Morgan")
        self.assertEqual(metadata["email"], "alex.morgan@testdomain.com")
        self.assertIn("555", metadata["phone_number"])

    def test_keyword_matcher(self):
        resume = "Experienced Python developer with Django, PostgreSQL, Docker, AWS, and Git."
        jd = "Looking for a Python Developer skilled in Django, AWS, Docker, Kubernetes, and React."
        
        eval_result = evaluate_candidate_match(resume, jd)
        self.assertGreater(eval_result["match_score"], 0.0)
        self.assertIn("Python", [k.capitalize() if len(k) <= 4 else k.title() for k in eval_result["matched_keywords"]] + eval_result["matched_keywords"])
        self.assertEqual(eval_result["decision"], "HIRE")

    def test_save_and_retrieve_database(self):
        clear_candidates_database()
        
        save_candidate_data(
            candidate_name="Test Candidate",
            email="test@candidate.com",
            phone_number="+1000000000",
            matching_keywords="Python, AWS",
            screening_result="HIRE",
            match_score="80.0",
            missing_keywords="Kubernetes",
            interview_questions="1. Tell us about AWS."
        )
        
        df = get_all_candidates_df()
        self.assertFalse(df.empty)
        self.assertEqual(len(df), 1)
        self.assertEqual(df.iloc[0]["Name"], "Test Candidate")
        self.assertEqual(df.iloc[0]["Email"], "test@candidate.com")

if __name__ == "__main__":
    print("Running system unit tests...")
    unittest.main()
