from resume_parser import analyze_resume
from job_matcher import match_candidate_to_job


resume = analyze_resume(
    "sample_resume.pdf"
)


job = {

"title":"Python Developer",

"description":
"""
Looking for Python Flask developer
with SQL, Pandas and Machine Learning
experience.
""",

"skills":[
"Python",
"Flask",
"SQL",
"Pandas",
"Machine Learning"
]

}


result = match_candidate_to_job(
    resume,
    job
)


print(result)