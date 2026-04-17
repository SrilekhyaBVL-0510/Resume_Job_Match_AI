import re

SECTION_HEADERS = ["skills", "projects", "experience", "education"]


def extract_sections(text):
    sections = {
        "skills": "",
        "experience": "",
        "projects": "",
        "education": ""
    }

    current_section = None

    lines = text.split("\n")

    for line in lines:
        line = line.strip().lower()

        # detect section header
        for header in SECTION_HEADERS:
            if header in line:
                current_section = header
                break

        # append content
        if current_section and line:
            sections[current_section] += " " + line

    return sections