# Resume Screening

A Python and Streamlit app for comparing PDF and DOCX resumes against a job description. It ranks candidates by text similarity and detected skill overlap, shows what contributed to each score, and exports results as a CSV.

## Screenshots

### Screening setup

Load the sample Data Analyst job description and add PDF or DOCX resumes to the batch.

<img src="screenshots/01-screening-setup.png" alt="Screening setup" width="420">

### Results overview

The dashboard summarizes 73 screened resumes and shows the top match at 59.38%.

<img src="screenshots/02-results-overview.png" alt="Results overview" width="420">

### Score breakdown

Compare text similarity, skill match percentages, and matched skills across resumes.

<img src="screenshots/03-score-breakdown.png" alt="Score breakdown" width="420">

### Potential skill gaps and export

Review skills the app did not detect in each resume and download the rankings as a CSV.

<img src="screenshots/04-skill-gaps-and-export.png" alt="Potential skill gaps and export" width="420">

### Candidate details

Expand a candidate to view extracted contact details, matched skills, potential gaps, and resume text.

<img src="screenshots/05-candidate-details.png" alt="Candidate details" width="420">

### Scoring method

The scoring panel explains the 60% text similarity and 40% skill match weights.

<img src="screenshots/06-scoring-method.png" alt="Scoring method" width="420">

## Run locally

Open the extracted `AI_Resume_Screening` folder in VS Code. Use Python 3.11 or newer and run the commands in the VS Code terminal from that folder.

### macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

### Windows PowerShell

```powershell
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

Streamlit prints the local URL in the terminal, typically `http://localhost:8501`.

## Screen resumes

1. Paste a job description or select **Load sample job description** to try the Data Analyst example.
2. Upload one or more DOCX files or PDFs with selectable text, then select **Screen resumes**.
3. Review the ranking and expand a candidate to see the detected contact details, skills, and extracted resume text.
4. Select **Download rankings as CSV** to export the results, including any contact details extracted from the resumes.

## Scoring

- **Text similarity (60%)** uses TF-IDF and cosine similarity.
- **Skill match (40%)** measures the share of recognized job skills found in the resume.
- When the job description contains no skills in the keyword list, the final score uses text similarity alone and the skill score is blank.

Edit `SKILL_KEYWORDS` in `resume_utils.py` to cover additional roles. Keyword detection may miss synonyms and context, and image-only scans need OCR before screening. Review the original resumes and assess candidates against validated, job-relevant criteria.
