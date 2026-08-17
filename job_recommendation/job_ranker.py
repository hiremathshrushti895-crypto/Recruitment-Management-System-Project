"""
Job Matcher
===========

Matches candidate resumes with external job listings.

Matching pipeline:

Candidate Resume
      |
      +--> Resume Text
      +--> Skills
      +--> Job Roles
      +--> Keywords
      |
      v
Job Listing
      |
      +--> Title
      +--> Description
      +--> Skills
      |
      v
------------------------------------------------
1. TF-IDF + Cosine Similarity
2. Skill Matching
3. Job Role Matching
4. Keyword Matching
------------------------------------------------
      |
      v
Final Match Score
      |
      v
Matched / Missing Skills
"""

import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# =========================================================
# TEXT NORMALIZATION
# =========================================================

def normalize_text(text):
    """
    Normalize text for matching.

    Example:
        "Python   Developer!"
    becomes:
        "python developer"
    """

    if not text:
        return ""

    text = str(text).lower()

    # Normalize common variations
    replacements = {
        "machine-learning": "machine learning",
        "machine_learning": "machine learning",
        "data-analytics": "data analytics",
        "data_analytics": "data analytics",
        "artificial-intelligence": "artificial intelligence",
        "artificial_intelligence": "artificial intelligence",
        "natural-language-processing": "natural language processing",
        "natural_language_processing": "natural language processing",
        "power-bi": "power bi",
        "power_bi": "power bi",
        "scikit learn": "scikit-learn",
        "node js": "node.js",
        "react js": "react",
        "vue js": "vue",
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    # Keep useful characters
    text = re.sub(
        r"[^a-zA-Z0-9+#./\-\s]",
        " ",
        text
    )

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


# =========================================================
# SKILL ALIASES
# =========================================================

SKILL_ALIASES = {

    "python": {
        "python",
        "python3",
        "python 3"
    },

    "java": {
        "java"
    },

    "javascript": {
        "javascript",
        "java script",
        "js"
    },

    "typescript": {
        "typescript",
        "ts"
    },

    "c++": {
        "c++",
        "cpp"
    },

    "c#": {
        "c#",
        "c sharp"
    },

    "sql": {
        "sql",
        "structured query language"
    },

    "mysql": {
        "mysql",
        "my sql"
    },

    "postgresql": {
        "postgresql",
        "postgres"
    },

    "mongodb": {
        "mongodb",
        "mongo db",
        "mongo"
    },

    "flask": {
        "flask"
    },

    "django": {
        "django"
    },

    "fastapi": {
        "fastapi",
        "fast api"
    },

    "react": {
        "react",
        "reactjs",
        "react.js"
    },

    "node.js": {
        "node.js",
        "nodejs",
        "node js"
    },

    "html": {
        "html",
        "html5"
    },

    "css": {
        "css",
        "css3"
    },

    "bootstrap": {
        "bootstrap"
    },

    "numpy": {
        "numpy"
    },

    "pandas": {
        "pandas"
    },

    "matplotlib": {
        "matplotlib"
    },

    "seaborn": {
        "seaborn"
    },

    "scikit-learn": {
        "scikit-learn",
        "scikit learn",
        "sklearn"
    },

    "machine learning": {
        "machine learning",
        "machine-learning",
        "ml"
    },

    "deep learning": {
        "deep learning",
        "deep-learning",
        "dl"
    },

    "artificial intelligence": {
        "artificial intelligence",
        "artificial-intelligence",
        "ai"
    },

    "natural language processing": {
        "natural language processing",
        "nlp"
    },

    "computer vision": {
        "computer vision",
        "cv"
    },

    "tensorflow": {
        "tensorflow",
        "tensor flow"
    },

    "pytorch": {
        "pytorch",
        "py torch"
    },

    "keras": {
        "keras"
    },

    "opencv": {
        "opencv",
        "open cv"
    },

    "spacy": {
        "spacy",
        "spa cy"
    },

    "power bi": {
        "power bi",
        "powerbi"
    },

    "tableau": {
        "tableau"
    },

    "excel": {
        "excel",
        "microsoft excel",
        "ms excel"
    },

    "data analysis": {
        "data analysis",
        "data analytics",
        "data analyst"
    },

    "data visualization": {
        "data visualization",
        "data visualisation"
    },

    "statistics": {
        "statistics",
        "statistical analysis"
    },

    "data science": {
        "data science",
        "data scientist"
    },

    "data engineering": {
        "data engineering",
        "data engineer"
    },

    "aws": {
        "aws",
        "amazon web services"
    },

    "azure": {
        "azure",
        "microsoft azure"
    },

    "gcp": {
        "gcp",
        "google cloud",
        "google cloud platform"
    },

    "docker": {
        "docker"
    },

    "kubernetes": {
        "kubernetes",
        "k8s"
    },

    "linux": {
        "linux"
    },

    "git": {
        "git"
    },

    "github": {
        "github",
        "git hub"
    },

    "rest api": {
        "rest api",
        "restful api",
        "restful apis"
    },

    "api": {
        "api",
        "apis",
        "application programming interface"
    },

    "agile": {
        "agile"
    },

    "scrum": {
        "scrum"
    },

    "jira": {
        "jira"
    },

    "communication": {
        "communication",
        "communication skills"
    },

    "leadership": {
        "leadership",
        "leadership skills"
    },

    "problem solving": {
        "problem solving",
        "problem-solving"
    },
}


# =========================================================
# NORMALIZE ONE SKILL
# =========================================================

def normalize_skill(skill):
    """
    Convert a skill to its canonical name.

    Example:
        sklearn -> scikit-learn
        powerbi -> power bi
        nodejs -> node.js
    """

    skill = normalize_text(skill)

    if not skill:
        return ""

    for canonical, aliases in SKILL_ALIASES.items():

        if skill == canonical:
            return canonical

        if skill in {
            normalize_text(alias)
            for alias in aliases
        }:
            return canonical

    return skill


# =========================================================
# NORMALIZE SKILL LIST
# =========================================================

def normalize_skills(skills):
    """
    Normalize a list of skills and remove duplicates.
    """

    if not skills:
        return []

    if isinstance(skills, str):

        skills = re.split(
            r"[,;|]",
            skills
        )

    normalized = []

    for skill in skills:

        canonical = normalize_skill(skill)

        if (
            canonical
            and canonical not in normalized
        ):
            normalized.append(canonical)

    return normalized


# =========================================================
# PARSE JOB SKILLS
# =========================================================

def parse_job_skills(job_skills):
    """
    Convert job skills into a normalized list.

    Supports:

        ["Python", "SQL"]

    and:

        "Python, SQL, Flask"
    """

    return normalize_skills(
        job_skills
    )


# =========================================================
# EXTRACT SKILLS FROM TEXT
# =========================================================

def extract_skills_from_text(text):
    """
    Detect known skills directly from text.

    This is useful because some external job sources
    provide skills only inside the description.
    """

    if not text:
        return []

    normalized_text = normalize_text(
        text
    )

    found = []

    # Check longer skills first
    sorted_aliases = sorted(
        SKILL_ALIASES.items(),
        key=lambda item: len(item[0]),
        reverse=True
    )

    for canonical, aliases in sorted_aliases:

        for alias in aliases:

            alias_normalized = normalize_text(
                alias
            )

            if not alias_normalized:
                continue

            pattern = (
                r"(?<!\w)"
                + re.escape(alias_normalized)
                + r"(?!\w)"
            )

            if re.search(
                pattern,
                normalized_text,
                flags=re.IGNORECASE
            ):

                if canonical not in found:
                    found.append(canonical)

                break

    return found


# =========================================================
# SKILL MATCHING
# =========================================================

def calculate_skill_match(
    candidate_skills,
    job_skills,
    job_text=""
):
    """
    Calculate skill compatibility.

    Candidate skills:
        skills extracted from resume

    Job skills:
        skills supplied by external source

    job_text:
        title + description, used to detect additional
        skills when the source does not provide tags.

    Returns:

        {
            "matched_skills": [...],
            "missing_skills": [...],
            "skill_score": 80.0,
            "job_skills": [...]
        }
    """

    candidate_skills = normalize_skills(
        candidate_skills
    )

    job_skills = parse_job_skills(
        job_skills
    )

    # Detect additional skills from title/description
    text_skills = extract_skills_from_text(
        job_text
    )

    for skill in text_skills:

        if skill not in job_skills:
            job_skills.append(skill)

    matched_skills = []
    missing_skills = []

    candidate_set = set(
        candidate_skills
    )

    for skill in job_skills:

        if skill in candidate_set:

            matched_skills.append(
                skill
            )

        else:

            missing_skills.append(
                skill
            )

    if not job_skills:

        skill_score = 0.0

    else:

        skill_score = (
            len(matched_skills)
            /
            len(job_skills)
        ) * 100

    return {

        "matched_skills": matched_skills,

        "missing_skills": missing_skills,

        "skill_score": round(
            skill_score,
            2
        ),

        "job_skills": job_skills
    }


# =========================================================
# TF-IDF + COSINE SIMILARITY
# =========================================================

def calculate_text_similarity(
    candidate_text,
    job_text
):
    """
    Calculate TF-IDF cosine similarity.

    Returns:
        0 to 100
    """

    candidate_text = normalize_text(
        candidate_text
    )

    job_text = normalize_text(
        job_text
    )

    if not candidate_text or not job_text:
        return 0.0

    documents = [
        candidate_text,
        job_text
    ]

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2)
    )

    try:

        matrix = vectorizer.fit_transform(
            documents
        )

        similarity = cosine_similarity(
            matrix[0:1],
            matrix[1:2]
        )[0][0]

        return round(
            float(similarity * 100),
            2
        )

    except ValueError:

        return 0.0


# =========================================================
# JOB ROLE MATCHING
# =========================================================

def calculate_role_match(
    candidate_roles,
    job_title,
    job_description=""
):
    """
    Check whether the candidate's likely job roles
    match the job title/description.

    Returns:
        score from 0 to 100
    """

    candidate_roles = [
        normalize_text(role)
        for role in (candidate_roles or [])
        if normalize_text(role)
    ]

    if not candidate_roles:
        return 0.0

    job_text = normalize_text(
        f"{job_title} {job_description}"
    )

    if not job_text:
        return 0.0

    matched_roles = []

    for role in candidate_roles:

        if role in job_text:

            matched_roles.append(
                role
            )

    if not matched_roles:
        return 0.0

    score = (
        len(matched_roles)
        /
        len(candidate_roles)
    ) * 100

    return round(
        score,
        2
    )


# =========================================================
# KEYWORD MATCHING
# =========================================================

def calculate_keyword_match(
    candidate_keywords,
    job_text
):
    """
    Compare important resume keywords with the job
    title/description.
    """

    candidate_keywords = [
        normalize_text(keyword)
        for keyword in (candidate_keywords or [])
        if normalize_text(keyword)
    ]

    job_text = normalize_text(
        job_text
    )

    if not candidate_keywords or not job_text:
        return 0.0

    matched = 0

    for keyword in candidate_keywords:

        if keyword in job_text:

            matched += 1

    score = (
        matched
        /
        len(candidate_keywords)
    ) * 100

    return round(
        score,
        2
    )


# =========================================================
# FINAL SCORE
# =========================================================

def calculate_final_match_score(
    text_score,
    skill_score,
    role_score=0.0,
    keyword_score=0.0
):
    """
    Calculate the final job match score.

    Weighting:

        45% → TF-IDF similarity
        35% → Skill matching
        15% → Job-role matching
         5% → Keyword matching

    Total = 100%
    """

    final_score = (
        (text_score * 0.45)
        +
        (skill_score * 0.35)
        +
        (role_score * 0.15)
        +
        (keyword_score * 0.05)
    )

    return round(
        final_score,
        2
    )


# =========================================================
# MATCH ONE CANDIDATE WITH ONE JOB
# =========================================================

def match_candidate_to_job(
    candidate,
    job
):
    """
    Compare a candidate resume with one job.

    Candidate may contain:

        text
        cleaned_text
        skills
        experience
        education
        job_roles
        keywords

    Job may contain:

        title
        company
        description
        location
        url
        source
        skills
        salary
    """

    if not candidate:
        candidate = {}

    if not job:
        job = {}

    # -----------------------------------------------------
    # Candidate information
    # -----------------------------------------------------

    candidate_text = candidate.get(
        "cleaned_text"
    ) or candidate.get(
        "text",
        ""
    )

    candidate_skills = candidate.get(
        "skills",
        []
    )

    candidate_roles = candidate.get(
        "job_roles",
        []
    )

    candidate_keywords = candidate.get(
        "keywords",
        []
    )

    # -----------------------------------------------------
    # Job information
    # -----------------------------------------------------

    job_title = job.get(
        "title",
        ""
    )

    job_description = job.get(
        "description",
        ""
    )

    job_skills = job.get(
        "skills",
        []
    )

    # Combine title + description + provided skills
    job_text = " ".join(
        [
            str(job_title or ""),
            str(job_description or ""),
            " ".join(
                str(skill)
                for skill in job_skills
            )
        ]
    )

    # -----------------------------------------------------
    # TF-IDF
    # -----------------------------------------------------

    text_score = calculate_text_similarity(
        candidate_text,
        job_text
    )

    # -----------------------------------------------------
    # Skills
    # -----------------------------------------------------

    skill_result = calculate_skill_match(
        candidate_skills,
        job_skills,
        job_text=job_text
    )

    skill_score = skill_result[
        "skill_score"
    ]

    # -----------------------------------------------------
    # Job role
    # -----------------------------------------------------

    role_score = calculate_role_match(
        candidate_roles,
        job_title,
        job_description
    )

    # -----------------------------------------------------
    # Keywords
    # -----------------------------------------------------

    keyword_score = calculate_keyword_match(
        candidate_keywords,
        job_text
    )

    # -----------------------------------------------------
    # Final score
    # -----------------------------------------------------

    final_score = calculate_final_match_score(
        text_score=text_score,
        skill_score=skill_score,
        role_score=role_score,
        keyword_score=keyword_score
    )

    return {

        "job": job,

        "match_score": final_score,

        "text_similarity": text_score,

        "skill_score": skill_score,

        "role_score": role_score,

        "keyword_score": keyword_score,

        "matched_skills": skill_result[
            "matched_skills"
        ],

        "missing_skills": skill_result[
            "missing_skills"
        ],

        "matched_role": role_score > 0
    }


# =========================================================
# MATCH CANDIDATE WITH MULTIPLE JOBS
# =========================================================

def match_candidate_to_jobs(
    candidate,
    jobs
):
    """
    Match one candidate against multiple jobs.

    Returns a list of complete match results.
    """

    if not jobs:
        return []

    results = []

    for job in jobs:

        try:

            result = match_candidate_to_job(
                candidate,
                job
            )

            results.append(
                result
            )

        except Exception as error:

            print(
                f"[Job Matcher] Error matching job: {error}"
            )

    return results


# =========================================================
# SIMPLE JOB MATCH
# =========================================================

def calculate_job_match(
    candidate_skills,
    job_skills,
    candidate_text="",
    job_description="",
    candidate_roles=None,
    candidate_keywords=None,
    job_title=""
):
    """
    Backward-compatible function.

    Existing Flask code can continue using:

        calculate_job_match(
            candidate_skills,
            job.skills_required
        )

    When more resume information is supplied,
    the complete matching system is used.
    """

    candidate = {

        "text": candidate_text,

        "skills": candidate_skills or [],

        "job_roles": candidate_roles or [],

        "keywords": candidate_keywords or []
    }

    job = {

        "title": job_title,

        "description": job_description,

        "skills": job_skills
    }

    result = match_candidate_to_job(
        candidate,
        job
    )

    return {

        "score": result[
            "match_score"
        ],

        "match_score": result[
            "match_score"
        ],

        "text_similarity": result[
            "text_similarity"
        ],

        "skill_score": result[
            "skill_score"
        ],

        "role_score": result[
            "role_score"
        ],

        "keyword_score": result[
            "keyword_score"
        ],

        "matched_skills": result[
            "matched_skills"
        ],

        "missing_skills": result[
            "missing_skills"
        ]
    }


# =========================================================
# RANKING HELPER
# =========================================================

def sort_match_results(results):
    """
    Sort jobs from highest match score to lowest.

    This is a small helper for testing.
    The dedicated job_ranking.py module will later
    handle the complete ranking system.
    """

    if not results:
        return []

    return sorted(
        results,
        key=lambda item: item.get(
            "match_score",
            0
        ),
        reverse=True
    )

import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# =========================================================
# TEXT NORMALIZATION
# =========================================================

def normalize_text(text):
    """
    Normalize text for matching.

    Example:
        "Python   Developer!"
    becomes:
        "python developer"
    """

    if not text:
        return ""

    text = str(text).lower()

    # Normalize common variations
    replacements = {
        "machine-learning": "machine learning",
        "machine_learning": "machine learning",
        "data-analytics": "data analytics",
        "data_analytics": "data analytics",
        "artificial-intelligence": "artificial intelligence",
        "artificial_intelligence": "artificial intelligence",
        "natural-language-processing": "natural language processing",
        "natural_language_processing": "natural language processing",
        "power-bi": "power bi",
        "power_bi": "power bi",
        "scikit learn": "scikit-learn",
        "node js": "node.js",
        "react js": "react",
        "vue js": "vue",
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    # Keep useful characters
    text = re.sub(
        r"[^a-zA-Z0-9+#./\-\s]",
        " ",
        text
    )

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


# =========================================================
# SKILL ALIASES
# =========================================================

SKILL_ALIASES = {

    "python": {
        "python",
        "python3",
        "python 3"
    },

    "java": {
        "java"
    },

    "javascript": {
        "javascript",
        "java script",
        "js"
    },

    "typescript": {
        "typescript",
        "ts"
    },

    "c++": {
        "c++",
        "cpp"
    },

    "c#": {
        "c#",
        "c sharp"
    },

    "sql": {
        "sql",
        "structured query language"
    },

    "mysql": {
        "mysql",
        "my sql"
    },

    "postgresql": {
        "postgresql",
        "postgres"
    },

    "mongodb": {
        "mongodb",
        "mongo db",
        "mongo"
    },

    "flask": {
        "flask"
    },

    "django": {
        "django"
    },

    "fastapi": {
        "fastapi",
        "fast api"
    },

    "react": {
        "react",
        "reactjs",
        "react.js"
    },

    "node.js": {
        "node.js",
        "nodejs",
        "node js"
    },

    "html": {
        "html",
        "html5"
    },

    "css": {
        "css",
        "css3"
    },

    "bootstrap": {
        "bootstrap"
    },

    "numpy": {
        "numpy"
    },

    "pandas": {
        "pandas"
    },

    "matplotlib": {
        "matplotlib"
    },

    "seaborn": {
        "seaborn"
    },

    "scikit-learn": {
        "scikit-learn",
        "scikit learn",
        "sklearn"
    },

    "machine learning": {
        "machine learning",
        "machine-learning",
        "ml"
    },

    "deep learning": {
        "deep learning",
        "deep-learning",
        "dl"
    },

    "artificial intelligence": {
        "artificial intelligence",
        "artificial-intelligence",
        "ai"
    },

    "natural language processing": {
        "natural language processing",
        "nlp"
    },

    "computer vision": {
        "computer vision",
        "cv"
    },

    "tensorflow": {
        "tensorflow",
        "tensor flow"
    },

    "pytorch": {
        "pytorch",
        "py torch"
    },

    "keras": {
        "keras"
    },

    "opencv": {
        "opencv",
        "open cv"
    },

    "spacy": {
        "spacy",
        "spa cy"
    },

    "power bi": {
        "power bi",
        "powerbi"
    },

    "tableau": {
        "tableau"
    },

    "excel": {
        "excel",
        "microsoft excel",
        "ms excel"
    },

    "data analysis": {
        "data analysis",
        "data analytics",
        "data analyst"
    },

    "data visualization": {
        "data visualization",
        "data visualisation"
    },

    "statistics": {
        "statistics",
        "statistical analysis"
    },

    "data science": {
        "data science",
        "data scientist"
    },

    "data engineering": {
        "data engineering",
        "data engineer"
    },

    "aws": {
        "aws",
        "amazon web services"
    },

    "azure": {
        "azure",
        "microsoft azure"
    },

    "gcp": {
        "gcp",
        "google cloud",
        "google cloud platform"
    },

    "docker": {
        "docker"
    },

    "kubernetes": {
        "kubernetes",
        "k8s"
    },

    "linux": {
        "linux"
    },

    "git": {
        "git"
    },

    "github": {
        "github",
        "git hub"
    },

    "rest api": {
        "rest api",
        "restful api",
        "restful apis"
    },

    "api": {
        "api",
        "apis",
        "application programming interface"
    },

    "agile": {
        "agile"
    },

    "scrum": {
        "scrum"
    },

    "jira": {
        "jira"
    },

    "communication": {
        "communication",
        "communication skills"
    },

    "leadership": {
        "leadership",
        "leadership skills"
    },

    "problem solving": {
        "problem solving",
        "problem-solving"
    },
}


# =========================================================
# NORMALIZE ONE SKILL
# =========================================================

def normalize_skill(skill):
    """
    Convert a skill to its canonical name.

    Example:
        sklearn -> scikit-learn
        powerbi -> power bi
        nodejs -> node.js
    """

    skill = normalize_text(skill)

    if not skill:
        return ""

    for canonical, aliases in SKILL_ALIASES.items():

        if skill == canonical:
            return canonical

        if skill in {
            normalize_text(alias)
            for alias in aliases
        }:
            return canonical

    return skill


# =========================================================
# NORMALIZE SKILL LIST
# =========================================================

def normalize_skills(skills):
    """
    Normalize a list of skills and remove duplicates.
    """

    if not skills:
        return []

    if isinstance(skills, str):

        skills = re.split(
            r"[,;|]",
            skills
        )

    normalized = []

    for skill in skills:

        canonical = normalize_skill(skill)

        if (
            canonical
            and canonical not in normalized
        ):
            normalized.append(canonical)

    return normalized


# =========================================================
# PARSE JOB SKILLS
# =========================================================

def parse_job_skills(job_skills):
    """
    Convert job skills into a normalized list.

    Supports:

        ["Python", "SQL"]

    and:

        "Python, SQL, Flask"
    """

    return normalize_skills(
        job_skills
    )


# =========================================================
# EXTRACT SKILLS FROM TEXT
# =========================================================

def extract_skills_from_text(text):
    """
    Detect known skills directly from text.

    This is useful because some external job sources
    provide skills only inside the description.
    """

    if not text:
        return []

    normalized_text = normalize_text(
        text
    )

    found = []

    # Check longer skills first
    sorted_aliases = sorted(
        SKILL_ALIASES.items(),
        key=lambda item: len(item[0]),
        reverse=True
    )

    for canonical, aliases in sorted_aliases:

        for alias in aliases:

            alias_normalized = normalize_text(
                alias
            )

            if not alias_normalized:
                continue

            pattern = (
                r"(?<!\w)"
                + re.escape(alias_normalized)
                + r"(?!\w)"
            )

            if re.search(
                pattern,
                normalized_text,
                flags=re.IGNORECASE
            ):

                if canonical not in found:
                    found.append(canonical)

                break

    return found


# =========================================================
# SKILL MATCHING
# =========================================================

def calculate_skill_match(
    candidate_skills,
    job_skills,
    job_text=""
):
    """
    Calculate skill compatibility.

    Candidate skills:
        skills extracted from resume

    Job skills:
        skills supplied by external source

    job_text:
        title + description, used to detect additional
        skills when the source does not provide tags.

    Returns:

        {
            "matched_skills": [...],
            "missing_skills": [...],
            "skill_score": 80.0,
            "job_skills": [...]
        }
    """

    candidate_skills = normalize_skills(
        candidate_skills
    )

    job_skills = parse_job_skills(
        job_skills
    )

    # Detect additional skills from title/description
    text_skills = extract_skills_from_text(
        job_text
    )

    for skill in text_skills:

        if skill not in job_skills:
            job_skills.append(skill)

    matched_skills = []
    missing_skills = []

    candidate_set = set(
        candidate_skills
    )

    for skill in job_skills:

        if skill in candidate_set:

            matched_skills.append(
                skill
            )

        else:

            missing_skills.append(
                skill
            )

    if not job_skills:

        skill_score = 0.0

    else:

        skill_score = (
            len(matched_skills)
            /
            len(job_skills)
        ) * 100

    return {

        "matched_skills": matched_skills,

        "missing_skills": missing_skills,

        "skill_score": round(
            skill_score,
            2
        ),

        "job_skills": job_skills
    }


# =========================================================
# TF-IDF + COSINE SIMILARITY
# =========================================================

def calculate_text_similarity(
    candidate_text,
    job_text
):
    """
    Calculate TF-IDF cosine similarity.

    Returns:
        0 to 100
    """

    candidate_text = normalize_text(
        candidate_text
    )

    job_text = normalize_text(
        job_text
    )

    if not candidate_text or not job_text:
        return 0.0

    documents = [
        candidate_text,
        job_text
    ]

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2)
    )

    try:

        matrix = vectorizer.fit_transform(
            documents
        )

        similarity = cosine_similarity(
            matrix[0:1],
            matrix[1:2]
        )[0][0]

        return round(
            float(similarity * 100),
            2
        )

    except ValueError:

        return 0.0


# =========================================================
# JOB ROLE MATCHING
# =========================================================

def calculate_role_match(
    candidate_roles,
    job_title,
    job_description=""
):
    """
    Check whether the candidate's likely job roles
    match the job title/description.

    Returns:
        score from 0 to 100
    """

    candidate_roles = [
        normalize_text(role)
        for role in (candidate_roles or [])
        if normalize_text(role)
    ]

    if not candidate_roles:
        return 0.0

    job_text = normalize_text(
        f"{job_title} {job_description}"
    )

    if not job_text:
        return 0.0

    matched_roles = []

    for role in candidate_roles:

        if role in job_text:

            matched_roles.append(
                role
            )

    if not matched_roles:
        return 0.0

    score = (
        len(matched_roles)
        /
        len(candidate_roles)
    ) * 100

    return round(
        score,
        2
    )


# =========================================================
# KEYWORD MATCHING
# =========================================================

def calculate_keyword_match(
    candidate_keywords,
    job_text
):
    """
    Compare important resume keywords with the job
    title/description.
    """

    candidate_keywords = [
        normalize_text(keyword)
        for keyword in (candidate_keywords or [])
        if normalize_text(keyword)
    ]

    job_text = normalize_text(
        job_text
    )

    if not candidate_keywords or not job_text:
        return 0.0

    matched = 0

    for keyword in candidate_keywords:

        if keyword in job_text:

            matched += 1

    score = (
        matched
        /
        len(candidate_keywords)
    ) * 100

    return round(
        score,
        2
    )


# =========================================================
# FINAL SCORE
# =========================================================

def calculate_final_match_score(
    text_score,
    skill_score,
    role_score=0.0,
    keyword_score=0.0
):
    """
    Calculate the final job match score.

    Weighting:

        45% → TF-IDF similarity
        35% → Skill matching
        15% → Job-role matching
         5% → Keyword matching

    Total = 100%
    """

    final_score = (
        (text_score * 0.45)
        +
        (skill_score * 0.35)
        +
        (role_score * 0.15)
        +
        (keyword_score * 0.05)
    )

    return round(
        final_score,
        2
    )


# =========================================================
# MATCH ONE CANDIDATE WITH ONE JOB
# =========================================================

def match_candidate_to_job(
    candidate,
    job
):
    """
    Compare a candidate resume with one job.

    Candidate may contain:

        text
        cleaned_text
        skills
        experience
        education
        job_roles
        keywords

    Job may contain:

        title
        company
        description
        location
        url
        source
        skills
        salary
    """

    if not candidate:
        candidate = {}

    if not job:
        job = {}

    # -----------------------------------------------------
    # Candidate information
    # -----------------------------------------------------

    candidate_text = candidate.get(
        "cleaned_text"
    ) or candidate.get(
        "text",
        ""
    )

    candidate_skills = candidate.get(
        "skills",
        []
    )

    candidate_roles = candidate.get(
        "job_roles",
        []
    )

    candidate_keywords = candidate.get(
        "keywords",
        []
    )

    # -----------------------------------------------------
    # Job information
    # -----------------------------------------------------

    job_title = job.get(
        "title",
        ""
    )

    job_description = job.get(
        "description",
        ""
    )

    job_skills = job.get(
        "skills",
        []
    )

    # Combine title + description + provided skills
    job_text = " ".join(
        [
            str(job_title or ""),
            str(job_description or ""),
            " ".join(
                str(skill)
                for skill in job_skills
            )
        ]
    )

    # -----------------------------------------------------
    # TF-IDF
    # -----------------------------------------------------

    text_score = calculate_text_similarity(
        candidate_text,
        job_text
    )

    # -----------------------------------------------------
    # Skills
    # -----------------------------------------------------

    skill_result = calculate_skill_match(
        candidate_skills,
        job_skills,
        job_text=job_text
    )

    skill_score = skill_result[
        "skill_score"
    ]

    # -----------------------------------------------------
    # Job role
    # -----------------------------------------------------

    role_score = calculate_role_match(
        candidate_roles,
        job_title,
        job_description
    )

    # -----------------------------------------------------
    # Keywords
    # -----------------------------------------------------

    keyword_score = calculate_keyword_match(
        candidate_keywords,
        job_text
    )

    # -----------------------------------------------------
    # Final score
    # -----------------------------------------------------

    final_score = calculate_final_match_score(
        text_score=text_score,
        skill_score=skill_score,
        role_score=role_score,
        keyword_score=keyword_score
    )

    return {

        "job": job,

        "match_score": final_score,

        "text_similarity": text_score,

        "skill_score": skill_score,

        "role_score": role_score,

        "keyword_score": keyword_score,

        "matched_skills": skill_result[
            "matched_skills"
        ],

        "missing_skills": skill_result[
            "missing_skills"
        ],

        "matched_role": role_score > 0
    }


# =========================================================
# MATCH CANDIDATE WITH MULTIPLE JOBS
# =========================================================

def match_candidate_to_jobs(
    candidate,
    jobs
):
    """
    Match one candidate against multiple jobs.

    Returns a list of complete match results.
    """

    if not jobs:
        return []

    results = []

    for job in jobs:

        try:

            result = match_candidate_to_job(
                candidate,
                job
            )

            results.append(
                result
            )

        except Exception as error:

            print(
                f"[Job Matcher] Error matching job: {error}"
            )

    return results


# =========================================================
# SIMPLE JOB MATCH
# =========================================================

def calculate_job_match(
    candidate_skills,
    job_skills,
    candidate_text="",
    job_description="",
    candidate_roles=None,
    candidate_keywords=None,
    job_title=""
):
    """
    Backward-compatible function.

    Existing Flask code can continue using:

        calculate_job_match(
            candidate_skills,
            job.skills_required
        )

    When more resume information is supplied,
    the complete matching system is used.
    """

    candidate = {

        "text": candidate_text,

        "skills": candidate_skills or [],

        "job_roles": candidate_roles or [],

        "keywords": candidate_keywords or []
    }

    job = {

        "title": job_title,

        "description": job_description,

        "skills": job_skills
    }

    result = match_candidate_to_job(
        candidate,
        job
    )

    return {

        "score": result[
            "match_score"
        ],

        "match_score": result[
            "match_score"
        ],

        "text_similarity": result[
            "text_similarity"
        ],

        "skill_score": result[
            "skill_score"
        ],

        "role_score": result[
            "role_score"
        ],

        "keyword_score": result[
            "keyword_score"
        ],

        "matched_skills": result[
            "matched_skills"
        ],

        "missing_skills": result[
            "missing_skills"
        ]
    }


# =========================================================
# RANKING HELPER
# =========================================================

def sort_match_results(results):
    """
    Sort jobs from highest match score to lowest.

    This is a small helper for testing.
    The dedicated job_ranking.py module will later
    handle the complete ranking system.
    """

    if not results:
        return []

    return sorted(
        results,
        key=lambda item: item.get(
            "match_score",
            0
        ),
        reverse=True
    )
import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# =========================================================
# TEXT NORMALIZATION
# =========================================================

def normalize_text(text):
    """
    Normalize text for matching.

    Example:
        "Python   Developer!"
    becomes:
        "python developer"
    """

    if not text:
        return ""

    text = str(text).lower()

    # Normalize common variations
    replacements = {
        "machine-learning": "machine learning",
        "machine_learning": "machine learning",
        "data-analytics": "data analytics",
        "data_analytics": "data analytics",
        "artificial-intelligence": "artificial intelligence",
        "artificial_intelligence": "artificial intelligence",
        "natural-language-processing": "natural language processing",
        "natural_language_processing": "natural language processing",
        "power-bi": "power bi",
        "power_bi": "power bi",
        "scikit learn": "scikit-learn",
        "node js": "node.js",
        "react js": "react",
        "vue js": "vue",
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    # Keep useful characters
    text = re.sub(
        r"[^a-zA-Z0-9+#./\-\s]",
        " ",
        text
    )

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


# =========================================================
# SKILL ALIASES
# =========================================================

SKILL_ALIASES = {

    "python": {
        "python",
        "python3",
        "python 3"
    },

    "java": {
        "java"
    },

    "javascript": {
        "javascript",
        "java script",
        "js"
    },

    "typescript": {
        "typescript",
        "ts"
    },

    "c++": {
        "c++",
        "cpp"
    },

    "c#": {
        "c#",
        "c sharp"
    },

    "sql": {
        "sql",
        "structured query language"
    },

    "mysql": {
        "mysql",
        "my sql"
    },

    "postgresql": {
        "postgresql",
        "postgres"
    },

    "mongodb": {
        "mongodb",
        "mongo db",
        "mongo"
    },

    "flask": {
        "flask"
    },

    "django": {
        "django"
    },

    "fastapi": {
        "fastapi",
        "fast api"
    },

    "react": {
        "react",
        "reactjs",
        "react.js"
    },

    "node.js": {
        "node.js",
        "nodejs",
        "node js"
    },

    "html": {
        "html",
        "html5"
    },

    "css": {
        "css",
        "css3"
    },

    "bootstrap": {
        "bootstrap"
    },

    "numpy": {
        "numpy"
    },

    "pandas": {
        "pandas"
    },

    "matplotlib": {
        "matplotlib"
    },

    "seaborn": {
        "seaborn"
    },

    "scikit-learn": {
        "scikit-learn",
        "scikit learn",
        "sklearn"
    },

    "machine learning": {
        "machine learning",
        "machine-learning",
        "ml"
    },

    "deep learning": {
        "deep learning",
        "deep-learning",
        "dl"
    },

    "artificial intelligence": {
        "artificial intelligence",
        "artificial-intelligence",
        "ai"
    },

    "natural language processing": {
        "natural language processing",
        "nlp"
    },

    "computer vision": {
        "computer vision",
        "cv"
    },

    "tensorflow": {
        "tensorflow",
        "tensor flow"
    },

    "pytorch": {
        "pytorch",
        "py torch"
    },

    "keras": {
        "keras"
    },

    "opencv": {
        "opencv",
        "open cv"
    },

    "spacy": {
        "spacy",
        "spa cy"
    },

    "power bi": {
        "power bi",
        "powerbi"
    },

    "tableau": {
        "tableau"
    },

    "excel": {
        "excel",
        "microsoft excel",
        "ms excel"
    },

    "data analysis": {
        "data analysis",
        "data analytics",
        "data analyst"
    },

    "data visualization": {
        "data visualization",
        "data visualisation"
    },

    "statistics": {
        "statistics",
        "statistical analysis"
    },

    "data science": {
        "data science",
        "data scientist"
    },

    "data engineering": {
        "data engineering",
        "data engineer"
    },

    "aws": {
        "aws",
        "amazon web services"
    },

    "azure": {
        "azure",
        "microsoft azure"
    },

    "gcp": {
        "gcp",
        "google cloud",
        "google cloud platform"
    },

    "docker": {
        "docker"
    },

    "kubernetes": {
        "kubernetes",
        "k8s"
    },

    "linux": {
        "linux"
    },

    "git": {
        "git"
    },

    "github": {
        "github",
        "git hub"
    },

    "rest api": {
        "rest api",
        "restful api",
        "restful apis"
    },

    "api": {
        "api",
        "apis",
        "application programming interface"
    },

    "agile": {
        "agile"
    },

    "scrum": {
        "scrum"
    },

    "jira": {
        "jira"
    },

    "communication": {
        "communication",
        "communication skills"
    },

    "leadership": {
        "leadership",
        "leadership skills"
    },

    "problem solving": {
        "problem solving",
        "problem-solving"
    },
}


# =========================================================
# NORMALIZE ONE SKILL
# =========================================================

def normalize_skill(skill):
    """
    Convert a skill to its canonical name.

    Example:
        sklearn -> scikit-learn
        powerbi -> power bi
        nodejs -> node.js
    """

    skill = normalize_text(skill)

    if not skill:
        return ""

    for canonical, aliases in SKILL_ALIASES.items():

        if skill == canonical:
            return canonical

        if skill in {
            normalize_text(alias)
            for alias in aliases
        }:
            return canonical

    return skill


# =========================================================
# NORMALIZE SKILL LIST
# =========================================================

def normalize_skills(skills):
    """
    Normalize a list of skills and remove duplicates.
    """

    if not skills:
        return []

    if isinstance(skills, str):

        skills = re.split(
            r"[,;|]",
            skills
        )

    normalized = []

    for skill in skills:

        canonical = normalize_skill(skill)

        if (
            canonical
            and canonical not in normalized
        ):
            normalized.append(canonical)

    return normalized


# =========================================================
# PARSE JOB SKILLS
# =========================================================

def parse_job_skills(job_skills):
    """
    Convert job skills into a normalized list.

    Supports:

        ["Python", "SQL"]

    and:

        "Python, SQL, Flask"
    """

    return normalize_skills(
        job_skills
    )


# =========================================================
# EXTRACT SKILLS FROM TEXT
# =========================================================

def extract_skills_from_text(text):
    """
    Detect known skills directly from text.

    This is useful because some external job sources
    provide skills only inside the description.
    """

    if not text:
        return []

    normalized_text = normalize_text(
        text
    )

    found = []

    # Check longer skills first
    sorted_aliases = sorted(
        SKILL_ALIASES.items(),
        key=lambda item: len(item[0]),
        reverse=True
    )

    for canonical, aliases in sorted_aliases:

        for alias in aliases:

            alias_normalized = normalize_text(
                alias
            )

            if not alias_normalized:
                continue

            pattern = (
                r"(?<!\w)"
                + re.escape(alias_normalized)
                + r"(?!\w)"
            )

            if re.search(
                pattern,
                normalized_text,
                flags=re.IGNORECASE
            ):

                if canonical not in found:
                    found.append(canonical)

                break

    return found


# =========================================================
# SKILL MATCHING
# =========================================================

def calculate_skill_match(
    candidate_skills,
    job_skills,
    job_text=""
):
    """
    Calculate skill compatibility.

    Candidate skills:
        skills extracted from resume

    Job skills:
        skills supplied by external source

    job_text:
        title + description, used to detect additional
        skills when the source does not provide tags.

    Returns:

        {
            "matched_skills": [...],
            "missing_skills": [...],
            "skill_score": 80.0,
            "job_skills": [...]
        }
    """

    candidate_skills = normalize_skills(
        candidate_skills
    )

    job_skills = parse_job_skills(
        job_skills
    )

    # Detect additional skills from title/description
    text_skills = extract_skills_from_text(
        job_text
    )

    for skill in text_skills:

        if skill not in job_skills:
            job_skills.append(skill)

    matched_skills = []
    missing_skills = []

    candidate_set = set(
        candidate_skills
    )

    for skill in job_skills:

        if skill in candidate_set:

            matched_skills.append(
                skill
            )

        else:

            missing_skills.append(
                skill
            )

    if not job_skills:

        skill_score = 0.0

    else:

        skill_score = (
            len(matched_skills)
            /
            len(job_skills)
        ) * 100

    return {

        "matched_skills": matched_skills,

        "missing_skills": missing_skills,

        "skill_score": round(
            skill_score,
            2
        ),

        "job_skills": job_skills
    }


# =========================================================
# TF-IDF + COSINE SIMILARITY
# =========================================================

def calculate_text_similarity(
    candidate_text,
    job_text
):
    """
    Calculate TF-IDF cosine similarity.

    Returns:
        0 to 100
    """

    candidate_text = normalize_text(
        candidate_text
    )

    job_text = normalize_text(
        job_text
    )

    if not candidate_text or not job_text:
        return 0.0

    documents = [
        candidate_text,
        job_text
    ]

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2)
    )

    try:

        matrix = vectorizer.fit_transform(
            documents
        )

        similarity = cosine_similarity(
            matrix[0:1],
            matrix[1:2]
        )[0][0]

        return round(
            float(similarity * 100),
            2
        )

    except ValueError:

        return 0.0


# =========================================================
# JOB ROLE MATCHING
# =========================================================

def calculate_role_match(
    candidate_roles,
    job_title,
    job_description=""
):
    """
    Check whether the candidate's likely job roles
    match the job title/description.

    Returns:
        score from 0 to 100
    """

    candidate_roles = [
        normalize_text(role)
        for role in (candidate_roles or [])
        if normalize_text(role)
    ]

    if not candidate_roles:
        return 0.0

    job_text = normalize_text(
        f"{job_title} {job_description}"
    )

    if not job_text:
        return 0.0

    matched_roles = []

    for role in candidate_roles:

        if role in job_text:

            matched_roles.append(
                role
            )

    if not matched_roles:
        return 0.0

    score = (
        len(matched_roles)
        /
        len(candidate_roles)
    ) * 100

    return round(
        score,
        2
    )


# =========================================================
# KEYWORD MATCHING
# =========================================================

def calculate_keyword_match(
    candidate_keywords,
    job_text
):
    """
    Compare important resume keywords with the job
    title/description.
    """

    candidate_keywords = [
        normalize_text(keyword)
        for keyword in (candidate_keywords or [])
        if normalize_text(keyword)
    ]

    job_text = normalize_text(
        job_text
    )

    if not candidate_keywords or not job_text:
        return 0.0

    matched = 0

    for keyword in candidate_keywords:

        if keyword in job_text:

            matched += 1

    score = (
        matched
        /
        len(candidate_keywords)
    ) * 100

    return round(
        score,
        2
    )


# =========================================================
# FINAL SCORE
# =========================================================

def calculate_final_match_score(
    text_score,
    skill_score,
    role_score=0.0,
    keyword_score=0.0
):
    """
    Calculate the final job match score.

    Weighting:

        45% → TF-IDF similarity
        35% → Skill matching
        15% → Job-role matching
         5% → Keyword matching

    Total = 100%
    """

    final_score = (
        (text_score * 0.45)
        +
        (skill_score * 0.35)
        +
        (role_score * 0.15)
        +
        (keyword_score * 0.05)
    )

    return round(
        final_score,
        2
    )


# =========================================================
# MATCH ONE CANDIDATE WITH ONE JOB
# =========================================================

def match_candidate_to_job(
    candidate,
    job
):
    """
    Compare a candidate resume with one job.

    Candidate may contain:

        text
        cleaned_text
        skills
        experience
        education
        job_roles
        keywords

    Job may contain:

        title
        company
        description
        location
        url
        source
        skills
        salary
    """

    if not candidate:
        candidate = {}

    if not job:
        job = {}

    # -----------------------------------------------------
    # Candidate information
    # -----------------------------------------------------

    candidate_text = candidate.get(
        "cleaned_text"
    ) or candidate.get(
        "text",
        ""
    )

    candidate_skills = candidate.get(
        "skills",
        []
    )

    candidate_roles = candidate.get(
        "job_roles",
        []
    )

    candidate_keywords = candidate.get(
        "keywords",
        []
    )

    # -----------------------------------------------------
    # Job information
    # -----------------------------------------------------

    job_title = job.get(
        "title",
        ""
    )

    job_description = job.get(
        "description",
        ""
    )

    job_skills = job.get(
        "skills",
        []
    )

    # Combine title + description + provided skills
    job_text = " ".join(
        [
            str(job_title or ""),
            str(job_description or ""),
            " ".join(
                str(skill)
                for skill in job_skills
            )
        ]
    )

    # -----------------------------------------------------
    # TF-IDF
    # -----------------------------------------------------

    text_score = calculate_text_similarity(
        candidate_text,
        job_text
    )

    # -----------------------------------------------------
    # Skills
    # -----------------------------------------------------

    skill_result = calculate_skill_match(
        candidate_skills,
        job_skills,
        job_text=job_text
    )

    skill_score = skill_result[
        "skill_score"
    ]

    # -----------------------------------------------------
    # Job role
    # -----------------------------------------------------

    role_score = calculate_role_match(
        candidate_roles,
        job_title,
        job_description
    )

    # -----------------------------------------------------
    # Keywords
    # -----------------------------------------------------

    keyword_score = calculate_keyword_match(
        candidate_keywords,
        job_text
    )

    # -----------------------------------------------------
    # Final score
    # -----------------------------------------------------

    final_score = calculate_final_match_score(
        text_score=text_score,
        skill_score=skill_score,
        role_score=role_score,
        keyword_score=keyword_score
    )

    return {

        "job": job,

        "match_score": final_score,

        "text_similarity": text_score,

        "skill_score": skill_score,

        "role_score": role_score,

        "keyword_score": keyword_score,

        "matched_skills": skill_result[
            "matched_skills"
        ],

        "missing_skills": skill_result[
            "missing_skills"
        ],

        "matched_role": role_score > 0
    }


# =========================================================
# MATCH CANDIDATE WITH MULTIPLE JOBS
# =========================================================

def match_candidate_to_jobs(
    candidate,
    jobs
):
    """
    Match one candidate against multiple jobs.

    Returns a list of complete match results.
    """

    if not jobs:
        return []

    results = []

    for job in jobs:

        try:

            result = match_candidate_to_job(
                candidate,
                job
            )

            results.append(
                result
            )

        except Exception as error:

            print(
                f"[Job Matcher] Error matching job: {error}"
            )

    return results


# =========================================================
# SIMPLE JOB MATCH
# =========================================================

def calculate_job_match(
    candidate_skills,
    job_skills,
    candidate_text="",
    job_description="",
    candidate_roles=None,
    candidate_keywords=None,
    job_title=""
):
    """
    Backward-compatible function.

    Existing Flask code can continue using:

        calculate_job_match(
            candidate_skills,
            job.skills_required
        )

    When more resume information is supplied,
    the complete matching system is used.
    """

    candidate = {

        "text": candidate_text,

        "skills": candidate_skills or [],

        "job_roles": candidate_roles or [],

        "keywords": candidate_keywords or []
    }

    job = {

        "title": job_title,

        "description": job_description,

        "skills": job_skills
    }

    result = match_candidate_to_job(
        candidate,
        job
    )

    return {

        "score": result[
            "match_score"
        ],

        "match_score": result[
            "match_score"
        ],

        "text_similarity": result[
            "text_similarity"
        ],

        "skill_score": result[
            "skill_score"
        ],

        "role_score": result[
            "role_score"
        ],

        "keyword_score": result[
            "keyword_score"
        ],

        "matched_skills": result[
            "matched_skills"
        ],

        "missing_skills": result[
            "missing_skills"
        ]
    }


# =========================================================
# RANKING HELPER
# =========================================================

def sort_match_results(results):
    """
    Sort jobs from highest match score to lowest.

    This is a small helper for testing.
    The dedicated job_ranking.py module will later
    handle the complete ranking system.
    """

    if not results:
        return []

    return sorted(
        results,
        key=lambda item: item.get(
            "match_score",
            0
        ),
        reverse=True
    )

def rank_jobs(results):
    """
    Rank job recommendations based on match score.
    """

    if not results:
        return []

    return sorted(
        results,
        key=lambda job: job.get(
            "match_score",
            0
        ),
        reverse=True
    )