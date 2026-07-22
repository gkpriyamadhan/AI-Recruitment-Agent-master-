class TaskPrompts:
    @staticmethod
    def get_screening_task(resume_path: str = "assets/CV-English.pdf", jd_path: str = "assets/job_description.txt"):
        return f"""
        Evaluate whether the candidate has the skills and experience for the job. 
        The resume is in the file {resume_path} and the job description is in the file {jd_path}.
        Use the match_keywords function to find matching keywords in the resume to the job description.
        Provide a clear decision: HIRE or PASS.
        """

    @staticmethod
    def get_data_task(screening_summary: str, resume_path: str = "assets/CV-English.pdf"):
        return f"""
        First, extract the resume text from {resume_path}.
        Find the candidate's full name, email address, and phone number.

        From the screening results below, identify matching keywords and decision:
        {screening_summary}

        Then use the save_candidate_data function to record:
        - candidate_name
        - email
        - phone_number
        - matching_keywords
        - screening_result (HIRE or PASS)
        """

    @staticmethod
    def get_interview_task(screening_summary: str):
        return f"""
        Based on the candidate's screening summary below, identify technical skill gaps or areas needing validation:

        {screening_summary}

        Generate 5 specific, high-quality interview questions targeting those skill gaps with sample answer criteria.
        """