import os
import pdfplumber
from docx import Document
from src.resume_splitter import split_resumes, extract_name

# ---------------- PDF ---------------- #

def extract_text_from_pdf(file_path):
    text = ""

    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                content = page.extract_text()

                if content:
                    text += content + "\n"

    except Exception as e:
        print(f"Error reading PDF: {e}")

    return text


# ---------------- DOCX ---------------- #

def extract_text_from_docx(file_path):
    text = ""

    try:
        doc = Document(file_path)

        for para in doc.paragraphs:
            text += para.text + "\n"

    except Exception as e:
        print(f"Error reading DOCX: {e}")

    return text


# ---------------- MAIN ROUTER ---------------- #

def extract_text(file_path):

    if file_path.endswith(".pdf"):
        return extract_text_from_pdf(file_path)

    elif file_path.endswith(".docx"):
        return extract_text_from_docx(file_path)

    elif file_path.endswith(".txt"):
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()

    else:
        print(f"Unsupported file: {file_path}")
        return ""


# ---------------- LOADERS ---------------- #

def load_all_resumes(folder_path):
    resumes = {}

    counter = 1

    for file_name in os.listdir(folder_path):

        file_path = os.path.join(folder_path, file_name)

        text = extract_text(file_path)

        if not text.strip():
            continue

        #  split resumes if multiple exist
        chunks = split_resumes(text)

        for chunk in chunks:
            name = extract_name(chunk)
            resumes[f"{name}_{counter}"] = chunk
            counter += 1

    return resumes


def load_job_description(file_path):
    return extract_text(file_path)