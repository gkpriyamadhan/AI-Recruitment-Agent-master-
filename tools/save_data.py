import os
import csv
import pandas as pd
from datetime import datetime

DATABASE_PATH = os.path.join("assets", "candidates_database.csv")

def ensure_database_exists():
    """Ensure assets directory and candidate database CSV file exist with correct headers."""
    os.makedirs("assets", exist_ok=True)
    if not os.path.isfile(DATABASE_PATH):
        with open(DATABASE_PATH, mode='w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow([
                'Timestamp', 
                'Name', 
                'Email', 
                'Phone number', 
                'Match Score (%)', 
                'Matching Keywords', 
                'Missing Keywords', 
                'Screening Decision', 
                'Interview Questions'
            ])

def save_candidate_data(
    candidate_name: str, 
    email: str, 
    phone_number: str, 
    matching_keywords: str, 
    screening_result: str,
    match_score: str = "N/A",
    missing_keywords: str = "N/A",
    interview_questions: str = "N/A"
) -> str:
    """Save candidate information and screening results to the CSV database."""
    ensure_database_exists()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Format list strings if passed as list or raw string
    if isinstance(matching_keywords, list):
        matching_keywords = ", ".join(matching_keywords)
    if isinstance(missing_keywords, list):
        missing_keywords = ", ".join(missing_keywords)
    if isinstance(interview_questions, list):
        interview_questions = "\n".join(interview_questions)

    with open(DATABASE_PATH, mode='a', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow([
            timestamp, 
            candidate_name, 
            email, 
            phone_number, 
            match_score, 
            matching_keywords, 
            missing_keywords, 
            screening_result, 
            interview_questions
        ])
    
    return f"Candidate record for {candidate_name} successfully saved to {DATABASE_PATH}"

def get_all_candidates_df() -> pd.DataFrame:
    """Return candidates database as a pandas DataFrame."""
    ensure_database_exists()
    try:
        df = pd.read_csv(DATABASE_PATH, encoding='utf-8')
        return df
    except Exception as e:
        print(f"Error reading candidate database: {e}")
        return pd.DataFrame(columns=[
            'Timestamp', 'Name', 'Email', 'Phone number', 
            'Match Score (%)', 'Matching Keywords', 'Missing Keywords', 
            'Screening Decision', 'Interview Questions'
        ])

def clear_candidates_database() -> str:
    """Clear all records from candidates database while retaining headers."""
    os.makedirs("assets", exist_ok=True)
    with open(DATABASE_PATH, mode='w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow([
            'Timestamp', 
            'Name', 
            'Email', 
            'Phone number', 
            'Match Score (%)', 
            'Matching Keywords', 
            'Missing Keywords', 
            'Screening Decision', 
            'Interview Questions'
        ])
    return "Candidate database cleared successfully."

if __name__ == "__main__":
    res = save_candidate_data("Jane Doe", "jane@example.com", "+1234567890", "Python, AWS", "HIRE", "85.0", "Kubernetes", "1. Tell me about your AWS experience.")
    print(res)
    print(get_all_candidates_df())