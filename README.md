# AI Recruitment Agent & Multi-Agent Screener 💼🤖

A multi-agent recruitment assistant leveraging **Microsoft AutoGen**, **SpaCy NLP**, and **Streamlit** to streamline hiring workflows. The system automates resume screening (PDF, DOCX, TXT), candidate data extraction, skill gap identification, candidate CSV database management, and targeted interview question generation.

---

## 🌟 Key Features

- **Automated Resume Screening**: Evaluates candidate resumes against job descriptions with matched vs. missing skills analysis and percentage fit scoring.
- **Multi-Format Parsing**: Full support for `.pdf`, `.docx`, and `.txt` candidate resume files.
- **Smart Candidate Data Extraction**: Extracts candidate Name, Email, and Phone Number automatically via Regex and NLP heuristics.
- **Targeted Interview Question Generator**: Formulates custom technical, behavioral, and situational questions tailored to candidate skill gaps with answer rubrics.
- **Interactive Web Dashboard**: Beautiful glassmorphism UI built with Streamlit featuring live evaluation, job description templates, and database management.
- **Candidate CSV Database**: Automatically logs all screening decisions, fit scores, and interview question guides to `assets/candidates_database.csv`.
- **Hybrid Multi-Agent & Local NLP Engine**: Works with OpenAI's `gpt-4o-mini` via AutoGen, with automatic offline SpaCy fallback if no API key is provided.

---

## 🏗️ Project Architecture

- **Screening Agent**: Evaluates resumes against job requirements and determines `HIRE` / `PASS` decision.
- **Data Manager Agent**: Extracts candidate metadata and persists structured records to CSV.
- **Interview Agent**: Generates tailored interview questions based on identified skill gaps.
- **User Proxy Agent**: Manages agent interactions and function execution.

---

## 🚀 Quick Start Guide

### 1. Install Dependencies
```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### 2. Configure Environment (Optional for AutoGen LLM Mode)
Create a `.env` file in the project root:
```env
OPENAI_API_KEY=your_openai_api_key
```
*(Note: If no key is set, the application operates in High-Accuracy Local NLP Mode using SpaCy).*

---

## 🖥️ Running the Application

### Option A: Interactive Web Dashboard UI (Recommended)
Launch the Streamlit web app:
```bash
streamlit run web_app.py
```
Open your browser at `http://localhost:8501` to use the Candidate Screener, Interview Studio, and Database Manager.

### Option B: Command Line Interface (CLI)
Run the automated CLI workflow:
```bash
python app.py
```

### Option C: Run Unit Tests
Verify all system modules and database operations:
```bash
python test_system.py
```

---

## 📁 Project Structure

```
├── app.py                      # Main CLI entry point
├── web_app.py                  # Interactive Streamlit Web App Dashboard
├── test_system.py              # Automated Unit Test Suite
├── requirements.txt            # Project dependencies
├── config/
│   ├── agent_config.py         # System prompts for AutoGen agents
│   ├── function_map.py         # AutoGen tool function registration
│   └── task_prompts.py         # Task prompt generators
├── tools/
│   ├── parser.py               # Resume text & metadata extractor (PDF, DOCX, TXT)
│   ├── keyword_matcher.py      # SpaCy lemmatization, skill matching & gap analysis
│   └── save_data.py            # CSV database CRUD operations
└── assets/
    ├── CV-English.pdf          # Sample resume file
    ├── job_description.txt     # Sample job description
    └── candidates_database.csv # Saved screening database
```

---

## 📜 License
MIT License. Built with [AutoGen](https://github.com/microsoft/autogen) & [SpaCy](https://spacy.io/).
