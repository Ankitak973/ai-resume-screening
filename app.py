from pathlib import Path

import pandas as pd
import streamlit as st

from resume_utils import (
    calculate_match,
    extract_email,
    extract_phone,
    extract_skills,
    extract_text,
)

st.set_page_config(page_title="Resume Screening", page_icon="📄", layout="wide")


def load_sample_description():
    sample_file = Path(__file__).with_name("sample_job_description.txt")
    st.session_state.job_description = sample_file.read_text(encoding="utf-8")


st.markdown(
    """
    <style>
    .block-container { max-width: 72rem; padding-top: 4.75rem; padding-bottom: 3rem; }
    .screening-hero {
        background: linear-gradient(112deg, #17264a 0%, #263d76 68%, #3b4da0 100%);
        border-radius: 18px;
        padding: clamp(1.5rem, 4vw, 2.8rem);
        margin-bottom: 1.25rem;
    }
    .screening-hero h1 {
        color: #fff;
        font-size: clamp(2rem, 5vw, 3.15rem);
        line-height: 1.1;
        font-weight: 750;
        letter-spacing: -0.045em;
        padding: 0;
        margin: 0 0 .65rem;
    }
    .screening-hero p { color: #e0e8ff; margin: 0; max-width: 37rem; }
    [data-testid="stForm"] {
        background-color: #fff;
        border: 1px solid #dce3f0;
        border-radius: 14px;
        padding: 1.25rem;
    }
    [data-testid="stForm"] textarea,
    [data-testid="stFileUploaderDropzone"] { background-color: #f1f4fb; }
    [data-testid="stMetric"] {
        background: #fff;
        border: 1px solid #dce3f0;
        border-radius: 12px;
        padding: .85rem 1rem;
    }
    [data-testid="stMetricValue"] { font-size: 1.6rem; font-weight: 700; }
    [data-testid="stExpander"] [data-testid="stText"] {
        white-space: pre-wrap;
        overflow-wrap: anywhere;
    }
    </style>
    <section class="screening-hero">
        <h1>Resume Screening</h1>
        <p>Compare resumes against a job description, review the matches, and export the rankings.</p>
    </section>
    """,
    unsafe_allow_html=True,
)

screener_heading, sample_action = st.columns([3, 1], vertical_alignment="center")
with screener_heading:
    st.subheader("New screening")
with sample_action:
    st.button(
        "Load sample job description",
        on_click=load_sample_description,
        width="stretch",
    )

with st.form("screening"):
    description_col, resumes_col = st.columns([3, 2])
    with description_col:
        job_description = st.text_area(
            "Job description",
            key="job_description",
            height=210,
            placeholder="Paste the role, responsibilities, and required skills.",
        )
    with resumes_col:
        uploaded_files = st.file_uploader(
            "Resumes",
            type=["pdf", "docx"],
            accept_multiple_files=True,
        )
        st.caption("Use DOCX files or PDFs with selectable text.")
    submitted = st.form_submit_button("Screen resumes", type="primary")

if submitted:
    st.session_state.pop("screening_results", None)
    if not job_description.strip():
        st.error("Enter a job description to start screening.")
    elif not uploaded_files:
        st.error("Upload at least one resume to start screening.")
    else:
        job_skills = set(extract_skills(job_description))
        results = []
        errors = []
        progress = st.progress(0, text="Screening resumes")
        for index, uploaded_file in enumerate(uploaded_files, start=1):
            try:
                resume_text = extract_text(uploaded_file)
                if not resume_text.strip():
                    raise ValueError("No selectable text found. Try a text-based PDF or DOCX.")

                resume_skills = set(extract_skills(resume_text))
                score = calculate_match(job_description, resume_text, job_skills, resume_skills)
                results.append(
                    {
                        "Candidate": Path(uploaded_file.name).stem,
                        "Email": extract_email(resume_text) or "Not found",
                        "Phone": extract_phone(resume_text) or "Not found",
                        "Match score (%)": score["final_score"],
                        "Text similarity (%)": score["text_similarity"],
                        "Skill match (%)": score["skill_match"],
                        "Matched skills": ", ".join(sorted(job_skills & resume_skills)),
                        "Potential skill gaps": ", ".join(sorted(job_skills - resume_skills)),
                        "Resume text": resume_text,
                    }
                )
            except Exception as exc:
                errors.append(f"{uploaded_file.name}: {exc}")
            progress.progress(index / len(uploaded_files), text="Screening resumes")

        progress.empty()
        results.sort(key=lambda row: row["Match score (%)"], reverse=True)
        st.session_state.screening_results = {"rows": results, "errors": errors, "skills": job_skills}

if "screening_results" in st.session_state:
    screening = st.session_state.screening_results
    results = screening["rows"]
    st.divider()
    st.subheader("Screening results")

    for error in screening["errors"]:
        st.warning(error)
    if not results:
        st.info("No resumes could be screened in this run.")
    else:
        top = results[0]
        screened_metric, top_metric, score_metric = st.columns(3)
        screened_metric.metric("Resumes screened", len(results))
        top_metric.metric("Top match", top["Candidate"])
        score_metric.metric("Top match score", f'{top["Match score (%)"]:.2f}%')

        if screening["skills"]:
            st.caption(f'Detected job skills · {", ".join(sorted(screening["skills"]))}')
        else:
            st.info("No skills from the keyword list were detected. Scores use text similarity only.")

        report = pd.DataFrame(results).drop(columns="Resume text")
        report.insert(0, "Rank", range(1, len(report) + 1))
        st.dataframe(
            report,
            column_order=[
                "Rank", "Candidate", "Match score (%)", "Text similarity (%)",
                "Skill match (%)", "Matched skills", "Potential skill gaps",
            ],
            column_config={
                "Match score (%)": st.column_config.ProgressColumn(
                    "Match score", min_value=0, max_value=100, format="%.2f%%"
                ),
                "Text similarity (%)": st.column_config.NumberColumn(
                    "Text similarity", format="%.2f%%"
                ),
                "Skill match (%)": st.column_config.NumberColumn("Skill match", format="%.2f%%"),
            },
            hide_index=True,
            width="stretch",
        )
        st.download_button(
            "Download rankings as CSV",
            data=report.to_csv(index=False).encode("utf-8-sig"),
            file_name="candidate_screening_results.csv",
            mime="text/csv",
        )

        st.subheader("Candidate details")
        for rank, row in enumerate(results, start=1):
            with st.expander(f'{rank}. {row["Candidate"]} · {row["Match score (%)"]:.2f}%'):
                contact, skills = st.columns(2)
                with contact:
                    st.markdown("**Contact**")
                    st.text(row["Email"])
                    st.text(row["Phone"])
                with skills:
                    st.markdown("**Matched skills**")
                    st.text(row["Matched skills"] or "None detected")
                    st.markdown("**Potential skill gaps**")
                    st.text(row["Potential skill gaps"] or "None detected")
                st.markdown("**Extracted resume text**")
                st.container(height=180).text(row["Resume text"])

with st.expander("How scoring works"):
    st.markdown(
        """
        - **Text similarity (60%)** uses TF-IDF and cosine similarity.
        - **Skill match (40%)** measures the share of detected job skills found in the resume.
        - When the job description has no recognized skills, the score uses text similarity only.
        """
    )
    st.caption("Use the score as a review aid and assess candidates against job-relevant criteria.")
