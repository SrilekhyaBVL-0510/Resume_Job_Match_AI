import re


def split_resumes(text):
    """
    Splits a large text into multiple resumes using email patterns.
    """

    # email regex (very reliable boundary)
    email_pattern = r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+"

    matches = list(re.finditer(email_pattern, text))

    # if no emails found → return full text
    if len(matches) <= 1:
        return [text]

    resumes = []

    for i in range(len(matches)):
        start = matches[i].start()

        if i + 1 < len(matches):
            end = matches[i + 1].start()
        else:
            end = len(text)

        chunk = text[start:end].strip()

        if len(chunk) > 200:  # avoid noise
            resumes.append(chunk)

    return resumes
import re

def extract_name(text):
    """
    Extract probable candidate name from resume chunk.
    """

    lines = text.strip().split("\n")

    for line in lines[:5]:  # only check top lines
        line = line.strip()

        # simple heuristic:
        if len(line.split()) >= 2 and len(line) < 40:
            if not any(char.isdigit() for char in line):
                return line

    return "Unknown Candidate"