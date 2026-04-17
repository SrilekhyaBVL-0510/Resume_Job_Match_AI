import re


import re

def clean_text(text):
    # lowercase
    text = text.lower()

    # 🔥 keep newlines intact
    text = re.sub(r"[^a-z0-9\n\s]", " ", text)

    # normalize spaces BUT preserve line breaks
    text = re.sub(r"[ ]+", " ", text)  # only spaces, not \n

    return text.strip()


def preprocess_resumes(resumes_dict):
    cleaned_resumes = {}

    for name,text in resumes_dict.items():
        cleaned_resumes[name] = clean_text(text)

    return cleaned_resumes

def preprocess_job_description(jd_text):
    return clean_text(jd_text)
