from src.extract_Text import load_all_resumes, load_job_description
from src.preprocess import preprocess_resumes, preprocess_job_description
from src.matcher import rank_resumes
from src.utils import print_ranked_results, get_top_resume

resume_folder = "app/data/resumes"
jd_path = "app/data/job_descriptions/ml_engineer_jd.txt"

# Load raw data
resumes = load_all_resumes(resume_folder)
job_description = load_job_description(jd_path)

# Clean data
cleaned_resumes = preprocess_resumes(resumes)
cleaned_jd = preprocess_job_description(job_description)

# Rank resumes
ranked_results = rank_resumes(cleaned_jd, cleaned_resumes)

# Print formatted output
print_ranked_results(ranked_results)

# Show best resume
top_resume = get_top_resume(ranked_results)

if top_resume:
    print("\n🏆 Best Matching Resume:")
    print(f"{top_resume['resume_name']} with {top_resume['match_score']}% match")