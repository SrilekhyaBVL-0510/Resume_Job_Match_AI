# app/src/matcher.py

from sklearn.metrics.pairwise import cosine_similarity
from src.embedder import get_embedding
from src.jd_parser import extract_jd_keywords
from src.section_parser import extract_sections
from src.scorer import get_match_label


# ---------------- SIMILARITY ---------------- #

def calculate_similarity(text1: str, text2: str) -> float:
    """
    Compute cosine similarity between two texts using embeddings.
    Returns percentage (0–100).
    """

    if not text1 or not text2:
        return 0.0

    emb1 = get_embedding(text1)
    emb2 = get_embedding(text2)

    score = cosine_similarity([emb1], [emb2])[0][0]

    return float(score) * 100


# ---------------- KEYWORD MATCHING ---------------- #

def keyword_match(resume_text, jd_keywords):

    resume_text = resume_text.lower()

    matched = []
    missing = []

    for kw in jd_keywords:

        # 🔥 strict phrase match first
        if kw in resume_text:
            matched.append(kw)
        else:
            missing.append(kw)

    return matched, missing

# ---------------- MAIN RANKING ---------------- #

def rank_resumes(job_description: str, resumes_dict: dict):
    """
    Rank resumes against job description using:
    - Semantic similarity
    - Section-based scoring
    - Keyword matching (KeyBERT)
    """

    results = []

    # 🔥 Extract dynamic keywords using KeyBERT
    jd_keywords = extract_jd_keywords(job_description)

    for resume_name, resume_text in resumes_dict.items():

        # 🔹 Extract sections
        sections = extract_sections(resume_text)

        skills_text = sections.get("skills", "")
        experience_text = sections.get("experience", "")

        # 🔹 Section-wise similarity
        overall_score = calculate_similarity(job_description, resume_text)
        skill_score = calculate_similarity(job_description, skills_text) if skills_text else 0.0
        exp_score = calculate_similarity(job_description, experience_text) if experience_text else 0.0

        # 🔹 Keyword matching
        matched_keywords, missing_keywords = keyword_match(resume_text, jd_keywords)

        # 🔹 Weighted scoring
        kw_score = keyword_score(matched_keywords, len(jd_keywords), resume_text)

        final_score = (
            0.4 * overall_score +
            0.15 * skill_score +
            0.15 * exp_score +
            0.3 * kw_score
        )
        # final calibration boost
        if final_score > 70:
            final_score += 8

        elif final_score > 60:
            final_score += 5

        final_score = min(final_score, 100)

        # 🔹 Store result
        results.append({
            "resume_name": resume_name,
            "match_score": round(final_score, 2),
            "label": get_match_label(final_score),
            "matched_skills": matched_keywords,
            "missing_skills": missing_keywords
        })

    # 🔹 Sort by score
    results.sort(key=lambda x: x["match_score"], reverse=True)

    # 🔹 Add rank
    for idx, result in enumerate(results, start=1):
        result["rank"] = idx

    return results

#------------KEYWORD SCORING-----------------#
def keyword_score(matched, total, resume_text):

    if total == 0:
        return 0

    base = len(matched) / total

    # 🔹 partial credit for related terms
    related_terms = ["analysis", "statistics", "analytics"]

    bonus = 0
    for term in related_terms:
        if term in resume_text:
            bonus += 0.03

    score = base + bonus

    # 🔥 BOOST strong matches (VERY IMPORTANT)
    if base > 0.75:
        score += 0.15

    elif base > 0.6:
        score += 0.08

    return min(score * 100, 100)