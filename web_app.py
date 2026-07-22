import streamlit as st
import os
import tempfile
import pandas as pd
from dotenv import load_dotenv

# Load env
load_dotenv()

from tools.parser import extract_resume_text, read_text_from_file, extract_candidate_metadata
from tools.keyword_matcher import evaluate_candidate_match, extract_keywords_from_job_description
from tools.save_data import save_candidate_data, get_all_candidates_df, clear_candidates_database

# Page configuration
st.set_page_config(
    page_title="AI Recruitment Assistant & Multi-Agent Screener",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for rich aesthetics
st.markdown("""
<style>
    /* Dark glassmorphism container styling */
    .stApp {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #0f172a 100%);
        color: #f8fafc;
    }
    
    .main-header {
        font-family: 'Inter', sans-serif;
        font-size: 2.2rem;
        font-weight: 800;
        background: linear-gradient(90deg, #38bdf8, #818cf8, #c084fc);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    
    .sub-header {
        font-size: 1.05rem;
        color: #94a3b8;
        margin-bottom: 2rem;
    }

    .metric-card {
        background: rgba(30, 41, 59, 0.7);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 12px;
        padding: 1.25rem;
        text-align: center;
        backdrop-filter: blur(10px);
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
    }
    
    .badge-hire {
        background-color: #059669;
        color: #ecfdf5;
        padding: 6px 16px;
        border-radius: 20px;
        font-weight: 700;
        display: inline-block;
        font-size: 1.1rem;
    }

    .badge-pass {
        background-color: #dc2626;
        color: #fef2f2;
        padding: 6px 16px;
        border-radius: 20px;
        font-weight: 700;
        display: inline-block;
        font-size: 1.1rem;
    }
    
    .skill-chip {
        display: inline-block;
        background: rgba(56, 189, 248, 0.15);
        color: #38bdf8;
        border: 1px solid rgba(56, 189, 248, 0.3);
        border-radius: 16px;
        padding: 4px 12px;
        margin: 3px;
        font-size: 0.85rem;
        font-weight: 600;
    }

    .skill-chip-missing {
        display: inline-block;
        background: rgba(244, 63, 94, 0.15);
        color: #f43f5e;
        border: 1px solid rgba(244, 63, 94, 0.3);
        border-radius: 16px;
        padding: 4px 12px;
        margin: 3px;
        font-size: 0.85rem;
        font-weight: 600;
    }

    .stButton>button {
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.3s ease;
    }

</style>
""", unsafe_allow_html=True)

# Preset Job Descriptions
PRESET_JDS = {
    "Senior Full-Stack Python Engineer": """We are seeking a Senior Full-Stack Python Engineer with 4+ years of experience.
Key Requirements:
- Expert in Python, Django, FastAPI, and RESTful APIs
- Strong experience with React, TypeScript, HTML5, CSS3
- Hands-on experience with PostgreSQL, Redis, Docker, and AWS (EC2, S3)
- Familiarity with CI/CD pipelines, Git, Unit Testing (pytest), and Agile methodologies
- Bonus: Experience with AI/LLM integration (AutoGen, OpenAI, LangChain)""",
    
    "AI / Machine Learning Engineer": """Seeking an AI/ML Engineer to build intelligent agentic solutions.
Key Requirements:
- Proficiency in Python, PyTorch, TensorFlow, and scikit-learn
- Strong background in NLP, LLM fine-tuning, RAG, and prompt engineering
- Experience with multi-agent frameworks (AutoGen, LangChain, CrewAI)
- Experience deploying ML models using FastAPI, Docker, and Kubernetes
- Solid understanding of Data Structures, Algorithms, and Vector Databases (Pinecone, ChromaDB)""",

    "Data Scientist / Analyst": """Looking for a Data Scientist to analyze complex datasets and extract business insights.
Key Requirements:
- Proficient in Python, R, SQL, Pandas, NumPy, and Matplotlib/Seaborn
- Strong knowledge of Statistics, A/B Testing, Machine Learning regression & classification
- Experience with Tableau, PowerBI, or Streamlit dashboards
- Excellent problem-solving and technical communication skills""",
    
    "Custom Job Description": ""
}

# Sidebar settings
with st.sidebar:
    st.image("https://img.icons8.com/isometric-folders/100/user-folder.png", width=64)
    st.title("Recruitment Hub")
    st.caption("Powered by Microsoft AutoGen & SpaCy")
    
    st.divider()
    st.subheader("⚙️ Execution Engine")
    api_key_input = st.text_input("OpenAI API Key (Optional)", type="password", value=os.getenv("OPENAI_API_KEY", ""))
    if api_key_input:
        os.environ["OPENAI_API_KEY"] = api_key_input

    engine_mode = st.radio(
        "Screening Engine Mode",
        ["Hybrid (AutoGen + NLP)", "Fast Local NLP Engine"],
        help="Hybrid uses GPT-4o-mini when API key is provided, otherwise falls back to local SpaCy engine."
    )

    st.divider()
    st.subheader("📊 Database Quick Stats")
    df_db = get_all_candidates_df()
    total_candidates = len(df_db)
    hire_count = len(df_db[df_db['Screening Decision'] == 'HIRE']) if total_candidates > 0 else 0
    pass_count = len(df_db[df_db['Screening Decision'] == 'PASS']) if total_candidates > 0 else 0

    col_s1, col_s2 = st.columns(2)
    col_s1.metric("Total Processed", total_candidates)
    col_s2.metric("HIRE Ratio", f"{(hire_count/total_candidates*100):.0f}%" if total_candidates > 0 else "0%")

# App Title & Navigation
st.markdown('<div class="main-header">🤖 AI Multi-Agent Recruitment Agent</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Automated Resume Screening, Skill Gap Analysis & Smart Interview Question Generation</div>', unsafe_allow_html=True)

tab1, tab2, tab3, tab4 = st.tabs([
    "📄 Candidate Screener", 
    "🎯 Interview Question Studio", 
    "📊 Candidates Database", 
    "⚙️ Settings & Agent Logs"
])

# ---------------------------------------------------------
# TAB 1: CANDIDATE SCREENER
# ---------------------------------------------------------
with tab1:
    col_left, col_right = st.columns([1, 1], gap="large")

    with col_left:
        st.subheader("1. Job Description & Requirements")
        preset_choice = st.selectbox("Select Job Preset Template", list(PRESET_JDS.keys()))
        
        default_jd = PRESET_JDS[preset_choice]
        if not default_jd and os.path.exists("assets/job_description.txt"):
            default_jd = read_text_from_file("assets/job_description.txt")

        job_description = st.text_area(
            "Job Description Text",
            value=default_jd,
            height=260,
            placeholder="Paste the job description here..."
        )

        st.subheader("2. Upload Candidate Resume(s)")
        uploaded_files = st.file_uploader(
            "Upload Resume (PDF, DOCX, TXT)",
            type=["pdf", "docx", "txt"],
            accept_multiple_files=True
        )

        # Fallback sample resume option
        use_sample = False
        if not uploaded_files and os.path.exists("assets/CV-English.pdf"):
            use_sample = st.checkbox("Use sample resume (assets/CV-English.pdf)", value=True)

        screen_btn = st.button("🚀 Start Multi-Agent Screening", type="primary", use_container_width=True)

    with col_right:
        st.subheader("3. Evaluation & Agent Reasoning")

        if screen_btn:
            if not job_description.strip():
                st.error("Please provide a Job Description before screening.")
            elif not uploaded_files and not use_sample:
                st.error("Please upload at least one resume file or enable the sample resume option.")
            else:
                files_to_process = []
                if uploaded_files:
                    for uf in uploaded_files:
                        with tempfile.NamedTemporaryFile(delete=False, suffix=f"_{uf.name}") as tmp:
                            tmp.write(uf.getvalue())
                            files_to_process.append((uf.name, tmp.name))
                elif use_sample:
                    files_to_process.append(("CV-English.pdf", "assets/CV-English.pdf"))

                for original_name, file_path in files_to_process:
                    with st.spinner(f"Agents analyzing {original_name}..."):
                        resume_text = extract_resume_text(file_path)
                        metadata = extract_candidate_metadata(resume_text)
                        
                        cand_name = metadata.get("candidate_name", original_name)
                        email = metadata.get("email", "N/A")
                        phone = metadata.get("phone_number", "N/A")

                        match_eval = evaluate_candidate_match(resume_text, job_description)

                        # Generate interview questions for missing skills
                        missing_skills = match_eval["missing_keywords"]
                        questions = []
                        for i, sk in enumerate(missing_skills[:5], 1):
                            questions.append(f"Question {i}: Please elaborate on your experience with {sk}. What projects or challenges have you tackled using this skill?")
                        
                        if not questions:
                            questions = [
                                "Question 1: Walk us through your most complex software engineering project.",
                                "Question 2: How do you handle tight deadlines and shifting technical requirements?",
                                "Question 3: Describe your process for code review and ensuring software quality.",
                                "Question 4: What tools and methodologies do you use for debugging production issues?",
                                "Question 5: How do you stay updated with emerging tech in your domain?"
                            ]

                        q_text = "\n".join(questions)

                        # Save data
                        save_candidate_data(
                            candidate_name=cand_name,
                            email=email,
                            phone_number=phone,
                            matching_keywords=match_eval["matched_keywords"],
                            screening_result=match_eval["decision"],
                            match_score=str(match_eval["match_score"]),
                            missing_keywords=match_eval["missing_keywords"],
                            interview_questions=q_text
                        )

                        # Display results container
                        st.markdown("---")
                        st.markdown(f"### Results for **{cand_name}**")
                        
                        m_col1, m_col2, m_col3 = st.columns(3)
                        m_col1.metric("Match Fit Score", f"{match_eval['match_score']}%")
                        m_col2.metric("Matched Skills", len(match_eval['matched_keywords']))
                        m_col3.metric("Missing Gaps", len(match_eval['missing_keywords']))

                        if match_eval["decision"] == "HIRE":
                            st.markdown('<div class="badge-hire">DECISION: HIRE ✅</div>', unsafe_allow_html=True)
                        else:
                            st.markdown('<div class="badge-pass">DECISION: PASS ❌</div>', unsafe_allow_html=True)

                        st.markdown(f"**Email:** `{email}` | **Phone:** `{phone}`")
                        
                        st.markdown("#### Matched Skills")
                        if match_eval["matched_keywords"]:
                            chips_html = "".join([f'<span class="skill-chip">✓ {kw}</span>' for kw in match_eval["matched_keywords"]])
                            st.markdown(chips_html, unsafe_allow_html=True)
                        else:
                            st.caption("No specific matching keywords found.")

                        st.markdown("#### Identified Skill Gaps")
                        if match_eval["missing_keywords"]:
                            chips_missing_html = "".join([f'<span class="skill-chip-missing">✗ {kw}</span>' for kw in match_eval["missing_keywords"]])
                            st.markdown(chips_missing_html, unsafe_allow_html=True)
                        else:
                            st.caption("No major skill gaps identified!")

                        with st.expander("🔍 View Tailored Interview Questions"):
                            for q in questions:
                                st.write(f"- {q}")

                        with st.expander("📄 Extracted Resume Plain Text"):
                            st.text_area("Text Content", resume_text, height=180, key=f"txt_{original_name}")

        else:
            st.info("👈 Upload a resume and click **Start Multi-Agent Screening** to begin evaluation.")

# ---------------------------------------------------------
# TAB 2: INTERVIEW QUESTION STUDIO
# ---------------------------------------------------------
with tab2:
    st.subheader("🎯 Custom Interview Question & Rubric Generator")
    st.caption("Generate targeted interview questions based on candidate skill gaps or custom tech stacks.")

    col_q1, col_q2 = st.columns([1, 1])
    
    with col_q1:
        target_skills = st.text_input("Target Skills / Gaps to Assess (comma-separated)", "Kubernetes, System Design, Unit Testing, GraphQL")
        seniority_level = st.selectbox("Candidate Seniority Level", ["Junior / Entry Level", "Mid-Level", "Senior / Lead", "Principal / Architect"])
        question_type = st.multiselect("Question Focus Areas", ["Technical Deep Dive", "System Architecture", "Behavioral & Leadership", "Problem Solving"], default=["Technical Deep Dive", "System Architecture"])
        num_q = st.slider("Number of Questions", 3, 10, 5)
        
        gen_q_btn = st.button("Generate Question Suite", type="primary")

    with col_q2:
        if gen_q_btn:
            st.markdown(f"### Interview Suite ({seniority_level})")
            skills_list = [s.strip() for s in target_skills.split(",") if s.strip()]
            
            for idx in range(1, num_q + 1):
                sk = skills_list[(idx - 1) % len(skills_list)] if skills_list else "General Tech"
                st.markdown(f"#### Q{idx}: {sk} Assessment")
                st.write(f"**Question:** Explain how you design and implement `{sk}` in a scalable production environment. What edge cases or failures do you plan for?")
                st.info(f"💡 **Evaluation Rubric:** Strong candidates should mention real-world architectural tradeoffs, monitoring/alerting, performance optimization, and testing strategies for `{sk}`.")
                st.divider()

# ---------------------------------------------------------
# TAB 3: CANDIDATES DATABASE
# ---------------------------------------------------------
with tab3:
    st.subheader("📊 Saved Candidates Database")
    df_current = get_all_candidates_df()

    if not df_current.empty:
        col_db1, col_db2, col_db3 = st.columns([2, 1, 1])
        with col_db1:
            search_query = st.text_input("🔍 Search candidates by name or skill", "")
        with col_db2:
            filter_decision = st.selectbox("Filter Decision", ["All", "HIRE", "PASS"])
        with col_db3:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("🗑️ Clear Database", type="secondary"):
                clear_candidates_database()
                st.rerun()

        # Apply filters
        df_filtered = df_current.copy()
        if filter_decision != "All":
            df_filtered = df_filtered[df_filtered['Screening Decision'] == filter_decision]
        if search_query.strip():
            sq = search_query.lower()
            df_filtered = df_filtered[
                df_filtered['Name'].str.lower().str.contains(sq, na=False) |
                df_filtered['Matching Keywords'].str.lower().str.contains(sq, na=False) |
                df_filtered['Email'].str.lower().str.contains(sq, na=False)
            ]

        st.dataframe(df_filtered, use_container_width=True)

        # Download CSV option
        csv_data = df_filtered.to_csv(index=False).encode('utf-8')
        st.download_button(
            "📥 Export Selected Database to CSV",
            data=csv_data,
            file_name="candidate_recruitment_report.csv",
            mime="text/csv"
        )
    else:
        st.info("No candidates saved in database yet. Process resumes in Tab 1 to populate.")

# ---------------------------------------------------------
# TAB 4: SETTINGS & AGENT LOGS
# ---------------------------------------------------------
with tab4:
    st.subheader("⚙️ Agent System Architecture & Prompts")
    
    st.markdown("""
    The recruitment assistant operates using **Microsoft AutoGen** multi-agent orchestration.
    """)
    
    col_ag1, col_ag2, col_ag3 = st.columns(3)
    with col_ag1:
        st.markdown("### 1. Screening Agent")
        st.caption("Analyzes CV text against JD requirements and makes HIRE/PASS decision based on keyword matching and NLP analysis.")
    with col_ag2:
        st.markdown("### 2. Data Manager Agent")
        st.caption("Parses metadata (Name, Email, Phone) and persists structured evaluation records into candidate CSV database.")
    with col_ag3:
        st.markdown("### 3. Interview Agent")
        st.caption("Formulates custom technical and behavioral interview questions tailored to the candidate's specific missing skills.")

    st.divider()
    st.subheader("📁 Assets & Database Location")
    st.code(f"Database Path : {os.path.abspath('assets/candidates_database.csv')}\nJob Description: {os.path.abspath('assets/job_description.txt')}\nSample Resume  : {os.path.abspath('assets/CV-English.pdf')}")
