# app/src/jd_parser.py

from keybert import KeyBERT

# Load model once
kw_model = KeyBERT("all-MiniLM-L6-v2")


# ---------------- HELPERS ---------------- #

def normalize_phrase(phrase: str) -> list:
    """
    Normalize and split phrases into meaningful skills.
    """

    phrase = phrase.lower().strip()

    # 🔥 Known multi-word skills (important!)
    known_phrases = [
        "machine learning",
        "deep learning",
        "natural language processing",
        "semantic similarity",
        "scikit learn",
        "feature engineering",
        "model evaluation"
    ]

    normalized = []

    # Check if phrase contains known skills
    for kp in known_phrases:
        if kp in phrase:
            normalized.append(kp.replace("scikit learn", "scikit-learn"))
            phrase = phrase.replace(kp, "")

    # Split remaining words
    words = phrase.split()

    for word in words:
        if len(word) > 2:
            normalized.append(word)

    return normalized


def is_valid_token(token: str) -> bool:

    junk_words = {
        "experience", "responsibilities", "required", "looking",
        "candidate", "work", "team", "role", "build", "develop",
        "applications", "using", "based", "perform", "text",
        "engineer", "skills", "data", "feature", "features",
        "deploy", "interfaces", "preprocessing", "dashboards",
        "model", "evaluation"
    }

    if token in junk_words:
        return False

    if len(token) < 3:
        return False

    return True


# ---------------- MAIN FUNCTION ---------------- #

def extract_jd_keywords(job_description: str, top_n: int = 15):

    # 🔹 1. Extract Required Skills section
    required_text = extract_required_section(job_description)

    skills = set()

    # 🔹 2. Extract directly from required section (HIGH PRIORITY)
    if required_text:
        words = required_text.replace("\n", " ").split()

        for word in words:
            word = word.strip().lower()

            if is_valid_token(word):
                skills.add(word)

    # 🔹 3. Use KeyBERT on full JD
    keywords = kw_model.extract_keywords(
        job_description,
        keyphrase_ngram_range=(1, 3),
        stop_words="english",
        top_n=top_n,
        use_mmr=True,
        diversity=0.7
    )

    for kw, score in keywords:
        parts = normalize_phrase(kw)

        for part in parts:
            if is_valid_token(part):
                skills.add(part)

    return remove_redundant_tokens(list(skills))



# ----------------- HELPER FUNCTION ---------------- #
def extract_required_section(text: str) -> str:
    """
    Extracts 'Required Skills' section from JD if present.
    """

    text_lower = text.lower()

    if "required skills" not in text_lower:
        return ""

    parts = text_lower.split("required skills")

    if len(parts) < 2:
        return ""

    section = parts[1]

    # stop at next section if exists
    stop_words = ["responsibilities", "qualification", "about"]

    for stop in stop_words:
        if stop in section:
            section = section.split(stop)[0]

    return section

def remove_redundant_tokens(skills):
    """
    Remove smaller tokens if part of a larger phrase.
    """

    final = []

    for skill in skills:
        if not any(
            skill != other and skill in other
            for other in skills
        ):
            final.append(skill)

    return final