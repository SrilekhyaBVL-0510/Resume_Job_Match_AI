import streamlit as st
import os
import tempfile
import importlib
import pandas as pd

# 🔥 reload to avoid caching issues
import src.jd_parser
importlib.reload(src.jd_parser)

from src.extract_Text import load_all_resumes, load_job_description
from src.preprocess import preprocess_resumes, preprocess_job_description
from src.matcher import rank_resumes
from src.scorer import get_progress_value, generate_insight
from src.jd_parser import extract_jd_keywords


# ---------------- UI CONFIG ---------------- #

st.set_page_config(
    page_title="AI Resume Matcher",
    page_icon="📄",
    layout="wide"
)

st.title("📄 AI Resume Screening System")
st.markdown("Smart resume matching using NLP + AI 🚀")


# ---------------- SIDEBAR ---------------- #

st.sidebar.header("Upload Files")

uploaded_resumes = st.sidebar.file_uploader(
    "Upload Resumes",
    type=["pdf", "docx", "txt"],
    accept_multiple_files=True
)

uploaded_jd = st.sidebar.file_uploader(
    "Upload Job Description",
    type=["pdf", "docx", "txt"]
)


# ---------------- MAIN PROCESS ---------------- #

if st.sidebar.button("🔍 Analyze"):

    if not uploaded_resumes or not uploaded_jd:
        st.warning("Please upload both resumes and job description.")
        st.stop()

    with tempfile.TemporaryDirectory() as temp_dir:

        resume_folder = os.path.join(temp_dir, "resumes")
        os.makedirs(resume_folder, exist_ok=True)

        # Save resumes
        for file in uploaded_resumes:
            path = os.path.join(resume_folder, file.name)
            with open(path, "wb") as f:
                f.write(file.getbuffer())

        # Save JD
        jd_path = os.path.join(temp_dir, uploaded_jd.name)
        with open(jd_path, "wb") as f:
            f.write(uploaded_jd.getbuffer())

        # ---------------- PIPELINE ---------------- #

        resumes = load_all_resumes(resume_folder)
        job_description = load_job_description(jd_path)

        cleaned_resumes = preprocess_resumes(resumes)
        cleaned_jd = preprocess_job_description(job_description)

        # 🔍 Keywords (debug / transparency)
        jd_keywords = extract_jd_keywords(job_description)

        st.subheader("🧠 Extracted JD Keywords")
        st.write(jd_keywords)

        # Ranking
        results = rank_resumes(cleaned_jd, cleaned_resumes)

        # ---------------- TABLE VIEW ---------------- #

        table_data = []

        for r in results:
            table_data.append({
                "Candidate": r["resume_name"],
                "Score (%)": r["match_score"],
                "Rank": r["rank"]
            })

        df = pd.DataFrame(table_data).sort_values(
            by="Score (%)", ascending=False
        )

        st.subheader("🏆 Candidate Ranking")
        st.dataframe(df, use_container_width=True)

        # ---------------- TOP CANDIDATE ---------------- #

        if not df.empty:
            top = df.iloc[0]

            st.success(
                f"🎯 Top Candidate: {top['Candidate']} "
                f"({top['Score (%)']}%)"
            )

        # ---------------- DETAILED VIEW ---------------- #

        st.subheader("📊 Detailed Candidate Analysis")

        for r in results:

            with st.container():

                st.markdown(f"## 📄 {r['resume_name']}")

                col1, col2, col3 = st.columns(3)

                col1.metric("Rank", r["rank"])
                col2.metric("Match Score", f"{r['match_score']}%")
                col3.markdown(r["label"])

                # Progress bar (safe float)
                st.progress(get_progress_value(r["match_score"]))

                # Insight
                st.info(
                    generate_insight(
                        r["match_score"],
                        r["missing_skills"]
                    )
                )

                # Matched Skills
                st.markdown("### ✅ Matched Skills")
                if r["matched_skills"]:
                    st.write(", ".join(r["matched_skills"]))
                else:
                    st.write("None")

                # Missing Skills
                st.markdown("### ❌ Missing Skills")
                if r["missing_skills"]:
                    st.write(", ".join(r["missing_skills"]))
                else:
                    st.write("None")

                st.divider()