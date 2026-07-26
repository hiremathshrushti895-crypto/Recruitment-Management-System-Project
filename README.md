# Recruitment Management System (RMS)

A web-based **Recruitment Management System (RMS)** developed using **Python Flask** that simplifies the recruitment process by connecting recruiters and candidates through a structured job application, online assessment, candidate profile, resume, and interview workflow.

---

## 📌 Project Overview

The Recruitment Management System is designed to manage the hiring process digitally.

The system provides separate interfaces for **Recruiters** and **Candidates**.

Recruiters can post jobs, define job requirements, create online tests, view applicants, review candidate profiles, reject candidates, and schedule interviews.

Candidates can create their profile, browse available jobs, apply for jobs, attend online tests when required, view their test results, and proceed through the recruitment process.

The system also includes basic browser-based anti-cheating controls for online assessments.

---

## 🎯 Objectives

* Simplify the recruitment process.
* Provide a centralized platform for recruiters and candidates.
* Allow recruiters to post and manage job openings.
* Allow candidates to maintain a reusable profile.
* Provide online assessments for shortlisted applicants.
* Automatically evaluate online test results.
* Allow recruiters to review candidate information.
* Provide basic anti-cheating controls during online tests.
* Support call and offline interview scheduling.
* Reduce manual effort involved in the initial recruitment process.

---

## ✨ Features

### 👨‍💼 Recruiter Features

* Recruiter registration and login
* Recruiter dashboard
* Post new jobs
* Add job title, description, requirements, and other job details
* Upload job images
* Configure whether an online test is required
* Set test time limit
* Set test cutoff
* Set question limit
* Add MCQ questions
* Manage test questions
* View applicants for posted jobs
* View candidate profiles
* Review candidate information and resume
* Reject candidates
* Schedule **Call Interviews**
* Schedule **Offline Interviews**
* Provide interview date and time
* Provide contact information for call interviews
* Send interview details to candidates

---

### 👩‍🎓 Candidate Features

* Candidate registration and login
* Candidate dashboard
* Create candidate profile
* Edit and update profile information
* Add educational qualification
* Add skills
* Add experience
* Add LinkedIn, GitHub, and portfolio details
* Add profile image
* Add "About" information
* Upload resume
* View available jobs
* View job details
* Apply for jobs
* Take online tests when required by the recruiter
* View test result
* Get qualified/not-qualified status after the test
* Submit profile information to recruiters through the application process
* Receive interview information when an interview is scheduled

---

## 📝 Online Assessment

Recruiters can optionally create an online MCQ test for a job.

The recruiter can configure:

* Time limit
* Cutoff percentage
* Number of questions
* Questions and answer options

When a candidate applies for a job that requires a test:

1. The candidate opens the online test.
2. The candidate answers the MCQ questions.
3. The test is submitted.
4. The system evaluates the answers.
5. The candidate's score is calculated.
6. The candidate receives the test result.
7. The candidate is considered qualified or not qualified based on the configured cutoff.

---

## 🔐 Basic Anti-Cheating Features

The online assessment includes basic browser-level restrictions to discourage cheating.

Implemented controls include:

* Fullscreen mode
* Tab-switch detection
* Copy prevention
* Paste prevention
* Proctoring activity logging

These features provide basic browser security during online assessments.

---

## 👤 Candidate Profile

Candidates create their profile and maintain their information in the system.

The profile contains information such as:

* Qualification
* Skills
* Experience
* LinkedIn profile
* GitHub profile
* Portfolio
* Resume
* Profile image
* About section

The saved profile can be used during job applications instead of entering the same information repeatedly.

---

## 📄 Resume Management

Candidates can upload their resume through the system.

The resume is associated with the candidate profile and can be reviewed by the recruiter during the application process.

The project also includes resume processing functionality using **PyPDF2** for working with PDF resumes.

---

## 📞 Interview Management

After reviewing candidates, recruiters can proceed with interviews.

The system supports:

### Call Interview

The recruiter can select a call interview and provide:

* Interview date
* Interview time
* Recruiter's phone number

The candidate receives the interview information.

### Offline Interview

The recruiter can select an offline interview and provide the required interview date and time/details for the candidate.

---

## 🔄 Recruitment Workflow

The overall application flow is:

```text
                    RECRUITER
                        │
                        ▼
                Register / Login
                        │
                        ▼
                Recruiter Dashboard
                        │
                        ▼
                    Post Job
                        │
                ┌───────┴────────┐
                │                │
             Test Yes          Test No
                │                │
                ▼                │
          Add MCQ Questions      │
                │                │
                └───────┬────────┘
                        │
                        ▼
                 Candidate Applies
                        │
                        ▼
              Candidate Profile
                        │
                 ┌──────┴──────┐
                 │             │
              Test Required?   No Test
                 │             │
                YES            │
                 │             │
                 ▼             │
            Online Test        │
                 │             │
                 ▼             │
              Result            │
                 │             │
          ┌──────┴──────┐       │
          │             │       │
       Qualified     Not Qualified
          │             │
          ▼             ▼
    Continue Hiring    End Process
          │
          └──────┬──────┘
                 │
                 ▼
          Recruiter Reviews
          Candidate Profile
                 │
          ┌──────┴──────┐
          │             │
        Accept        Reject
          │             │
          ▼             ▼
      Interview      Candidate
      Scheduling     Rejected
          │
     ┌────┴─────┐
     │          │
    Call      Offline
     │          │
     ▼          ▼
 Date/Time    Date/Time
 Phone No.    Interview
     │          │
     └────┬─────┘
          │
          ▼
       Candidate
       Receives Details
```

---

## 🛠️ Technologies Used

### Backend

* **Python**
* **Flask**
* **Flask-SQLAlchemy**
* **Werkzeug**

### Database

* **SQLite**
* **SQLAlchemy ORM**

### Frontend

* **HTML**
* **CSS**
* **Bootstrap**
* **JavaScript**
* **Jinja2 Templates**

### Additional Libraries

* **PyPDF2** – PDF resume processing

---

## 🗃️ Database

The project uses **SQLite** as its database.

The main database models include:

* `User`
* `Job`
* `Question`
* `TestResult`
* `Application`
* `ProctoringLog`

### User

Stores candidate/recruiter account information and candidate profile details.

### Job

Stores job information and test configuration such as:

* Job details
* Profile requirement
* Test requirement
* Time limit
* Cutoff
* Question limit
* Fullscreen requirement
* Copy/paste restriction
* Tab-switch limit

### Question

Stores MCQ questions and their answer options for online tests.

### TestResult

Stores candidate assessment results.

### Application

Stores the relationship between candidates and jobs along with application and test status.

### ProctoringLog

Stores basic activity logs related to the online assessment.

---

## 📂 Project Structure

The project follows a Flask application structure similar to:

```text
RMS Project/
│
├── app.py
├── rms.db
│
├── templates/
│   ├── login.html
│   ├── register.html
│   ├── candidate-dashboard.html
│   ├── candidate_profile.html
│   ├── recruiter-dashboard.html
│   ├── post_job.html
│   ├── ...
│
├── static/
│   ├── uploads/
│   ├── css/
│   ├── js/
│   └── ...
│
└── README.md
```

> The exact template and static files may vary depending on the final project version.

---

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone <your-github-repository-url>
```

### 2. Navigate to the Project Folder

```bash
cd rms_project
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

### 4. Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 5. Install Required Packages

```bash
pip install flask flask-sqlalchemy werkzeug PyPDF2
```

### 6. Run the Application

```bash
python app.py
```

### 7. Open the Application

Open the local Flask server shown in the terminal, typically:

```text
http://127.0.0.1:5000/
```

---

## ▶️ How to Use the System

### For Candidates

1. Register an account.
2. Log in as a candidate.
3. Create and save your candidate profile.
4. Open the candidate dashboard.
5. Browse available jobs.
6. Select a suitable job.
7. Apply for the job.
8. If the recruiter has configured an online test, attend the test.
9. View the test result.
10. If qualified, continue with the recruitment process.
11. The recruiter can review the candidate profile and resume.
12. If an interview is scheduled, the candidate receives the interview details.

### For Recruiters

1. Register an account.
2. Log in as a recruiter.
3. Open the recruiter dashboard.
4. Post a job.
5. Configure whether an online test is required.
6. Add MCQ questions if a test is required.
7. View candidates who apply.
8. Review candidate profiles and resumes.
9. Reject candidates when required.
10. Schedule a call or offline interview for selected candidates.
11. Provide interview date, time, and required contact/interview information.
12. Candidate receives the interview details.

---

## 🔒 Authentication

The system provides separate authentication and workflows for:

* Candidates
* Recruiters

User sessions are used to maintain login state and control access to different areas of the application.

Passwords are handled using Werkzeug password hashing utilities.

---

## 🧪 Testing

The complete application flow has been manually tested from beginning to end.

Testing covered major workflows including:

* Candidate registration and login
* Recruiter registration and login
* Candidate profile creation
* Job posting
* Job browsing
* Job application
* Online test
* Test evaluation
* Test result display
* Candidate profile review
* Resume upload
* Candidate rejection
* Call interview scheduling
* Offline interview scheduling
* Interview information flow
* Basic online-test anti-cheating controls

The final project flow was tested to ensure that the implemented features work together correctly.

---

## 🚀 Future Enhancements

Possible future improvements could include:

* Advanced AI-based resume screening
* More advanced AI proctoring
* Email notifications
* Real-time chat between recruiters and candidates
* Advanced recruiter analytics
* Interview calendar integration
* More advanced candidate matching
* Cloud-based deployment
* Improved role-based permissions
* Production-level database configuration

---

## 🎓 Project Purpose

This project was developed as an academic/project-based implementation to demonstrate practical knowledge of:

* Python programming
* Flask web development
* Database management
* SQLAlchemy ORM
* HTML/CSS/Bootstrap
* JavaScript
* Authentication
* CRUD operations
* File uploads
* Online assessment systems
* Basic browser security
* Recruitment workflow automation

---

## 👩‍💻 Author

**Shrushti Hiremath**

Artificial Intelligence & Data Science

---

## 📜 License

This project is developed for educational and project demonstration purposes.
