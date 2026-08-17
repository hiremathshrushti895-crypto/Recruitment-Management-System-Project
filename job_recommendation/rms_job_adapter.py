"""
RMS Job Adapter
===============

Reads jobs already stored in the RMS database and converts
them into the common dictionary format used by the
job recommendation system.

This module does NOT create or modify RMS jobs.
It only reads existing RMS Job records.
"""


# =========================================================
# CONVERT ONE RMS JOB
# =========================================================

def adapt_rms_job(job):
    """
    Convert one RMS Job database object into the common
    recommendation-system job format.
    """

    if not job:
        return None

    # -----------------------------------------------------
    # Parse skills_required
    # -----------------------------------------------------

    skills = []

    if job.skills_required:
        skills = [
            skill.strip()
            for skill in str(job.skills_required).split(",")
            if skill.strip()
        ]

    # -----------------------------------------------------
    # Create common job format
    # -----------------------------------------------------

    adapted_job = {
        # Common job information
        "title": job.title or "",

        "company": "RMS",

        "description": job.description or "",

        "location": "",

        "url": "",

        "source": "RMS",

        "skills": skills,

        "salary": job.salary or "",

        # -------------------------------------------------
        # RMS-specific information
        # -------------------------------------------------

        "rms_job_id": job.id,

        "sector": job.sector or "",

        "has_test": bool(job.has_test),

        "require_profile": bool(job.require_profile),

        "time_limit": job.time_limit,

        "cutoff": job.cutoff,

        "question_limit": job.question_limit,

        "fullscreen_required": bool(
            job.fullscreen_required
        ),

        "disable_copy_paste": bool(
            job.disable_copy_paste
        ),

        "tab_switch_limit": job.tab_switch_limit,

        "image": job.image or ""
    }

    return adapted_job


# =========================================================
# ADAPT MULTIPLE RMS JOBS
# =========================================================

def adapt_rms_jobs(jobs):
    """
    Convert multiple RMS Job objects into the common
    recommendation-system job format.
    """

    if not jobs:
        return []

    adapted_jobs = []

    for job in jobs:
        adapted_job = adapt_rms_job(job)

        if adapted_job:
            adapted_jobs.append(adapted_job)

    return adapted_jobs


# =========================================================
# FETCH RMS JOBS
# =========================================================

def fetch_rms_jobs(Job, limit=None):
    """
    Fetch jobs directly from the RMS database.

    Job:
        SQLAlchemy Job model from app.py.

    limit:
        Optional maximum number of jobs.
    """

    try:
        query = Job.query

        if limit:
            try:
                limit = int(limit)

                if limit > 0:
                    query = query.limit(limit)

            except (ValueError, TypeError):
                pass

        jobs = query.all()

        return adapt_rms_jobs(jobs)

    except Exception as error:
        print(
            f"[RMS Job Adapter] Error fetching RMS jobs: {error}"
        )

        return []


# =========================================================
# GET ONE RMS JOB
# =========================================================

def get_rms_job(Job, job_id):
    """
    Fetch and adapt one RMS job using its database ID.

    This will be useful later when the candidate clicks
    Apply on an RMS job.
    """

    try:
        job = Job.query.get(int(job_id))

        if not job:
            return None

        return adapt_rms_job(job)

    except Exception as error:
        print(
            f"[RMS Job Adapter] Error fetching RMS job: {error}"
        )

        return None