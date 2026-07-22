import re

# Load SpaCy model safely with fallback
nlp = None
try:
    import spacy
    try:
        nlp = spacy.load("en_core_web_sm")
    except Exception:
        # If model is not downloaded yet, handle gracefully
        nlp = None
except ImportError:
    nlp = None

def preprocess_text(text: str) -> str:
    """Tokenize, remove stopwords, and lemmatize text using SpaCy or basic fallback."""
    if not text:
        return ""
    if nlp is not None:
        try:
            doc = nlp(text.lower())
            clean_tokens = [token.lemma_ for token in doc if not token.is_stop and token.is_alpha]
            return " ".join(clean_tokens).lower()
        except Exception:
            pass

    # Simple fallback clean tokens
    words = re.findall(r'\b[a-zA-Z]+\b', text.lower())
    stopwords = {"and", "the", "in", "to", "of", "for", "with", "on", "at", "by", "from", "an", "is", "are", "a", "or", "as", "be"}
    clean_tokens = [w for w in words if w not in stopwords]
    return " ".join(clean_tokens)

def extract_keywords_from_job_description(jd_text: str) -> list[str]:
    """Extract key technical and domain keywords from a job description."""
    if not jd_text:
        return []

    # Common software/job keywords list to supplement regex
    common_skills = [
        "python", "java", "javascript", "typescript", "c++", "c#", "go", "rust", "ruby", "php", "html", "css", "sql",
        "react", "angular", "vue", "next.js", "node.js", "express", "django", "flask", "fastapi", "spring", "bootstrap",
        "aws", "azure", "gcp", "docker", "kubernetes", "git", "ci/cd", "jenkins", "terraform", "linux", "agile", "scrum",
        "rest api", "graphql", "microservices", "mongodb", "postgresql", "mysql", "redis", "elasticsearch",
        "machine learning", "deep learning", "ai", "nlp", "autogen", "langchain", "openai", "pandas", "numpy", "scikit-learn",
        "tensorflow", "pytorch", "unit testing", "pytest", "jira", "communication", "leadership", "problem solving"
    ]
    
    jd_lower = jd_text.lower()
    found_keywords = set()
    
    for skill in common_skills:
        if re.search(r'\b' + re.escape(skill) + r'\b', jd_lower):
            found_keywords.add(skill.capitalize() if len(skill) <= 4 else skill.title())

    # Extract capitalized technical words/nouns if any
    words = re.findall(r'\b[A-Z][a-zA-Z0-9+#\.]*\b', jd_text)
    for w in words:
        if len(w) > 2 and w.lower() not in {"job", "role", "description", "company", "team", "work", "experience", "years", "required", "skills", "must", "have"}:
            found_keywords.add(w)

    return sorted(list(found_keywords))

def match_keywords(resume_text: str, keywords: list[str]) -> tuple[list[str], str]:
    """Legacy function signature for AutoGen backward compatibility.
    
    Returns:
        tuple containing (matched_keywords, decision)
    """
    results = evaluate_candidate_match(resume_text, keywords)
    return results["matched_keywords"], results["decision"]

def evaluate_candidate_match(resume_text: str, keywords_or_jd) -> dict:
    """Comprehensive skill matching and fit score evaluation."""
    if isinstance(keywords_or_jd, str):
        # Extract keywords if raw JD string was passed
        keywords = extract_keywords_from_job_description(keywords_or_jd)
        if not keywords:
            # Fallback split words
            keywords = [k.strip() for k in re.findall(r'\b[a-zA-Z0-9+#\.]+\b', keywords_or_jd) if len(k) > 3][:15]
    else:
        keywords = list(keywords_or_jd)

    processed_resume = preprocess_text(resume_text)

    matched_keywords = []
    missing_keywords = []

    for kw in keywords:
        kw_clean = preprocess_text(kw)
        if not kw_clean:
            kw_clean = kw.lower()

        # Check if keyword or clean version appears in resume
        if kw.lower() in resume_text.lower() or (kw_clean and kw_clean in processed_resume):
            matched_keywords.append(kw)
        else:
            missing_keywords.append(kw)

    total_keywords = len(keywords)
    match_score = (len(matched_keywords) / total_keywords * 100.0) if total_keywords > 0 else 0.0

    # Decision threshold (e.g. >= 40% match or at least 3 keywords matched)
    if match_score >= 40.0 or len(matched_keywords) >= 3:
        decision = "HIRE"
        decision_text = f"The candidate passed the screening with a {match_score:.1f}% match score ({len(matched_keywords)}/{total_keywords} skills matched)."
    else:
        decision = "PASS"
        decision_text = f"The candidate failed the initial screening with a {match_score:.1f}% match score ({len(matched_keywords)}/{total_keywords} skills matched)."

    return {
        "match_score": round(match_score, 1),
        "matched_keywords": matched_keywords,
        "missing_keywords": missing_keywords,
        "total_keywords": total_keywords,
        "decision": decision,
        "decision_text": decision_text
    }

if __name__ == "__main__":
    resume = "Experienced Python Software Engineer proficient in Django, FastAPI, PostgreSQL, Git, Docker, and AWS."
    jd = "Seeking a Senior Python Developer with experience in Django, FastAPI, AWS, Docker, Kubernetes, and React."
    eval_res = evaluate_candidate_match(resume, jd)
    print("Match Evaluation:", eval_res)
