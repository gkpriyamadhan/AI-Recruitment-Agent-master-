import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from tools.parser import extract_resume_text, read_text_from_file, extract_candidate_metadata
from tools.keyword_matcher import evaluate_candidate_match, extract_keywords_from_job_description
from tools.save_data import save_candidate_data

def get_valid_resume_path():
    """Find valid candidate resume file in assets directory."""
    candidates = [
        os.path.join("assets", "CV-English.txt"),
        os.path.join("assets", "CV-English.pdf"),
        os.path.join("assets", "CV-English.docx")
    ]
    for path in candidates:
        if os.path.exists(path) and os.path.getsize(path) > 0:
            return path
    return candidates[0]

def run_local_screening(resume_path: str, jd_path: str):
    """Fallback local screening engine when OpenAI API key is missing or unavailable."""
    print("\n--- Running AI Recruitment Screening Engine (Local NLP Mode) ---")
    
    resume_text = extract_resume_text(resume_path)
    if not resume_text:
        print(f"Error: Could not read resume text from {resume_path}")
        return

    jd_text = read_text_from_file(jd_path)
    if not jd_text:
        print(f"Error: Could not read job description from {jd_path}")
        return

    # Extract metadata
    metadata = extract_candidate_metadata(resume_text)
    candidate_name = metadata.get("candidate_name", "Unknown Candidate")
    email = metadata.get("email", "N/A")
    phone_number = metadata.get("phone_number", "N/A")

    # Match evaluation
    match_eval = evaluate_candidate_match(resume_text, jd_text)
    match_score = str(match_eval["match_score"])
    matched_keywords = ", ".join(match_eval["matched_keywords"]) if match_eval["matched_keywords"] else "None"
    missing_keywords = ", ".join(match_eval["missing_keywords"]) if match_eval["missing_keywords"] else "None"
    screening_result = match_eval["decision"]

    # Generate sample skill-gap questions
    questions = []
    for i, kw in enumerate(match_eval["missing_keywords"][:5], 1):
        questions.append(f"{i}. Describe your practical experience with {kw} and how you would apply it to this role.")
    
    if not questions:
        questions = [
            "1. Describe a complex technical project you led and the key architectural decisions you made.",
            "2. How do you approach debugging complex multi-component issues?",
            "3. How do you ensure code quality and unit testing coverage in your team?",
            "4. Describe a scenario where you had to quickly learn a new technology.",
            "5. What are your long-term technical growth goals for the next 2 years?"
        ]

    interview_questions = "\n".join(questions)

    # Save to database
    save_msg = save_candidate_data(
        candidate_name=candidate_name,
        email=email,
        phone_number=phone_number,
        matching_keywords=matched_keywords,
        screening_result=screening_result,
        match_score=match_score,
        missing_keywords=missing_keywords,
        interview_questions=interview_questions
    )

    print("\n=======================================================")
    print("SCREENING RESULTS SUMMARY")
    print("=======================================================")
    print(f"Candidate Name    : {candidate_name}")
    print(f"Email             : {email}")
    print(f"Phone Number      : {phone_number}")
    print(f"Match Score       : {match_score}%")
    print(f"Screening Decision: {screening_result}")
    print(f"Matched Skills    : {matched_keywords}")
    print(f"Missing Skills    : {missing_keywords}")
    print("\n-------------------------------------------------------")
    print("RECOMMENDED INTERVIEW QUESTIONS:")
    print("-------------------------------------------------------")
    print(interview_questions)
    print("\n-------------------------------------------------------")
    print(save_msg)
    print("=======================================================\n")

def run_autogen_screening(resume_path: str, jd_path: str):
    """Run full AutoGen multi-agent screening when OPENAI_API_KEY is configured."""
    try:
        from autogen import AssistantAgent, UserProxyAgent
        from config.function_map import register_functions
        from config.agent_config import (
            SCREENING_ASSISTANT_MESSAGE,
            INTERVIEW_ASSISTANT_MESSAGE,
            DATA_MANAGER_MESSAGE,
        )

        api_key = os.getenv("OPENAI_API_KEY")
        llm_config = {"model": "gpt-4o-mini", "api_key": api_key}

        screening_assistant = AssistantAgent(
            name="Screening Assistant",
            llm_config=llm_config,
            system_message=SCREENING_ASSISTANT_MESSAGE,
            is_termination_msg=lambda x: True if "TERMINATE" in str(x.get("content", "")) else False,
            max_consecutive_auto_reply=6,
            silent=True
        )

        interview_assistant = AssistantAgent(
            name="Interview Assistant",
            llm_config=llm_config,
            system_message=INTERVIEW_ASSISTANT_MESSAGE,
            is_termination_msg=lambda x: True if "TERMINATE" in str(x.get("content", "")) else False,
            max_consecutive_auto_reply=3,
            silent=True
        )

        data_manager = AssistantAgent(
            name="Data Manager",
            llm_config=llm_config,
            system_message=DATA_MANAGER_MESSAGE,
            is_termination_msg=lambda x: True if "TERMINATE" in str(x.get("content", "")) else False,
            max_consecutive_auto_reply=3,
            silent=True
        )

        user_proxy = UserProxyAgent(
            name="user_proxy",
            human_input_mode="NEVER",
            is_termination_msg=lambda msg: msg.get("content") is not None and "TERMINATE" in str(msg["content"]),
            max_consecutive_auto_reply=10,
            code_execution_config={"work_dir": "work_dir", "use_docker": False},
            silent=True
        )

        agents = {
            'screening_assistant': screening_assistant,
            'data_manager': data_manager,
            'user_proxy': user_proxy
        }
        register_functions(agents)

        print("\n--- Initiating AutoGen Multi-Agent Screening Workflow ---")
        
        screening_task = f"""
        Evaluate whether the candidate has the skills and experience for the job. 
        The resume is in {resume_path} and job description is in {jd_path}.
        Use the match_keywords function to find matching keywords in the resume.
        """

        screening_result = user_proxy.initiate_chat(
            screening_assistant,
            message=screening_task,
            max_turns=10
        )

        data_task = f"""
        Extract candidate details from {resume_path}.
        Screening summary:
        {screening_result.summary}

        Save candidate data using save_candidate_data tool.
        """

        data_result = user_proxy.initiate_chat(
            data_manager,
            message=data_task,
            max_turns=5
        )

        interview_task = f"""
        Based on the screening summary below, generate 5 interview questions targeting skill gaps:
        {screening_result.summary}
        """

        interview_result = user_proxy.initiate_chat(
            interview_assistant,
            message=interview_task,
            max_turns=5,
        )

        print("\nScreening Results:")
        print(screening_result.summary)
        print("\nData Management Results:")
        print(data_result.summary)
        print("\nRecommended Questions:")
        print(interview_result.summary)

    except Exception as e:
        print(f"\n[Warning] AutoGen multi-agent execution encountered an error: {e}")
        print("Falling back to local high-accuracy screening engine...\n")
        run_local_screening(resume_path, jd_path)

def main():
    resume_path = get_valid_resume_path()
    jd_path = os.path.join("assets", "job_description.txt")

    api_key = os.getenv("OPENAI_API_KEY")
    if api_key and api_key != "your_openai_api_key" and api_key.startswith("sk-"):
        run_autogen_screening(resume_path, jd_path)
    else:
        print("Note: OPENAI_API_KEY is not set or using default template in .env.")
        run_local_screening(resume_path, jd_path)

if __name__ == "__main__":
    main()