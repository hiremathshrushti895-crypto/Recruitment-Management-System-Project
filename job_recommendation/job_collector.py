"""
Job Collector
=============

Collects, cleans, validates, and prepares jobs for the
matching and ranking system.

Sources:
1. External jobs -> job_sources.py
2. RMS recruiter jobs -> rms_job_adapter.py

This module does NOT convert external jobs into RMS jobs.

It only combines both sources into one common format so
the matcher and ranker can process them together.
"""

import re

from .job_sources import fetch_all_external_jobs
from .rms_job_adapter import fetch_rms_jobs


# =========================================================
# TEXT CLEANING
# =========================================================

def clean_text(text):
    """
    Clean text by removing unnecessary whitespace.
    """

    if not text:
        return ""

    text = str(text)

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


# =========================================================
# SKILL NORMALIZATION
# =========================================================

def normalize_skills(skills):
    """
    Normalize skills into a unique lowercase list.
    """

    if not skills:
        return []

    if isinstance(skills, str):
        skills = skills.split(",")

    normalized = []

    for skill in skills:

        if not skill:
            continue

        skill = clean_text(skill).lower()

        if (
            skill
            and skill not in normalized
        ):
            normalized.append(skill)

    return normalized


# =========================================================
# PARSE SKILLS
# =========================================================

def parse_skills(skills):
    """
    Convert different skill formats into a clean list.
    """

    if not skills:
        return []

    if isinstance(skills, str):
        skills = skills.split(",")

    return normalize_skills(
        skills
    )


# =========================================================
# CLEAN SINGLE JOB
# =========================================================

def clean_job(job):
    """
    Clean and standardize one job record.

    RMS-specific fields are preserved because they are
    required later when the candidate clicks Apply.
    """

    if not job:
        return None

    cleaned_job = {

        # -------------------------------------------------
        # Common fields
        # -------------------------------------------------

        "title": clean_text(
            job.get(
                "title",
                ""
            )
        ),

        "company": clean_text(
            job.get(
                "company",
                ""
            )
        ),

        "description": clean_text(
            job.get(
                "description",
                ""
            )
        ),

        "location": clean_text(
            job.get(
                "location",
                ""
            )
        ),

        "url": clean_text(
            job.get(
                "url",
                ""
            )
        ),

        "source": clean_text(
            job.get(
                "source",
                ""
            )
        ),

        "skills": parse_skills(
            job.get(
                "skills",
                []
            )
        ),

        "salary": clean_text(
            job.get(
                "salary",
                ""
            )
        ),

        # -------------------------------------------------
        # RMS-specific fields
        # -------------------------------------------------

        "rms_job_id": job.get(
            "rms_job_id"
        ),

        "sector": clean_text(
            job.get(
                "sector",
                ""
            )
        ),

        "has_test": bool(
            job.get(
                "has_test",
                False
            )
        ),

        "require_profile": bool(
            job.get(
                "require_profile",
                False
            )
        ),

        "time_limit": job.get(
            "time_limit"
        ),

        "cutoff": job.get(
            "cutoff"
        ),

        "question_limit": job.get(
            "question_limit"
        ),

        "fullscreen_required": bool(
            job.get(
                "fullscreen_required",
                True
            )
        ),

        "disable_copy_paste": bool(
            job.get(
                "disable_copy_paste",
                True
            )
        ),

        "tab_switch_limit": job.get(
            "tab_switch_limit"
        ),

        "image": clean_text(
            job.get(
                "image",
                ""
            )
        )
    }

    return cleaned_job


# =========================================================
# VALIDATE JOB
# =========================================================

def is_valid_job(job):
    """
    A job is valid if it contains a title OR description.
    """

    if not job:
        return False

    title = clean_text(
        job.get(
            "title",
            ""
        )
    )

    description = clean_text(
        job.get(
            "description",
            ""
        )
    )

    if not title and not description:
        return False

    return True


# =========================================================
# REMOVE DUPLICATE JOBS
# =========================================================

def remove_duplicate_jobs(jobs):
    """
    Remove duplicate jobs.

    Priority:

        1. RMS job ID
        2. URL
        3. title + company + location
    """

    if not jobs:
        return []

    unique_jobs = []

    seen = set()

    for job in jobs:

        if not job:
            continue

        source = clean_text(
            job.get(
                "source",
                ""
            )
        ).lower()

        url = clean_text(
            job.get(
                "url",
                ""
            )
        ).lower()

        rms_job_id = job.get(
            "rms_job_id"
        )

        title = clean_text(
            job.get(
                "title",
                ""
            )
        ).lower()

        company = clean_text(
            job.get(
                "company",
                ""
            )
        ).lower()

        location = clean_text(
            job.get(
                "location",
                ""
            )
        ).lower()

        # -------------------------------------------------
        # RMS jobs
        # -------------------------------------------------

        if (
            source == "rms"
            and rms_job_id is not None
        ):

            identifier = (
                "rms",
                rms_job_id
            )

        # -------------------------------------------------
        # External jobs with URL
        # -------------------------------------------------

        elif title and company:

            identifier = (
                "job",
                title,
                company,
                location
            )

        elif url:

            identifier = (
                "url",
                url
            )
            
        # -------------------------------------------------
        # Fallback
        # -------------------------------------------------

        else:

            identifier = (
                "job",
                source,
                title,
                company,
                location
            )

        if identifier in seen:
            continue

        seen.add(
            identifier
        )

        unique_jobs.append(
            job
        )

    return unique_jobs


# =========================================================
# CLEAN JOB LIST
# =========================================================

def clean_jobs(jobs):
    """
    Clean and validate a complete list of jobs.
    """

    if not jobs:
        return []

    cleaned_jobs = []

    for job in jobs:

        cleaned_job = clean_job(
            job
        )

        if is_valid_job(
            cleaned_job
        ):

            cleaned_jobs.append(
                cleaned_job
            )

    return remove_duplicate_jobs(
        cleaned_jobs
    )


# =========================================================
# COLLECT JOBS FROM BOTH SOURCES
# =========================================================

def collect_jobs(
    resume_data=None,
    location="",
    limit=20,
    Job=None
):
    """
    Collect jobs from:

        1. External job sources
        2. Existing RMS recruiter jobs

    Parameters:

        resume_data:
            Parsed candidate resume information.

        location:
            Candidate preferred location.

        limit:
            Maximum number of jobs returned.

        Job:
            SQLAlchemy Job model from app.py.

    Returns:

        Combined and cleaned list of jobs.
    """

    if not resume_data:

        print(
            "[Job Collector] No resume data provided."
        )

        return []

    all_jobs = []

    # =====================================================
    # 1. EXTERNAL JOBS
    # =====================================================

    try:

        external_limit = max(
            1,
            int(limit)
        )

        external_jobs = fetch_all_external_jobs(
            resume_data=resume_data,
            location=location,
            limit_per_source=external_limit
        )

        if external_jobs:

            all_jobs.extend(
                external_jobs
            )

        print(
            f"[Job Collector] External jobs: "
            f"{len(external_jobs or [])}"
        )

    except Exception as error:

        print(
            f"[Job Collector] External job error: {error}"
        )

    # =====================================================
    # 2. RMS RECRUITER JOBS
    # =====================================================

    if Job is not None:

        try:

            rms_jobs = fetch_rms_jobs(
                Job=Job
            )

            if rms_jobs:

                all_jobs.extend(
                    rms_jobs
                )

            print(
                f"[Job Collector] RMS jobs: "
                f"{len(rms_jobs or [])}"
            )

        except Exception as error:

            print(
                f"[Job Collector] RMS job error: {error}"
            )

    else:

        print(
            "[Job Collector] RMS Job model not provided."
        )

    # =====================================================
    # 3. CLEAN + VALIDATE + DEDUPLICATE
    # =====================================================

    jobs = clean_jobs(
        all_jobs
    )

    # =====================================================
    # 4. FINAL LIMIT
    # =====================================================

    if limit:

        try:

            limit = int(
                limit
            )

            if limit > 0:

                jobs = jobs[:limit]

        except (
            ValueError,
            TypeError
        ):

            pass

    print(
        f"[Job Collector] Total jobs collected: "
        f"{len(jobs)}"
    )

    return jobs


# =========================================================
# SEARCH JOBS
# =========================================================

def search_jobs(
    resume_data=None,
    location="",
    limit=20,
    Job=None
):
    """
    Public function used by the Flask application.

    Searches both external jobs and RMS recruiter jobs.
    """

    return collect_jobs(
        resume_data=resume_data,
        location=location,
        limit=limit,
        Job=Job
    )


# =========================================================
# COMPATIBILITY HELPER
# =========================================================

def collect_external_jobs(
    resume_data=None,
    location="",
    limit=20,
    Job=None
):
    """
    Compatibility helper.

    Despite the old function name, this now returns
    the combined recommendation list.
    """

    return collect_jobs(
        resume_data=resume_data,
        location=location,
        limit=limit,
        Job=Job
    )
