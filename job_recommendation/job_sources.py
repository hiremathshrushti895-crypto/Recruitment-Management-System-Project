"""
Job Sources
===========

Collects jobs from external, accessible job sources.

Flow:

resume_parser.py
        ↓
resume_data
        ↓
build_search_queries()
        ↓
external job sources
        ↓
normalize job records
        ↓
remove duplicates
        ↓
return jobs

This module DOES NOT decide whether a candidate should apply.
"""

import requests
import re

from .career_classifier import generate_job_keywords
# =========================================================
# COMMON JOB FORMAT
# =========================================================

def create_job_record(
    title="",
    company="",
    description="",
    location="",
    url="",
    source="",
    skills=None,
    salary=""
):
    """
    Convert a job into one standard format.
    """

    return {
        "title": str(title or "").strip(),
        "company": str(company or "").strip(),
        "description": str(description or "").strip(),
        "location": str(location or "").strip(),
        "url": str(url or "").strip(),
        "source": str(source or "").strip(),
        "skills": skills or [],
        "salary": str(salary or "").strip()
    }


# =========================================================
# API REQUEST HELPER
# =========================================================

def make_api_request(
    url,
    params=None,
    headers=None,
    timeout=20
):
    """
    Safely make a GET request.

    Returns:
        JSON data if successful
        None if request fails
    """

    try:

        response = requests.get(
            url,
            params=params,
            headers=headers,
            timeout=timeout
        )

        response.raise_for_status()

        return response.json()

    except requests.exceptions.RequestException as error:

        print(
            f"[Job Sources] Request failed: {error}"
        )

        return None

    except ValueError:

        print(
            "[Job Sources] Response was not valid JSON."
        )

        return None


# =========================================================
# TEXT HELPERS
# =========================================================

def normalize_text(text):
    """
    Normalize text for comparison/search.
    """

    if not text:
        return ""

    text = str(text).lower()

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


def clean_list(values):
    """
    Clean a list of strings and remove duplicates.
    """

    if not values:
        return []

    result = []

    for value in values:

        if not value:
            continue

        value = str(value).strip()

        if not value:
            continue

        if value.lower() not in [
            item.lower()
            for item in result
        ]:

            result.append(value)

    return result


# =========================================================
# BUILD SEARCH QUERIES FROM RESUME
# =========================================================

def build_search_queries(resume_data):
    """
    Build multiple useful job-search queries from
    parsed resume information.

    Expected resume_data:

    {
        "skills": [...],
        "experience": [...],
        "education": [...],
        "job_roles": [...],
        "keywords": [...]
    }

    Returns:
        list of search queries
    """

    if not resume_data:
        return []

    job_roles = clean_list(
        resume_data.get(
            "job_roles",
            []
        )
    )

    skills = clean_list(
        resume_data.get(
            "skills",
            []
        )
    )

    keywords = clean_list(
        resume_data.get(
            "keywords",
            []
        )
    )

    queries = []

    # -----------------------------------------------------
    # 1. Job roles
    # -----------------------------------------------------

    for role in job_roles[:5]:

        if role not in queries:
            queries.append(role)

    # -----------------------------------------------------
    # 2. Role + skills
    # -----------------------------------------------------

    for role in job_roles[:3]:

        if skills:

            query = (
                f"{role} "
                f"{' '.join(skills[:3])}"
            )

            queries.append(query)

    # -----------------------------------------------------
    # 3. Skills fallback
    # -----------------------------------------------------

    if not queries and skills:

        for skill in skills[:5]:

            queries.append(
                f"{skill} developer"
            )

    # -----------------------------------------------------
    # 4. Keyword fallback
    # -----------------------------------------------------

    if not queries and keywords:

        queries.append(
            " ".join(keywords[:5])
        )

    # -----------------------------------------------------
    # Remove duplicates
    # -----------------------------------------------------

    final_queries = []

    seen = set()

    for query in queries:

        query = " ".join(
            str(query).split()
        ).strip()

        normalized = query.lower()

        if (
            query
            and normalized not in seen
        ):

            seen.add(normalized)

            final_queries.append(query)

    return final_queries[:10]


# =========================================================
# SOURCE 1 — ARBEITNOW
# =========================================================

def fetch_jobs_from_arbeitnow(
    query="",
    location="",
    limit=20
):
    """
    Fetch jobs from Arbeitnow.

    Arbeitnow provides a public job-search API.
    """

    api_url = (
        "https://www.arbeitnow.com/api/job-board-api"
    )

    data = make_api_request(
        api_url
    )

    if not data:
        return []

    jobs = []

    results = data.get(
        "data",
        []
    )

    query_normalized = normalize_text(
        query
    )

    location_normalized = normalize_text(
        location
    )

    for item in results:

        title = item.get(
            "title",
            ""
        )

        description = item.get(
            "description",
            ""
        )

        company = item.get(
            "company_name",
            ""
        )

        job_location = item.get(
            "location",
            ""
        )

        url = item.get(
            "url",
            ""
        )

        tags = item.get(
            "tags",
            []
        )

        if not isinstance(tags, list):
            tags = []

        # -------------------------------------------------
        # Searchable content
        # -------------------------------------------------

        searchable_text = normalize_text(
            f"{title} "
            f"{description} "
            f"{' '.join(tags)}"
        )

        # -------------------------------------------------
        # Query filtering
        # -------------------------------------------------

        if query_normalized:

            query_words = [
                word
                for word in query_normalized.split()
                if len(word) > 2
            ]

            if query_words:

                matched_words = sum(
                    1
                    for word in query_words
                    if word in searchable_text
                )

                # At least one search term must match
                if matched_words == 0:
                    continue

        # -------------------------------------------------
        # Location filtering
        # -------------------------------------------------

        if location_normalized:

            job_location_normalized = normalize_text(
                job_location
            )

            if (
                location_normalized
                not in job_location_normalized
            ):

                continue

        # -------------------------------------------------
        # Create standardized job
        # -------------------------------------------------

        jobs.append(
            create_job_record(
                title=title,
                company=company,
                description=description,
                location=job_location,
                url=url,
                source="Arbeitnow",
                skills=tags,
                salary=""
            )
        )

        if len(jobs) >= limit:
            break

    return jobs


# =========================================================
# SOURCE 2 — REMOTIVE
# =========================================================

def fetch_jobs_from_remotive(
    query="",
    location="",
    limit=20
):
    """
    Fetch remote jobs from Remotive public API.

    Remotive provides remote job listings through
    its public API.
    """

    api_url = (
        "https://remotive.com/api/remote-jobs"
    )

    params = {}

    if query:
        params["search"] = query

    data = make_api_request(
        api_url,
        params=params
    )

    if not data:
        return []

    jobs = []

    results = data.get(
        "jobs",
        []
    )

    query_normalized = normalize_text(
        query
    )

    location_normalized = normalize_text(
        location
    )

    for item in results:

        title = item.get(
            "title",
            ""
        )

        company = item.get(
            "company_name",
            ""
        )

        description = item.get(
            "description",
            ""
        )

        job_location = item.get(
            "candidate_required_location",
            ""
        )

        url = item.get(
            "url",
            ""
        )

        salary = item.get(
            "salary",
            ""
        )

        category = item.get(
            "category",
            ""
        )

        tags = item.get(
            "tags",
            []
        )

        if not isinstance(tags, list):
            tags = []

        searchable_text = normalize_text(
            f"{title} "
            f"{description} "
            f"{category} "
            f"{' '.join(tags)}"
        )

        # -------------------------------------------------
        # Query filtering
        # -------------------------------------------------

        if query_normalized:

            query_words = [
                word
                for word in query_normalized.split()
                if len(word) > 2
            ]

            if query_words:

                matched_words = sum(
                    1
                    for word in query_words
                    if word in searchable_text
                )

                if matched_words == 0:
                    continue

        # -------------------------------------------------
        # Location filtering
        # -------------------------------------------------

        if location_normalized:

            job_location_normalized = normalize_text(
                job_location
            )

            if (
                location_normalized
                not in job_location_normalized
                and "worldwide"
                not in job_location_normalized
            ):

                continue

        jobs.append(
            create_job_record(
                title=title,
                company=company,
                description=description,
                location=job_location,
                url=url,
                source="Remotive",
                skills=tags,
                salary=salary
            )
        )

        if len(jobs) >= limit:
            break

    return jobs


# =========================================================
# REMOVE DUPLICATE JOBS
# =========================================================

def remove_duplicate_jobs(jobs):
    """
    Remove duplicate job listings.

    Uses:
        URL
    or:
        title + company
    """

    unique_jobs = []

    seen = set()

    for job in jobs:

        title = normalize_text(
            job.get(
                "title",
                ""
            )
        )

        company = normalize_text(
            job.get(
                "company",
                ""
            )
        )

        url = normalize_text(
            job.get(
                "url",
                ""
            )
        )

        identifier = (
            url
            if url
            else f"{title}|{company}"
        )

        if not identifier:
            continue

        if identifier in seen:
            continue

        seen.add(identifier)

        unique_jobs.append(job)

    return unique_jobs


# =========================================================
# FETCH ONE QUERY FROM ALL SOURCES
# =========================================================

def fetch_jobs_for_query(
    query="",
    location="",
    limit_per_source=20
):
    """
    Search all configured external sources
    using one query.
    """

    jobs = []

    # -----------------------------------------------------
    # Arbeitnow
    # -----------------------------------------------------

    try:

        arbeitnow_jobs = fetch_jobs_from_arbeitnow(
            query=query,
            location=location,
            limit=limit_per_source
        )

        jobs.extend(
            arbeitnow_jobs
        )

    except Exception as error:

        print(
            f"[Arbeitnow] Error: {error}"
        )

    # -----------------------------------------------------
    # Remotive
    # -----------------------------------------------------

    try:

        remotive_jobs = fetch_jobs_from_remotive(
            query=query,
            location=location,
            limit=limit_per_source
        )

        jobs.extend(
            remotive_jobs
        )

    except Exception as error:

        print(
            f"[Remotive] Error: {error}"
        )

    return remove_duplicate_jobs(
        jobs
    )

    # -----------------------------------------------------
    # Adzuna
    # -----------------------------------------------------

    try:

        adzuna_jobs = fetch_jobs_from_adzuna(
            query=query,
            location=location,
            limit=limit_per_source
        )

        jobs.extend(
            adzuna_jobs
        )

    except Exception as error:

        print(
            f"[Adzuna] Error: {error}"
        )


    # -----------------------------------------------------
    # Jooble
    # -----------------------------------------------------

    try:

        jooble_jobs = fetch_jobs_from_jooble(
            query=query,
            location=location,
            limit=limit_per_source
        )

        jobs.extend(
            jooble_jobs
        )

    except Exception as error:

        print(
            f"[Jooble] Error: {error}"
        )


    # -----------------------------------------------------
    # Muse
    # -----------------------------------------------------

    try:

        muse_jobs = fetch_jobs_from_muse(
            query=query,
            location=location,
            limit=limit_per_source
        )

        jobs.extend(
            muse_jobs
        )

    except Exception as error:

        print(
            f"[Muse] Error: {error}"
        )


    return remove_duplicate_jobs(
        jobs
    )

# =========================================================
# FETCH JOBS USING COMPLETE RESUME
# =========================================================

def fetch_all_external_jobs(
    resume_data=None,
    location="",
    limit_per_source=5
):
    """
    Fetch jobs using information extracted from
    the candidate resume.

    Pipeline:

        resume_data
             ↓
        build_search_queries()
             ↓
        multiple job searches
             ↓
        Arbeitnow + Remotive
             ↓
        remove duplicates
             ↓
        return jobs
    """

    if not resume_data:
        return []

    # -----------------------------------------------------
    # Build multiple queries
    # -----------------------------------------------------

    queries = build_search_queries(
        resume_data
    )

    if not queries:
        return []

    # -----------------------------------------------------
    # Search all queries
    # -----------------------------------------------------

    all_jobs = []

    for query in queries:

        print(
            f"[Job Sources] Searching: {query}"
        )

        jobs = fetch_jobs_for_query(
            query=query,
            location=location,
            limit_per_source=limit_per_source
        )

        all_jobs.extend(
            jobs
        )

    # -----------------------------------------------------
    # Remove duplicates
    # -----------------------------------------------------

    all_jobs = remove_duplicate_jobs(
        all_jobs
    )

    # -----------------------------------------------------
    # Return collected jobs
    # -----------------------------------------------------

    return all_jobs