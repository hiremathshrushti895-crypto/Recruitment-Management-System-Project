from flask import Flask, render_template, request, redirect, session, url_for,flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
import os
import re

from PyPDF2 import PdfReader

app = Flask(__name__)
app.secret_key = "rms_secret_key"

# DATABASE
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///rms.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# UPLOAD FOLDER
app.config['UPLOAD_FOLDER'] = 'static/uploads'

db = SQLAlchemy(app)

# ---------------- PASSWORD CHECK ----------------
def is_strong_password(password):
    if len(password) < 7:
        return False

    digits = len(re.findall(r"\d", password))
    symbols = len(re.findall(r"[!@#$%^&*(),.?\":{}|<>]", password))

    return digits >= 2 and symbols >= 1


# ---------------- MODELS ----------------
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    # Basic Information
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), nullable=False)

    phone = db.Column(db.String(20))
    dob = db.Column(db.String(30))
    gender = db.Column(db.String(20))

    address = db.Column(db.String(300))
    city = db.Column(db.String(100))
    state = db.Column(db.String(100))
    country = db.Column(db.String(100))

    qualification = db.Column(db.String(200))
    college = db.Column(db.String(200))

    skills = db.Column(db.Text)
    experience = db.Column(db.Text)

    linkedin = db.Column(db.String(300))
    github = db.Column(db.String(300))
    portfolio = db.Column(db.String(300))

    about = db.Column(db.Text)

    resume = db.Column(db.String(300))
    profile_image = db.Column(db.String(300))
    profile_token = db.Column(db.String(100),unique=True)

class Job(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(300), nullable=False)
    skills_required = db.Column(db.String(200), nullable=False)
    salary = db.Column(db.String(50), nullable=False)
    require_profile = db.Column(db.Boolean, default=False)
 
    image = db.Column(db.String(200))
    sector = db.Column(db.String(100))

    has_test = db.Column(db.Boolean, default=False)
    time_limit = db.Column(db.Integer, default=30)
    cutoff = db.Column(db.Integer, default=70)
    question_limit = db.Column(db.Integer, default=10)
    
    fullscreen_required = db.Column(db.Boolean, default=True)
    disable_copy_paste = db.Column(db.Boolean, default=True)
    tab_switch_limit = db.Column(db.Integer, default=3)


class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey('job.id'))
    question = db.Column(db.String(300))
    option_a = db.Column(db.String(100))
    option_b = db.Column(db.String(100))
    option_c = db.Column(db.String(100))
    option_d = db.Column(db.String(100))
    correct_answer = db.Column(db.String(10))


class TestResult(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer)
    job_id = db.Column(db.Integer)
    score = db.Column(db.Integer)
    status = db.Column(db.String(20))


class Application(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer,db.ForeignKey('user.id'))
    job_id = db.Column(db.Integer,db.ForeignKey('job.id'))
    test_score = db.Column(db.Float,default=0)
    ats_score = db.Column(db.Float,default=0)

    status = db.Column(db.String(50),default="Applied")
    
    interview_type = db.Column(db.String(50))
    interview_message = db.Column( db.String(300))
    interview_date = db.Column(db.String(50))
    interview_time = db.Column(db.String(50))
    recruiter_phone = db.Column(db.String(20))

class ProctoringLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('user.id')
    )

    job_id = db.Column(
        db.Integer,
        db.ForeignKey('job.id')
    )

    tab_switches = db.Column(
        db.Integer,
        default=0
    )

    fullscreen_exits = db.Column(
        db.Integer,
        default=0
    )

    warnings = db.Column(
        db.Integer,
        default=0
    )

    no_face_count = db.Column(
        db.Integer,
        default=0
    )

    multiple_face_count = db.Column(
        db.Integer,
        default=0
    )

    looking_away_count = db.Column(
        db.Integer,
        default=0
    )

    risk_level = db.Column(
        db.String(20),
        default="Low"
    )

def calculate_ats(pdf_path, skills_required):

    reader = PdfReader(pdf_path)

    resume_text = ""

    for page in reader.pages:
        resume_text += page.extract_text() or ""

    resume_text = resume_text.lower()

    if not skills_required:
        return 0

    required_skills = [
        skill.strip().lower()
        for skill in skills_required.split(",")
        if skill.strip()
    ]

    matched = 0

    for skill in required_skills:
        if skill in resume_text:
            matched += 1

    if not required_skills:
        return 0

    score = (matched / len(required_skills)) * 100

    return round(score, 2)
# ---------------- ROUTES ----------------

@app.route('/')
def home():
    return redirect('/register')


# ---------------- REGISTER ----------------

@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        role = request.form['role']


        if User.query.filter_by(email=email).first():
            return render_template(
                'register.html',
                error="User already exists"
            )


        if not is_strong_password(password):
            return render_template(
                'register.html',
                error="Password must be 7+ chars, 2 digits & 1 symbol"
            )


        user = User(
            name=name,
            email=email,
            password=generate_password_hash(password),
            role=role
        )


        db.session.add(user)
        db.session.commit()

        return redirect('/login')


    return render_template('register.html')

# ---------------- LOGIN ----------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            session['role'] = user.role

            if user.role == 'Recruiter':
                return redirect('/recruiter_dashboard')
            return redirect('/candidate_dashboard')

        return "Invalid credentials"

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

# ---------------- DASHBOARDS ----------------
@app.route('/recruiter_dashboard')
def recruiter_dashboard():
    if session.get('role') != 'Recruiter':
        return redirect('/login')

    jobs = Job.query.all()

    job_data = []

    for job in jobs:
        q_count = Question.query.filter_by(job_id=job.id).count()

        job_data.append({
            "job": job,
            "q_count": q_count
        })

    return render_template("recruiter_dashboard.html", job_data=job_data)

@app.route("/job_applicants/<int:job_id>")
def job_applicants(job_id):

    if session.get("role") != "Recruiter":
        return redirect("/login")

    job = Job.query.get_or_404(job_id)

    applications = Application.query.filter_by(job_id=job_id).all()

    return render_template(
        "job_applicants.html",
        job=job,
        applications=applications,
        User=User
    )

@app.route('/call_interview/<int:application_id>', methods=['GET', 'POST'])
def call_interview(application_id):

    application = Application.query.get_or_404(application_id)

    if request.method == "POST":

        application.interview_type = "Call Interview"

        # Interview date
        application.interview_date = request.form.get("date")

        # Get time parts
        hour = request.form.get("hour")
        minute = request.form.get("minute")
        period = request.form.get("period")

        # Combine them into one readable time
        application.interview_time = f"{hour}:{minute} {period}"

        # Recruiter phone
        application.recruiter_phone = request.form.get("phone")

        # Interview message
        application.interview_message = (
            f"You are selected for a call interview on "
            f"{application.interview_date} at "
            f"{application.interview_time}. "
            f"Please contact the recruiter at "
            f"{application.recruiter_phone}."
        )

        db.session.commit()

        return redirect(
            url_for(
                'job_applicants',
                job_id=application.job_id
            )
        )

    return render_template(
        "call_interviews.html",
        application=application
    )

@app.route('/offline_interview/<int:application_id>', methods=['GET','POST'])
def offline_interview(application_id):

    application = Application.query.get(application_id)


    if request.method=="POST":

        application.interview_type="Offline Interview"

        application.interview_date=request.form['date']

        application.interview_time=request.form['time']

        application.interview_message = (
            "You are invited for offline interview."
        )


        db.session.commit()

        return redirect(
            url_for(
                'job_applicants',
                job_id=application.job_id
            )
        )


    return render_template(
        "offline_interviews.html",
        application=application
    )

@app.route('/reject_application/<int:application_id>')
def reject_application(application_id):

    if session.get("role") != "Recruiter":
        return redirect('/login')


    application = Application.query.get_or_404(application_id)

    application.status = "Rejected"

    application.interview_message = (
        "Thank you for applying. The recruiter has decided not to proceed further."
    )

    db.session.commit()

    return redirect(
        url_for(
            'job_applicants',
            job_id=application.job_id
        )
    )

@app.route('/shortlist_application/<int:application_id>')
def shortlist_application(application_id):

    if session.get("role") != "Recruiter":
        return redirect('/login')


    application = Application.query.get_or_404(application_id)

    application.status = "Shortlisted"

    application.interview_message = ("Congratulations! Your profile has been shortlisted by the recruiter.")

    db.session.commit()

    return redirect(url_for('job_applicants',job_id=application.job_id))

@app.route('/select_candidate/<int:application_id>')
def select_candidate(application_id):

    if session.get("role") != "Recruiter":
        return redirect('/login')


    application = Application.query.get_or_404(application_id)


    application.status = "Selected"


    application.interview_message = (
        "Congratulations! You have been selected for this job."
    )


    db.session.commit()


    return redirect(
        url_for(
            'job_applicants',
            job_id=application.job_id
        )
    )

@app.route("/candidate_profile", methods=["GET", "POST"])
def my_candidate_profile():

    if session.get("role") != "Candidate":
        return redirect("/login")

    user = User.query.get_or_404(session["user_id"])

    job_id = request.args.get("job_id")

    if request.method == "POST":

        # Get job_id from hidden form field
        job_id = request.form.get("job_id")

        resume = request.files.get("resume")

        if resume and resume.filename != "":

            filename = secure_filename(resume.filename)

            filepath = os.path.join(
                "static",
                "uploads",
                filename
            )

            resume.save(filepath)

            user.resume = filename

            # Find the application for THIS job
            application = Application.query.filter_by(
                user_id=user.id,
                job_id=job_id
            ).first()

            if application:

                job = Job.query.get(job_id)

                if job and job.skills_required:

                    # Calculate ATS
                    score = calculate_ats(
                        filepath,
                        job.skills_required
                    )

                    # SAVE ATS SCORE
                    application.ats_score = score

            db.session.commit()

        return redirect(url_for("candidate_dashboard"))

    return render_template(
        "candidate_profile.html",
        user=user,
        job_id=job_id,
        recruiter_view=False
    )

# Recruiter viewing candidate profile
@app.route("/candidate_profile/<int:user_id>")
def view_candidate_profile(user_id):

    user = User.query.get_or_404(user_id)

    return render_template(
        "candidate_profile.html",
        user=user,
        recruiter_view=True
    )

@app.route("/edit_profile", methods=["POST"])
def update_profile():

    if session.get("role") != "Candidate":
        return redirect("/login")

    user = User.query.get(session["user_id"])

    user.name = request.form["name"]
    user.phone = request.form["phone"]
    user.dob = request.form["dob"]
    user.gender = request.form["gender"]

    user.address = request.form["address"]
    user.city = request.form["city"]
    user.state = request.form["state"]
    user.country = request.form["country"]

    user.qualification = request.form["qualification"]
    user.college = request.form["college"]

    user.skills = request.form["skills"]
    user.experience = request.form["experience"]

    user.linkedin = request.form["linkedin"]
    user.github = request.form["github"]
    user.portfolio = request.form["portfolio"]

    user.about = request.form["about"]

    # Get job ID from profile form
    job_id = request.form.get("job_id")

    # -----------------------------
    # RESUME UPLOAD + ATS
    # -----------------------------

    resume_file = request.files.get("resume")

    if resume_file and resume_file.filename != "":

        filename = secure_filename(resume_file.filename)

        if not filename.lower().endswith(".pdf"):
            flash("Please upload resume only in PDF format.", "danger")
            return redirect(
                url_for("my_candidate_profile", job_id=job_id)
            )

        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

        filepath = os.path.join(
            app.config['UPLOAD_FOLDER'],
            filename
        )

        resume_file.save(filepath)

        user.resume = filename

        # -----------------------------
        # FIND APPLICATION
        # -----------------------------

        if job_id:

            application = Application.query.filter_by(
                user_id=user.id,
                job_id=int(job_id)
            ).first()

            if application:

                job = Job.query.get(application.job_id)

                # -----------------------------
                # CALCULATE ATS SCORE
                # -----------------------------

                if job and job.skills_required:

                    score = calculate_ats(
                        filepath,
                        job.skills_required
                    )

                    application.ats_score = score

                application.status = "Profile Submitted"

    # Save everything
    db.session.commit()

    flash("Profile saved successfully!", "success")

    return redirect(url_for("candidate_dashboard"))

@app.route('/candidate_dashboard')
def candidate_dashboard():

    if session.get('role') != 'Candidate':
        return redirect('/login')

    sector = request.args.get('sector')

    if sector:
        jobs = Job.query.filter_by(sector=sector).all()
    else:
        jobs = Job.query.all()

    user = User.query.get(session["user_id"])

    applications = Application.query.filter_by(
        user_id=session["user_id"]
    ).all()

    return render_template(
        'candidate_dashboard.html',
        jobs=jobs,
        sector=sector,
        user=user,
        applications=applications
    )

@app.route('/select_sector')
def select_sector():
    if session.get('role') != 'Recruiter':
        return redirect('/login')

    return render_template('select_sector.html')

@app.route("/delete_job/<int:job_id>", methods=["POST"])
def delete_job(job_id):

    job = Job.query.get_or_404(job_id)

    # delete all questions linked to job
    Question.query.filter_by(job_id=job.id).delete()

    db.session.delete(job)
    db.session.commit()

    return redirect(url_for("recruiter_dashboard"))

# ---------------- POST JOB ----------------
@app.route('/post_job/<sector>', methods=['GET', 'POST'])
def post_job(sector):

    if session.get('role') != 'Recruiter':
        return redirect('/login')

    if request.method == 'POST':

        title = request.form['title']
        description = request.form['description']
        skills = request.form['skills']
        salary = request.form['salary']
        require_profile = request.form.get("require_profile")
        require_profile = True if require_profile else False

        has_test = request.form.get('has_test', 'No')
        time_limit = request.form.get('time_limit', 30)
        cutoff = request.form.get('cutoff', 70)
        question_limit = request.form.get('question_limit', 10)
        
        image = request.files.get('image')

        filename = None
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

        if image and image.filename != "":
            filename = secure_filename(image.filename)
            image.save(
                os.path.join(
                    app.config['UPLOAD_FOLDER'],
                    filename
                )
            )

        new_job = Job(
            title=title,
            description=description,
            skills_required=skills,
            salary=salary,
            require_profile=require_profile,
            image=filename,
            sector=sector,
            has_test=True if has_test == "Yes" else False,
            time_limit=int(time_limit),
            cutoff=int(cutoff),
            question_limit=int(question_limit)
        )

        db.session.add(new_job)
        db.session.commit()

        # If recruiter selected test
        if new_job.has_test:
            return redirect(
                url_for(
                    'add_questions',
                    job_id=new_job.id
                )
            )

        return redirect('/recruiter_dashboard')

    return render_template(
        'post_job.html',
        sector=sector
    )
# ---------------- ADD QUESTIONS ----------------
@app.route('/add_questions/<int:job_id>', methods=['GET', 'POST'])
def add_questions(job_id):

    if session.get('role') != 'Recruiter':
        return redirect('/login')

    job = Job.query.get(job_id)

    if not job:
        return "Job not found"

    # COUNT QUESTIONS
    existing_count = Question.query.filter_by(job_id=job_id).count()

    # ---------------- POST REQUEST ----------------
    if request.method == 'POST':

        # ❌ Stop if limit reached
        if existing_count >= job.question_limit:
            return redirect(url_for('finish_questions', job_id=job_id))

        # SAVE QUESTION
        q = Question(
            job_id=job_id,
            question=request.form['question'],
            option_a=request.form['option_a'],
            option_b=request.form['option_b'],
            option_c=request.form['option_c'],
            option_d=request.form['option_d'],
            correct_answer=request.form['correct_answer']
        )

        db.session.add(q)
        db.session.commit()

        # refresh count after insert
        existing_count = Question.query.filter_by(job_id=job_id).count()

        # If limit reached → go to finish page
        if existing_count >= job.question_limit:
            return redirect(url_for('finish_questions', job_id=job_id))

        # Otherwise stay on same page for next question
        return redirect(url_for('add_questions', job_id=job_id))

    # ---------------- GET REQUEST ----------------
    return render_template('add_questions.html',job=job,existing_count=existing_count )
#-----view questions page(manage_questions)---------------

@app.route("/manage_questions/<int:job_id>")
def manage_questions(job_id):

    job = Job.query.get_or_404(job_id)
    questions = Question.query.filter_by(job_id=job.id).all()

    return render_template(
        "manage_questions.html",
        job=job,
        questions=questions
    )

#-----------------finish_questions-----------------------
@app.route('/finish_questions/<int:job_id>')
def finish_questions(job_id):

    if session.get('role') != 'Recruiter':
        return redirect('/login')

    return render_template('recruiter_dashboard.html')

# ---------------- APPLY ----------------
@app.route('/apply/<int:job_id>')
def apply(job_id):

    if session.get('role') != 'Candidate':
        return redirect('/login')

    job = Job.query.get_or_404(job_id)

    # Check if already applied
    existing = Application.query.filter_by(
        user_id=session['user_id'],
        job_id=job.id
    ).first()

    if existing:
        return "You have already applied for this job."

    # Create application
    application = Application(
        user_id=session['user_id'],
        job_id=job.id,
        status="Applied"
    )

    db.session.add(application)
    db.session.commit()

    # If recruiter has added a test
    if job.has_test:
        return redirect(url_for('start_test', job_id=job.id))

    # If no test and recruiter requires profile
    if job.require_profile:
        return redirect(url_for('my_candidate_profile', user_id=session['user_id']))

    # If no test and no profile required
    return redirect(url_for('candidate_dashboard'))

# ---------------- TEST ----------------
@app.route('/test/<int:job_id>')
def start_test(job_id):

    if session.get('role') != 'Candidate':
        return redirect('/login')

    job = Job.query.get(job_id)
    questions = Question.query.filter_by(job_id=job_id).all()

    # INIT PROCTORING SESSION
    session['tab_switches'] = 0
    session['fullscreen_exits'] = 0
    session['warnings'] = 0

    return render_template('test.html',job=job, questions=questions)

#-----------Tab Switching Warning--------------
@app.route('/tab_switch', methods=['POST'])
def tab_switch():

    session['tab_switches'] = session.get('tab_switches', 0) + 1
    session['warnings'] = session.get('warnings', 0) + 1

    return {"warning": session['warnings']}

#-------Fullscreen Exit Warning---------------------------------
@app.route('/fullscreen_exit', methods=['POST'])
def fullscreen_exit():

    session['fullscreen_exits'] = session.get('fullscreen_exits', 0) + 1
    session['warnings'] = session.get('warnings', 0) + 1

    return {"warning": session['warnings']}

# ---------------- COPY/PASTE WARNING ----------------
@app.route('/copy_paste_warning', methods=['POST'])
def copy_paste_warning():

    if session.get('role') != 'Candidate':
        return {"error": "Unauthorized"}, 403

    session['warnings'] = session.get('warnings', 0) + 1

    return {"warning": session['warnings']}

# ---------------- SUBMIT TEST ----------------
@app.route("/submit_test/<int:job_id>", methods=["POST"])
def submit_test(job_id):

    questions = Question.query.filter_by(job_id=job_id).all()

    score = 0
    total = len(questions)
    
    if total == 0:
        return "No questions found for this test"

    for q in questions:
        user_answer = request.form.get(f"q{q.id}")

        if user_answer and q.correct_answer:

            if user_answer.strip().upper() == q.correct_answer.strip().upper():
                score += 1

    percentage = (score / total) * 100 if total > 0 else 0
    
    job = Job.query.get(job_id)
    
    qualified = percentage >= job.cutoff 

    if qualified:
        result = "Qualified"
    else:
        result = "Not Qualified"   

        # Save test score in application table
    application = Application.query.filter_by(
        user_id=session["user_id"],
        job_id=job_id
    ).first()

    print("CURRENT USER:", session["user_id"])
    print("JOB ID:", job_id)

    application = Application.query.filter_by(
        user_id=session["user_id"],
        job_id=job_id
    ).first()

    print("APPLICATION FOUND:", application)

    if application:
        application.test_score = round(percentage, 2)
        application.status = result
        db.session.commit()

    return render_template(
        "result.html",
        score=score,
        total=total,
        percentage=round(percentage,2),
        result=result,
        qualified=qualified,
        job=job
    )
# ---------------- RUN ----------------
if __name__ == '__main__':
    with app.app_context():
        db.create_all()

    app.run(debug=True)