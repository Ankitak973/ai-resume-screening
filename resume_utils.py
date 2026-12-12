import re
from io import BytesIO
from pypdf import PdfReader
from docx import Document
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Extend this list based on the roles you want to screen.
SKILL_KEYWORDS = [
    "python", "java", "c++", "c", "sql", "mysql", "postgresql",
    "pandas", "numpy", "scikit-learn", "machine learning", "deep learning",
    "natural language processing", "nlp", "tensorflow", "keras", "pytorch",
    "data analysis", "data visualization", "power bi", "tableau", "excel",
    "statistics", "matplotlib", "seaborn", "plotly", "data cleaning",
    "feature engineering", "regression", "classification", "clustering",
    "random forest", "xgboost", "opencv", "computer vision",
    "html", "css", "javascript", "node.js", "react", "flask", "django",
    "fastapi", "streamlit", "git", "github", "aws", "azure", "docker",
    "communication", "problem solving", "project management"
]

def extract_text(uploaded_file):
    """Extract text from a Streamlit PDF or DOCX upload."""
    file_bytes = uploaded_file.getvalue()
    filename = uploaded_file.name.lower()

    if filename.endswith(".pdf"):
        reader = PdfReader(BytesIO(file_bytes))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n\n".join(pages).strip()

    if filename.endswith(".docx"):
        document = Document(BytesIO(file_bytes))
        paragraphs = [p.text for p in document.paragraphs]
        table_text = []
        for table in document.tables:
            for row in table.rows:
                table_text.append(" ".join(cell.text for cell in row.cells))
        return "\n".join(paragraphs + table_text).strip()

    raise ValueError("Unsupported file type. Upload a PDF or DOCX.")

def clean_text(text):
    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    return text.strip()

def extract_skills(text):
    """Find known skills using whole-word/phrase matching."""
    text = clean_text(text)
    found = []
    for skill in SKILL_KEYWORDS:
        pattern = r"(?<![\w+#])(?<!\w\.)" + re.escape(skill) + r"(?![\w+#]|\.\w)"
        if re.search(pattern, text):
            found.append(skill)
    return sorted(found)

def calculate_match(job_description, resume_text, job_skills=None, resume_skills=None):
    """Combine TF-IDF similarity and skill overlap into a transparent ranking score."""
    job = clean_text(job_description)
    resume = clean_text(resume_text)

    try:
        vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        matrix = vectorizer.fit_transform([job, resume])
        similarity = float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0])
    except ValueError:
        similarity = 0.0

    if job_skills is None:
        job_skills = extract_skills(job)
    if resume_skills is None:
        resume_skills = extract_skills(resume)

    if job_skills:
        job_skills = set(job_skills)
        skill_score = len(job_skills.intersection(resume_skills)) / len(job_skills)
        final_score = 0.60 * similarity + 0.40 * skill_score
    else:
        skill_score = None
        final_score = similarity

    return {
        "final_score": round(final_score * 100, 2),
        "text_similarity": round(similarity * 100, 2),
        "skill_match": None if skill_score is None else round(skill_score * 100, 2),
    }

def extract_email(text):
    match = re.search(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b", text)
    return match.group(0) if match else None

def extract_phone(text):
    # General international/India-friendly pattern; verify extracted numbers manually.
    candidates = re.findall(r"(?<!\w)(?:\+?\d[\d\s().-]{7,}\d)(?!\w)", text)
    for candidate in candidates:
        digits = re.sub(r"\D", "", candidate)
        if 10 <= len(digits) <= 13:
            return candidate.strip()
    return None
