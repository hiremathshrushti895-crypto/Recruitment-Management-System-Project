# AI-Powered Recruitment Management System (RMS)

An AI-assisted Recruitment Management System built using Flask that streamlines the entire hiring process, from job posting to candidate selection.

The system enables recruiters to post jobs, conduct online assessments, review applications, schedule interviews, and manage candidates efficiently.

Candidates can create profiles, upload resumes, take online tests, receive ATS scores, view notifications, and explore personalized job recommendations.

---

# Features

## Recruiter Module

### Authentication

- Recruiter registration
- Recruiter login
- Session management

### Job Management

- Post new jobs
- Upload job images
- View all posted jobs
- Manage job listings

### Online Assessment System

- Create MCQ-based tests
- Add questions for each job
- Set time limits
- Define passing scores
- Configure the number of questions

### Candidate Management

- View job applicants
- Review candidate profiles
- Review uploaded resumes
- View ATS scores

### Application Management

- Shortlist candidates
- Reject applications
- Select candidates

### Interview Management

- Schedule call interviews
- Schedule offline interviews
- Send interview notifications

---

## Candidate Module

### Authentication

- Candidate registration
- Candidate login
- Session management

### Profile Management

- Personal information
- Address information
- Educational information
- Skills and experience
- Professional links

### Resume Management

- Upload resumes
- PDF validation
- Resume storage

### Job Applications

- Browse available jobs
- View job descriptions
- Apply for jobs

### Online Test System

- Attempt MCQ tests
- Automatic score calculation
- Pass/fail evaluation

### ATS Resume Screening

- Resume parsing
- Skill extraction
- ATS score generation

### Notifications

- Interview updates
- Shortlisting notifications
- Selection notifications
- Rejection notifications

### AI-Based Job Recommendations

- Resume-based recommendations
- Skill-based matching
- External job recommendations
- Ranked job listings

---

# Anti-Cheating Features

- Full-screen enforcement
- Copy and paste restrictions
- Tab-switch detection
- Test monitoring

---

# ATS Workflow

Candidate Resume (PDF)

↓

PyPDF2 extracts text

↓

Required skills are extracted from the job description

↓

Resume skills are compared with required skills

↓

ATS score is calculated

↓

Recruiters can review ATS scores

---

# Job Recommendation Workflow

Candidate Resume

↓

Resume Parser

↓

Job Collector

↓

Internal RMS Jobs + External Jobs

↓

Skill Matching

↓

Job Ranking

↓

Recommended Jobs

---

# Technology Stack

## Backend

- Python
- Flask

## Frontend

- HTML5
- CSS3
- Bootstrap 5
- JavaScript

## Database

- SQLite
- SQLAlchemy ORM

## Authentication

- Flask Session Management
- Werkzeug

## Resume Processing

- PyPDF2

## Recommendation System

- Rule-based recommendation engine

## File Handling

- Secure file uploads

## Version Control

- Git
- GitHub

## UI Design

- Figma

---

# Project Structure

```
rms_project/

│

├── app.py

├── models.py

├── rms.db

│

├── templates/

│ ├── recruiter_dashboard.html

│ ├── candidate_dashboard.html

│ ├── candidate_profile.html

│ ├── candidate_notifications.html

│ ├── job_applicants.html

│ ├── online_test.html

│ └── ...

│

├── static/

│ ├── uploads/

│ ├── resumes/

│ ├── images/

│ └── ...

│

└── job_recommendation/

├── resume_parser.py

├── job_collector.py

├── job_matcher.py

├── job_ranker.py

├── job_sources.py

└── rms_job_adapter.py
```

---

# Database Models

- User
- Job
- Question
- Application
- TestResult
- ProctoringLog

---

# Installation

## Clone the repository

```bash
git clone <repository_url>
```

## Navigate to the project folder

```bash
cd rms_project
```

## Create a virtual environment

```bash
python -m venv .venv
```

## Activate the virtual environment

### Windows

```bash
.venv\Scripts\activate
```

### Linux/macOS

```bash
source .venv/bin/activate
```

## Install dependencies

```bash
pip install -r requirements.txt
```

## Run the application

```bash
python app.py
```

---

# Future Enhancements

- Email notifications
- AI-powered resume analysis
- TF-IDF-based job matching
- Machine learning recommendations
- Resume keyword highlighting
- Recruiter analytics dashboard
- Candidate ranking system
- Video interview integration
- Cloud database support

---

# Screenshots

- Login page
- Recruiter dashboard
- Candidate dashboard
- Job posting page
- Online test page
- ATS score page
- Candidate profile page
- Job recommendation page
- Notification page

(Add screenshots here.)

---

# Author

Shrushti Hiremath

Final-Year Artificial Intelligence and Data Science Student

KLE College of Engineering and Technology, Chikodi

LinkedIn:
https://www.linkedin.com/in/srushti-hiremath-615b3835a

GitHub:
https://github.com/hiremathshrushti895-crypto