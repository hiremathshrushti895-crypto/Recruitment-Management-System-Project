"""
Career Classifier
=================

Detects candidate career sector from extracted resume skills.

Example:

Python, SQL, ML
        ↓
IT / Data

AutoCAD, SolidWorks
        ↓
Mechanical

Pharmacology, Clinical Research
        ↓
Pharmacy
"""


# =====================================================
# SECTOR KNOWLEDGE BASE
# =====================================================

SECTOR_KEYWORDS = {


    "IT & Software": [

        "python",
        "java",
        "javascript",
        "sql",
        "machine learning",
        "deep learning",
        "data science",
        "data analysis",
        "flask",
        "django",
        "react",
        "api",
        "docker",
        "cloud",
        "aws"

    ],


    "Mechanical Engineering": [

        "mechanical",
        "autocad",
        "solidworks",
        "catia",
        "cad",
        "ansys",
        "thermodynamics",
        "manufacturing",
        "production"

    ],


    "Civil Engineering": [

        "civil",
        "autocad",
        "staad",
        "construction",
        "structural design",
        "surveying",
        "building design"

    ],


    "Electrical Engineering": [

        "electrical",
        "electronics",
        "embedded",
        "microcontroller",
        "pcb",
        "matlab",
        "vlsi"

    ],


    "Aerospace Engineering": [

        "aerospace",
        "aviation",
        "flight",
        "aerodynamics",
        "propulsion",
        "aircraft"

    ],


    "Medical & Healthcare": [

        "medical",
        "healthcare",
        "clinical",
        "nursing",
        "hospital",
        "biology"

    ],


    "Pharmacy": [

        "pharmacy",
        "pharmacology",
        "drug",
        "clinical research",
        "pharmaceutical",
        "medicine"

    ],


    "Finance": [

        "finance",
        "accounting",
        "banking",
        "investment",
        "excel"

    ]

}


# =====================================================
# NORMALIZE SKILLS
# =====================================================

def normalize_skills(skills):

    if not skills:
        return []


    if isinstance(skills, str):

        skills = skills.split(",")


    return [
        skill.strip().lower()
        for skill in skills
    ]



# =====================================================
# DETECT CAREER SECTOR
# =====================================================

def detect_sector(skills):

    skills = normalize_skills(skills)


    sector_scores = {}


    for sector, keywords in SECTOR_KEYWORDS.items():

        score = 0


        for skill in skills:

            for keyword in keywords:

                if keyword in skill:

                    score += 1


        sector_scores[sector] = score



    best_sector = max(
        sector_scores,
        key=sector_scores.get
    )


    if sector_scores[best_sector] == 0:

        return "General"


    return best_sector



# =====================================================
# GENERATE JOB SEARCH KEYWORDS
# =====================================================

def generate_job_keywords(skills):

    sector = detect_sector(skills)


    keywords = {


        "IT & Software":
        [
            "software developer",
            "python developer",
            "data analyst",
            "machine learning engineer"
        ],


        "Mechanical Engineering":
        [
            "mechanical engineer",
            "design engineer",
            "CAD engineer"
        ],


        "Civil Engineering":
        [
            "civil engineer",
            "structural engineer",
            "site engineer"
        ],


        "Electrical Engineering":
        [
            "electrical engineer",
            "embedded engineer"
        ],


        "Aerospace Engineering":
        [
            "aerospace engineer",
            "aviation engineer"
        ],


        "Medical & Healthcare":
        [
            "healthcare specialist",
            "clinical researcher"
        ],


        "Pharmacy":
        [
            "pharmacist",
            "clinical research associate"
        ],


        "Finance":
        [
            "financial analyst",
            "accountant"
        ]

    }


    return keywords.get(
        sector,
        ["general jobs"]
    )
