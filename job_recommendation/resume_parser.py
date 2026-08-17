"""
Resume Parser
=============

General-purpose resume analysis module for the AI Job Recommendation System.

Pipeline:

PDF Resume
    ↓
Text Extraction
    ↓
Text Cleaning
    ↓
Section Detection
    ↓
Information Extraction
    ├── Skills
    ├── Experience
    ├── Education
    ├── Job Roles
    └── Important Keywords
    ↓
Structured Resume Data

This module does NOT decide which jobs match the candidate.
Job matching is handled separately by job_matcher.py.
"""

import re
from collections import Counter

from PyPDF2 import PdfReader

# spaCy is optional for the parser's basic functionality.
# The parser can still extract information if the model is unavailable.
try:
    import spacy

    try:
        nlp = spacy.load("en_core_web_sm")
    except Exception:
        nlp = None

except ImportError:
    spacy = None
    nlp = None


# =========================================================
# COMMON SKILLS
# =========================================================

KNOWN_SKILLS = {
    # Programming
    "python",
    "java",
    "c",
    "c++",
    "c#",
    "javascript",
    "typescript",
    "php",
    "ruby",
    "kotlin",
    "swift",
    "r",

    # Web
    "html",
    "css",
    "bootstrap",
    "react",
    "angular",
    "vue",
    "node.js",
    "express.js",
    "next.js",

    # Backend / Frameworks
    "flask",
    "django",
    "fastapi",
    "spring boot",
    "spring",
    "asp.net",
    ".net",

    # Databases
    "sql",
    "mysql",
    "postgresql",
    "mongodb",
    "oracle",
    "sqlite",
    "redis",

    # Data / AI / ML
    "numpy",
    "pandas",
    "matplotlib",
    "seaborn",
    "scikit-learn",
    "machine learning",
    "deep learning",
    "artificial intelligence",
    "natural language processing",
    "nlp",
    "computer vision",
    "tensorflow",
    "pytorch",
    "keras",
    "opencv",
    "spacy",
    "data science",
    "data analysis",
    "data analytics",
    "data visualization",
    "statistics",

    # BI / Office
    "power bi",
    "tableau",
    "excel",
    "ms excel",
    "powerpoint",
    "microsoft office",
    "word",

    # Engineering / Data Engineering
    "data engineering",
    "etl",
    "apache spark",
    "hadoop",
    "kafka",

    # Cloud / DevOps
    "aws",
    "azure",
    "gcp",
    "google cloud",
    "cloud computing",
    "docker",
    "kubernetes",
    "linux",
    "git",
    "github",
    "gitlab",
    "jenkins",
    "ci/cd",

    # APIs / Software
    "rest api",
    "restful api",
    "api",
    "microservices",

    # Methodologies
    "agile",
    "scrum",
    "jira",

    # General professional skills
    "communication",
    "leadership",
    "teamwork",
    "problem solving",
    "project management",
    "time management",
    "critical thinking",
}


# =========================================================
# SECTION HEADINGS
# =========================================================

SECTION_ALIASES = {
    "skills": [
        "skills",
        "technical skills",
        "key skills",
        "core skills",
        "skills summary",
        "technical expertise",
        "competencies",
        "core competencies",
    ],

    "experience": [
        "experience",
        "work experience",
        "professional experience",
        "employment history",
        "work history",
        "career history",
        "professional background",
    ],

    "education": [
        "education",
        "educational background",
        "academic background",
        "academic qualifications",
        "qualifications",
    ],

    "projects": [
        "projects",
        "academic projects",
        "personal projects",
        "key projects",
    ],

    "summary": [
        "summary",
        "professional summary",
        "profile",
        "career objective",
        "objective",
        "about me",
    ],
}


# =========================================================
# TEXT EXTRACTION
# =========================================================

def extract_resume_text(pdf_path):
    """
    Extract readable text from a PDF resume.

    Parameters
    ----------
    pdf_path : str
        Path to the uploaded PDF.

    Returns
    -------
    str
        Extracted resume text.
    """

    reader = PdfReader(pdf_path)

    pages = []

    for page in reader.pages:
        try:
            text = page.extract_text() or ""
        except Exception:
            text = ""

        if text.strip():
            pages.append(text)

    return "\n".join(pages).strip()


# =========================================================
# TEXT CLEANING
# =========================================================

def clean_resume_text(text):
    """
    Clean resume text while preserving useful symbols
    such as +, #, ., / and -.
    """

    if not text:
        return ""

    text = str(text)

    # Normalize line endings
    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    # Normalize common bullet characters
    text = text.replace("•", " ")
    text = text.replace("▪", " ")
    text = text.replace("●", " ")

    # Remove unwanted characters
    text = re.sub(
        r"[^\w\s+#./&'()-]",
        " ",
        text,
        flags=re.UNICODE
    )

    # Normalize multiple spaces
    text = re.sub(r"[ \t]+", " ", text)

    # Normalize excessive blank lines
    text = re.sub(r"\n\s*\n+", "\n\n", text)

    return text.strip()


def normalize_for_matching(text):
    """
    Create a lowercase version suitable for matching.
    """

    if not text:
        return ""

    text = text.lower()

    text = re.sub(r"\s+", " ", text)

    return text.strip()


# =========================================================
# SPACY PROCESSING
# =========================================================

def process_resume_text(text):
    """
    Process resume text using spaCy when the model is available.

    Returns:
        spaCy Doc or None
    """

    cleaned_text = clean_resume_text(text)

    if not cleaned_text:
        return None

    if nlp is None:
        return None

    try:
        return nlp(cleaned_text)
    except Exception:
        return None


# =========================================================
# SKILL MATCHING HELPERS
# =========================================================

def _skill_pattern(skill):
    """
    Build a regex pattern that safely matches a skill.

    This helps with skills such as:
        C++
        C#
        .NET
        Node.js
    """

    escaped = re.escape(skill.lower())

    # For skills beginning/ending with punctuation,
    # use whitespace/string boundaries instead of \b.
    return rf"(?<!\w){escaped}(?!\w)"


def extract_candidate_skills(text):
    """
    Extract known professional and technical skills.

    Returns
    -------
    list
        Sorted list of detected skills.
    """

    if not text:
        return []

    cleaned = normalize_for_matching(text)

    detected = set()

    # Longer phrases first
    sorted_skills = sorted(
        KNOWN_SKILLS,
        key=len,
        reverse=True
    )

    for skill in sorted_skills:

        pattern = _skill_pattern(skill)

        if re.search(pattern, cleaned, flags=re.IGNORECASE):
            detected.add(skill)

    return sorted(detected)


# =========================================================
# SECTION EXTRACTION
# =========================================================

def _normalize_heading(line):
    """
    Normalize a possible section heading.
    """

    line = line.lower().strip()

    line = re.sub(
        r"[:\-|]+$",
        "",
        line
    )

    line = re.sub(
        r"\s+",
        " ",
        line
    )

    return line.strip()


def detect_section_heading(line):
    """
    Detect whether a line represents a known resume section.

    Returns:
        section name or None
    """

    normalized = _normalize_heading(line)

    for section_name, aliases in SECTION_ALIASES.items():

        for alias in aliases:

            if normalized == alias:
                return section_name

    return None


def extract_resume_sections(text):
    """
    Divide resume into common sections.

    Returns
    -------
    dict
        {
            "skills": "...",
            "experience": "...",
            "education": "...",
            "projects": "...",
            "summary": "..."
        }
    """

    sections = {
        "skills": "",
        "experience": "",
        "education": "",
        "projects": "",
        "summary": "",
    }

    if not text:
        return sections

    current_section = None

    lines = text.splitlines()

    for line in lines:

        stripped = line.strip()

        if not stripped:
            continue

        detected_section = detect_section_heading(stripped)

        if detected_section:

            current_section = detected_section
            continue

        if current_section in sections:

            sections[current_section] += (
                stripped + "\n"
            )

    for key in sections:

        sections[key] = sections[key].strip()

    return sections


# =========================================================
# EXPERIENCE EXTRACTION
# =========================================================

EXPERIENCE_PATTERNS = [
    r"\b\d+\+?\s*(?:years?|yrs?)\s+(?:of\s+)?experience\b",
    r"\b\d+\+?\s*(?:months?|mos?)\s+(?:of\s+)?experience\b",
    r"\b(?:intern|internship|developer|engineer|analyst|manager|designer|consultant|administrator|assistant|associate)\b",
]


def extract_experience(text):
    """
    Extract experience-related information.

    This is intentionally general because resumes
    can describe experience in many different formats.

    Returns
    -------
    list
        Relevant experience phrases.
    """

    if not text:
        return []

    cleaned = clean_resume_text(text)

    results = []

    # Look for explicit years/months of experience
    duration_patterns = [
        r"\b\d+\+?\s*(?:years?|yrs?)\s+(?:of\s+)?experience\b",
        r"\b\d+\+?\s*(?:months?|mos?)\s+(?:of\s+)?experience\b",
    ]

    for pattern in duration_patterns:

        matches = re.findall(
            pattern,
            cleaned,
            flags=re.IGNORECASE
        )

        for match in matches:

            value = match.strip()

            if value not in results:
                results.append(value)

    # Extract useful lines from experience section
    sections = extract_resume_sections(text)

    experience_section = sections.get(
        "experience",
        ""
    )

    if experience_section:

        for line in experience_section.splitlines():

            line = line.strip()

            if len(line) < 3:
                continue

            if line not in results:
                results.append(line)

    return results[:30]


# =========================================================
# EDUCATION EXTRACTION
# =========================================================

EDUCATION_TERMS = {
    "b.e",
    "be",
    "b.tech",
    "btech",
    "b.sc",
    "bsc",
    "bca",
    "b.com",
    "bcom",
    "m.e",
    "me",
    "m.tech",
    "mtech",
    "m.sc",
    "msc",
    "mca",
    "mba",
    "phd",
    "ph.d",
    "diploma",
    "bachelor",
    "master",
    "degree",
    "university",
    "college",
    "school",
    "engineering",
    "computer science",
    "information technology",
    "artificial intelligence",
    "data science",
}


def extract_education(text):
    """
    Extract education-related lines and qualifications.

    Returns
    -------
    list
        Education information found in the resume.
    """

    if not text:
        return []

    results = []

    sections = extract_resume_sections(text)

    education_section = sections.get(
        "education",
        ""
    )

    if education_section:

        for line in education_section.splitlines():

            line = line.strip()

            if len(line) >= 3:
                results.append(line)

    # Also scan complete resume for education-related lines
    for line in text.splitlines():

        cleaned_line = line.strip()

        if len(cleaned_line) < 3:
            continue

        lower_line = cleaned_line.lower()

        if any(
            term in lower_line
            for term in EDUCATION_TERMS
        ):

            if cleaned_line not in results:
                results.append(cleaned_line)

    # Remove duplicates while preserving order
    unique_results = []

    for item in results:

        if item not in unique_results:
            unique_results.append(item)

    return unique_results[:30]


# =========================================================
# JOB ROLE EXTRACTION
# =========================================================

JOB_ROLE_TERMS = {
    "software developer",
    "software engineer",
    "python developer",
    "java developer",
    "web developer",
    "frontend developer",
    "backend developer",
    "full stack developer",
    "full-stack developer",
    "data analyst",
    "data scientist",
    "data engineer",
    "machine learning engineer",
    "ai engineer",
    "artificial intelligence engineer",
    "ml engineer",
    "business analyst",
    "business intelligence analyst",
    "bi analyst",
    "database administrator",
    "database developer",
    "devops engineer",
    "cloud engineer",
    "cloud architect",
    "system administrator",
    "network engineer",
    "network administrator",
    "cybersecurity analyst",
    "cyber security analyst",
    "security engineer",
    "qa engineer",
    "test engineer",
    "project manager",
    "product manager",
    "ui designer",
    "ux designer",
    "ui/ux designer",
    "graphic designer",
    "accountant",
    "financial analyst",
    "marketing analyst",
    "digital marketing specialist",
    "hr executive",
    "human resources executive",
    "sales executive",
    "customer support executive",
    "teacher",
    "lecturer",
    "professor",
    "medical officer",
    "nurse",
    "pharmacist",
}


def extract_job_roles(text):
    """
    Detect likely job roles from the resume.

    Returns
    -------
    list
        Job titles detected in the resume.
    """

    if not text:
        return []

    cleaned = normalize_for_matching(text)

    roles = []

    for role in sorted(
        JOB_ROLE_TERMS,
        key=len,
        reverse=True
    ):

        pattern = _skill_pattern(role)

        if re.search(
            pattern,
            cleaned,
            flags=re.IGNORECASE
        ):

            roles.append(role)

    return sorted(set(roles))


# =========================================================
# KEYWORD EXTRACTION
# =========================================================

STOPWORDS = {
    "the",
    "and",
    "for",
    "with",
    "from",
    "that",
    "this",
    "are",
    "was",
    "were",
    "have",
    "has",
    "had",
    "you",
    "your",
    "our",
    "their",
    "they",
    "will",
    "can",
    "into",
    "using",
    "used",
    "use",
    "work",
    "working",
    "worked",
    "experience",
    "education",
    "skills",
    "project",
    "projects",
    "resume",
    "candidate",
    "role",
    "responsible",
    "responsibilities",
}


def extract_keywords(
    text,
    skills=None,
    job_roles=None
):
    """
    Extract important keywords from the resume.

    Known skills and job roles receive priority.
    """

    if not text:
        return []

    cleaned = normalize_for_matching(text)

    # Start with skills and roles
    priority_keywords = []

    if skills:
        priority_keywords.extend(skills)

    if job_roles:
        priority_keywords.extend(job_roles)

    # Tokenize
    words = re.findall(
        r"[a-zA-Z][a-zA-Z0-9+#.-]*",
        cleaned
    )

    filtered_words = []

    for word in words:

        word = word.strip(".,;:()[]{}")

        if len(word) < 3:
            continue

        if word in STOPWORDS:
            continue

        if word.isdigit():
            continue

        filtered_words.append(word)

    counts = Counter(filtered_words)

    # Most frequent meaningful words
    frequent_words = [
        word
        for word, count in counts.most_common(50)
        if count >= 1
    ]

    # Combine priority + frequent keywords
    combined = []

    for keyword in priority_keywords + frequent_words:

        keyword = keyword.strip().lower()

        if keyword and keyword not in combined:
            combined.append(keyword)

    return combined[:50]


# =========================================================
# COMPLETE RESUME ANALYSIS
# =========================================================

def analyze_resume(pdf_path):
    """
    Complete resume analysis pipeline.

    Returns
    -------
    dict

    Example:

    {
        "text": "...",

        "skills": [
            "python",
            "sql",
            "flask"
        ],

        "experience": [
            "6 months experience",
            "Python Developer Intern"
        ],

        "education": [
            "B.E. Artificial Intelligence and Data Science"
        ],

        "job_roles": [
            "python developer",
            "software developer"
        ],

        "keywords": [
            "python",
            "sql",
            "flask",
            "machine learning"
        ],

        "sections": {
            "skills": "...",
            "experience": "...",
            "education": "...",
            "projects": "...",
            "summary": "..."
        },

        "document": <spaCy Doc or None>
    }

    """

    # -----------------------------------------------------
    # 1. Extract PDF text
    # -----------------------------------------------------

    resume_text = extract_resume_text(
        pdf_path
    )

    # -----------------------------------------------------
    # 2. Clean text
    # -----------------------------------------------------

    cleaned_text = clean_resume_text(
        resume_text
    )

    # -----------------------------------------------------
    # 3. Process using spaCy
    # -----------------------------------------------------

    document = process_resume_text(
        cleaned_text
    )

    # -----------------------------------------------------
    # 4. Extract sections
    # -----------------------------------------------------

    sections = extract_resume_sections(
        cleaned_text
    )

    # -----------------------------------------------------
    # 5. Extract skills
    # -----------------------------------------------------

    skills = extract_candidate_skills(
        cleaned_text
    )

    # -----------------------------------------------------
    # 6. Extract experience
    # -----------------------------------------------------

    experience = extract_experience(
        cleaned_text
    )

    # -----------------------------------------------------
    # 7. Extract education
    # -----------------------------------------------------

    education = extract_education(
        cleaned_text
    )

    # -----------------------------------------------------
    # 8. Extract job roles
    # -----------------------------------------------------

    job_roles = extract_job_roles(
        cleaned_text
    )

    # -----------------------------------------------------
    # 9. Extract keywords
    # -----------------------------------------------------

    keywords = extract_keywords(
        cleaned_text,
        skills=skills,
        job_roles=job_roles
    )

    # -----------------------------------------------------
    # 10. Return structured information
    # -----------------------------------------------------

    return {
        "text": resume_text,

        "cleaned_text": cleaned_text,

        "skills": skills,

        "experience": experience,

        "education": education,

        "job_roles": job_roles,

        "keywords": keywords,

        "sections": sections,

        "document": document,
    }


# =========================================================
# BACKWARD COMPATIBILITY
# =========================================================

def parse_resume(pdf_path):
    """
    Alias for analyze_resume().

    Useful if another module wants to call parse_resume().
    """

    return analyze_resume(pdf_path)