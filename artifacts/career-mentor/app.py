import os
import json
from datetime import datetime
from functools import wraps
from flask import (
    Flask, render_template, request, jsonify, redirect,
    url_for, flash, make_response, abort, session
)
from flask_sqlalchemy import SQLAlchemy
from flask_login import (
    LoginManager, UserMixin, login_user, logout_user,
    login_required, current_user
)
from werkzeug.security import generate_password_hash, check_password_hash
from itsdangerous import URLSafeTimedSerializer, SignatureExpired, BadSignature
from flask_cors import CORS

# ── App config ──────────────────────────────────────────────────────────
app = Flask(__name__)
CORS(app)
app.config['SECRET_KEY'] = os.environ.get('SESSION_SECRET', 'career-mentor-dev-key-2024')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///career_mentor.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.login_message_category = 'info'

# ── Models ───────────────────────────────────────────────────────────────

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    is_verified = db.Column(db.Boolean, default=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    roadmaps = db.relationship('Roadmap', backref='user', lazy=True, cascade='all, delete-orphan')

    def set_password(self, pw):
        self.password_hash = generate_password_hash(pw)

    def check_password(self, pw):
        return check_password_hash(self.password_hash, pw)

    @property
    def roadmap_count(self):
        return len(self.roadmaps)


class Roadmap(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    career_goal = db.Column(db.String(200), nullable=False)
    roadmap_data = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    progress_tasks = db.relationship('TaskProgress', backref='roadmap', lazy=True, cascade='all, delete-orphan')

    def get_data(self):
        return json.loads(self.roadmap_data)

    def get_progress(self):
        data = self.get_data()
        total = sum(len(phase.get('tasks', [])) for phase in data.get('roadmap', []))
        if total == 0:
            return 0, 0, 0
        completed = TaskProgress.query.filter_by(roadmap_id=self.id, is_completed=True).count()
        pct = int((completed / total) * 100)
        return completed, total, pct


class TaskProgress(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    roadmap_id = db.Column(db.Integer, db.ForeignKey('roadmap.id'), nullable=False)
    phase_index = db.Column(db.Integer, nullable=False)
    task_index = db.Column(db.Integer, nullable=False)
    is_completed = db.Column(db.Boolean, default=False)
    completed_at = db.Column(db.DateTime, nullable=True)
    __table_args__ = (
        db.UniqueConstraint('roadmap_id', 'phase_index', 'task_index', name='uq_progress'),
    )


@login_manager.user_loader
def load_user(uid):
    return User.query.get(int(uid))

# ── Token helpers ────────────────────────────────────────────────────────

def generate_token(email):
    s = URLSafeTimedSerializer(app.config['SECRET_KEY'])
    return s.dumps(email, salt='email-verify')

def verify_token(token, expiration=86400):
    s = URLSafeTimedSerializer(app.config['SECRET_KEY'])
    try:
        return s.loads(token, salt='email-verify', max_age=expiration)
    except (SignatureExpired, BadSignature):
        return None

# ── Decorators ───────────────────────────────────────────────────────────

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            abort(403)
        return f(*args, **kwargs)
    return decorated

# ── Career data (fallback) ───────────────────────────────────────────────

CAREER_DATA = {
    "Software Engineer": {
        "summary": "Software Engineering is one of the most in-demand careers globally. This roadmap takes you from zero to job-ready with a structured, hands-on approach.",
        "skills": ["Python", "JavaScript", "Data Structures & Algorithms", "System Design", "Git", "SQL", "REST APIs", "Docker"],
        "certifications": ["AWS Certified Developer", "Google Associate Cloud Engineer", "Meta Backend Developer Certificate", "freeCodeCamp Full Stack"],
        "projects": ["Build a full-stack CRUD web app", "Create a RESTful API with authentication", "Develop a real-time chat application", "Build a CI/CD pipeline with Docker"],
        "interview_tips": ["Practice LeetCode (focus on arrays, strings, trees)", "Study system design (scalability, databases)", "Mock interviews on Pramp or Interviewing.io", "Review STAR method for behavioral questions", "Contribute to open source before interviews"],
        "roadmap": [
            {"phase": "Foundation (0-3 months)", "tasks": ["Learn Python/JavaScript basics", "Understand OOP concepts", "Practice on HackerRank", "Build simple projects"]},
            {"phase": "Intermediate (3-6 months)", "tasks": ["Data structures & algorithms", "Databases & SQL", "Version control with Git", "Build a portfolio project"]},
            {"phase": "Advanced (6-12 months)", "tasks": ["System design fundamentals", "Cloud basics (AWS/GCP)", "Contribute to open source", "Apply for internships/jobs"]},
            {"phase": "Job Ready (12+ months)", "tasks": ["Polish resume & portfolio", "Network on LinkedIn", "Apply broadly & iterate", "Prep for technical interviews"]}
        ]
    },
    "Data Scientist": {
        "summary": "Data Science combines statistics, programming, and domain expertise. This roadmap guides you from Python basics to deploying production ML models.",
        "skills": ["Python", "R", "Machine Learning", "Statistics", "Pandas", "NumPy", "SQL", "Data Visualization", "TensorFlow/PyTorch"],
        "certifications": ["IBM Data Science Professional Certificate", "Google Data Analytics Certificate", "Coursera Machine Learning Specialization", "DataCamp Data Scientist Track"],
        "projects": ["EDA on a Kaggle dataset", "Build a classification model (spam detector)", "Create an interactive dashboard with Tableau/Power BI", "Time series forecasting project"],
        "interview_tips": ["Revise probability & statistics", "Practice SQL queries on mode.com", "Explain ML models in plain English", "Prepare a project walkthrough", "Know your metrics: precision, recall, F1"],
        "roadmap": [
            {"phase": "Foundation (0-3 months)", "tasks": ["Python fundamentals", "Statistics & linear algebra basics", "Learn Pandas & NumPy", "Exploratory data analysis"]},
            {"phase": "Intermediate (3-6 months)", "tasks": ["Machine learning algorithms (scikit-learn)", "Data visualization (Matplotlib, Seaborn)", "SQL for data analysis", "Kaggle competitions"]},
            {"phase": "Advanced (6-12 months)", "tasks": ["Deep learning (TensorFlow/PyTorch)", "Feature engineering", "Model deployment (Flask/FastAPI)", "End-to-end ML projects"]},
            {"phase": "Job Ready (12+ months)", "tasks": ["Build a strong portfolio on GitHub", "Get Kaggle ranking", "Network at data meetups", "Apply & prepare for case studies"]}
        ]
    },
    "Cybersecurity Analyst": {
        "summary": "Cybersecurity is a high-demand, high-impact career protecting digital systems. This roadmap builds your skills from networking fundamentals to ethical hacking.",
        "skills": ["Network Security", "Linux", "Python scripting", "Ethical Hacking", "SIEM tools", "Incident Response", "Cryptography", "Firewalls & IDS"],
        "certifications": ["CompTIA Security+", "CEH (Certified Ethical Hacker)", "CISSP", "Google Cybersecurity Certificate"],
        "projects": ["Set up a home lab with Kali Linux", "Perform a CTF (Capture the Flag) challenge", "Conduct a vulnerability assessment on a test network", "Build a basic intrusion detection system"],
        "interview_tips": ["Know the CIA Triad inside out", "Practice TryHackMe & HackTheBox", "Study common attack vectors (phishing, SQLi, XSS)", "Review NIST and OWASP frameworks", "Demonstrate your home lab experience"],
        "roadmap": [
            {"phase": "Foundation (0-3 months)", "tasks": ["Networking fundamentals (TCP/IP, DNS, HTTP)", "Linux basics", "CompTIA A+ concepts", "Cybersecurity concepts (CIA Triad)"]},
            {"phase": "Intermediate (3-6 months)", "tasks": ["Security+ prep", "Ethical hacking basics (Kali Linux)", "TryHackMe beginner paths", "Python scripting for security"]},
            {"phase": "Advanced (6-12 months)", "tasks": ["CEH or OSCP prep", "SIEM tools (Splunk)", "Penetration testing projects", "Bug bounty programs"]},
            {"phase": "Job Ready (12+ months)", "tasks": ["Get Security+ or CEH certified", "Build a home lab portfolio", "Apply for SOC Analyst roles", "Practice incident response scenarios"]}
        ]
    },
    "AI Engineer": {
        "summary": "AI Engineering is the fastest-growing tech role, building intelligent systems with LLMs, ML pipelines, and neural networks. A highly rewarding and future-proof career.",
        "skills": ["Python", "Machine Learning", "Deep Learning", "NLP", "LLMs & Prompt Engineering", "MLOps", "TensorFlow/PyTorch", "Vector Databases", "APIs"],
        "certifications": ["DeepLearning.AI TensorFlow Developer", "Coursera Deep Learning Specialization", "Hugging Face NLP Course", "AWS Machine Learning Specialty"],
        "projects": ["Build a chatbot with LangChain & OpenAI", "Fine-tune an open-source LLM", "Deploy an ML model as an API", "Create a RAG (Retrieval-Augmented Generation) system"],
        "interview_tips": ["Understand transformer architecture", "Study prompt engineering techniques", "Know MLOps pipelines", "Prepare to discuss tradeoffs in model selection", "Show working AI projects in your portfolio"],
        "roadmap": [
            {"phase": "Foundation (0-3 months)", "tasks": ["Python & math for ML", "ML fundamentals (scikit-learn)", "Neural network basics", "Experiment with pre-built APIs (OpenAI, Gemini)"]},
            {"phase": "Intermediate (3-6 months)", "tasks": ["Deep learning (PyTorch/TensorFlow)", "NLP basics & transformers", "Hugging Face ecosystem", "Build AI-powered apps"]},
            {"phase": "Advanced (6-12 months)", "tasks": ["LLM fine-tuning", "RAG pipelines & vector DBs", "MLOps (Docker, CI/CD for ML)", "LangChain / LangGraph projects"]},
            {"phase": "Job Ready (12+ months)", "tasks": ["Portfolio of AI projects on GitHub", "Publish on HuggingFace", "Contribute to AI open source", "Apply for AI/ML Engineer roles"]}
        ]
    },
    "Digital Marketer": {
        "summary": "Digital Marketing is a creative and data-driven career combining SEO, content, and paid ads to grow businesses online. Perfect for analytical and creative minds.",
        "skills": ["SEO", "Google Analytics", "Social Media Marketing", "Content Writing", "Email Marketing", "Paid Ads (Google/Meta)", "Copywriting", "CRM Tools"],
        "certifications": ["Google Digital Marketing Certificate", "HubSpot Marketing Certification", "Meta Blueprint", "Semrush SEO Certification"],
        "projects": ["Run an SEO audit on a real website", "Launch a social media campaign with analytics", "Build and grow an email newsletter", "Create a Google Ads campaign with a small budget"],
        "interview_tips": ["Know key metrics (CTR, CPA, ROAS, CPC)", "Prepare a campaign case study", "Show data-driven decision making", "Discuss tools you've used (GA4, HubSpot, etc.)", "Bring a portfolio of past campaigns"],
        "roadmap": [
            {"phase": "Foundation (0-3 months)", "tasks": ["Marketing fundamentals", "SEO basics (on-page & off-page)", "Google Analytics setup", "Start a personal blog/brand"]},
            {"phase": "Intermediate (3-6 months)", "tasks": ["Social media strategy", "Email marketing campaigns", "Content marketing", "Google Ads basics"]},
            {"phase": "Advanced (6-12 months)", "tasks": ["Advanced SEO & link building", "Paid social ads (Meta/LinkedIn)", "Marketing automation (HubSpot)", "Analytics & reporting"]},
            {"phase": "Job Ready (12+ months)", "tasks": ["Build a portfolio of campaigns", "Get Google & HubSpot certified", "Freelance to build experience", "Apply for digital marketing roles"]}
        ]
    }
}

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

def get_gemini_client():
    if not GEMINI_API_KEY:
        return None
    try:
        from google import genai
        return genai.Client(api_key=GEMINI_API_KEY)
    except Exception:
        return None

def build_prompt(career_goal):
    return f"""You are an expert career counselor and mentor. A student/job seeker wants to become a {career_goal}.

Generate a comprehensive, personalized career roadmap in JSON format with the following structure:
{{
  "summary": "A 2-3 sentence motivating overview of this career path",
  "skills": ["list of 8 key skills to learn"],
  "certifications": ["list of 4-5 relevant certifications with provider names"],
  "projects": ["list of 4-5 specific project ideas to build portfolio"],
  "interview_tips": ["list of 5 actionable interview preparation tips"],
  "roadmap": [
    {{"phase": "Phase name (timeframe)", "tasks": ["task1", "task2", "task3", "task4"]}},
    {{"phase": "Phase name (timeframe)", "tasks": ["task1", "task2", "task3", "task4"]}},
    {{"phase": "Phase name (timeframe)", "tasks": ["task1", "task2", "task3", "task4"]}},
    {{"phase": "Phase name (timeframe)", "tasks": ["task1", "task2", "task3", "task4"]}}
  ]
}}

Make it practical, specific, and encouraging. Return ONLY valid JSON, no markdown, no extra text."""

def generate_roadmap_data(career_goal):
    client = get_gemini_client()
    if client:
        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=build_prompt(career_goal)
            )
            text = response.text.strip()
            if text.startswith("```"):
                text = text.split("```")[1]
                if text.startswith("json"):
                    text = text[4:]
            result = json.loads(text)
            result["source"] = "ai"
            result["career"] = career_goal
            return result
        except Exception as e:
            app.logger.warning(f"Gemini failed: {e}")

    for key in CAREER_DATA:
        if key.lower() in career_goal.lower() or career_goal.lower() in key.lower():
            result = dict(CAREER_DATA[key])
            result["career"] = key
            result["source"] = "static"
            return result

    return {
        "career": career_goal,
        "source": "generic",
        "summary": f"A general roadmap for becoming a {career_goal}. Customize these steps to fit your specific field.",
        "skills": ["Communication", "Problem Solving", "Domain Knowledge", "Continuous Learning", "Networking", "Time Management", "Technical Writing", "Critical Thinking"],
        "certifications": ["LinkedIn Learning Certificates", "Coursera Specializations", "Google Career Certificates", "Industry-specific credentials"],
        "projects": ["Build a personal portfolio website", "Complete a capstone project in your domain", "Contribute to open source or community projects", "Document your learning journey publicly"],
        "interview_tips": ["Research the company and role thoroughly", "Prepare STAR-format answers", "Practice mock interviews", "Build a strong LinkedIn profile", "Follow up after every interview"],
        "roadmap": [
            {"phase": "Foundation (0-3 months)", "tasks": ["Identify core skills for your role", "Take foundational online courses", "Build a learning schedule", "Join relevant communities"]},
            {"phase": "Intermediate (3-6 months)", "tasks": ["Apply skills in small projects", "Get a mentor or accountability partner", "Start networking on LinkedIn", "Earn a beginner certification"]},
            {"phase": "Advanced (6-12 months)", "tasks": ["Build 2-3 portfolio projects", "Contribute publicly (blog, GitHub, etc.)", "Attend industry events or meetups", "Apply for internships or freelance gigs"]},
            {"phase": "Job Ready (12+ months)", "tasks": ["Polish your resume & portfolio", "Apply to 5-10 roles per week", "Iterate based on feedback", "Negotiate your first offer confidently"]}
        ]
    }

# ── Auth routes ──────────────────────────────────────────────────────────

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm = request.form.get('confirm_password', '')

        if not username or not email or not password:
            flash('All fields are required.', 'error')
            return render_template('signup.html', username=username, email=email)
        if len(username) < 3:
            flash('Username must be at least 3 characters.', 'error')
            return render_template('signup.html', username=username, email=email)
        if len(password) < 6:
            flash('Password must be at least 6 characters.', 'error')
            return render_template('signup.html', username=username, email=email)
        if password != confirm:
            flash('Passwords do not match.', 'error')
            return render_template('signup.html', username=username, email=email)
        if User.query.filter_by(username=username).first():
            flash('Username already taken.', 'error')
            return render_template('signup.html', username=username, email=email)
        if User.query.filter_by(email=email).first():
            flash('An account with this email already exists.', 'error')
            return render_template('signup.html', username=username, email=email)

        is_first = User.query.count() == 0
        user = User(username=username, email=email, is_admin=is_first, is_verified=False)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        token = generate_token(email)
        login_user(user)
        if is_first:
            flash('You are the first user and have been granted admin privileges.', 'success')
        return redirect(url_for('verify_pending'))

    return render_template('signup.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        remember = request.form.get('remember') == 'on'

        user = User.query.filter_by(email=email).first()
        if not user or not user.check_password(password):
            flash('Invalid email or password.', 'error')
            return render_template('login.html', email=email)

        login_user(user, remember=remember)
        next_page = request.args.get('next')
        flash(f'Welcome back, {user.username}!', 'success')
        return redirect(next_page or url_for('dashboard'))

    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been signed out.', 'info')
    return redirect(url_for('index'))


@app.route('/verify-email-pending')
@login_required
def verify_pending():
    if current_user.is_verified:
        return redirect(url_for('dashboard'))
    token = generate_token(current_user.email)
    verify_url = url_for('verify_email', token=token, _external=True)
    return render_template('verify_pending.html', verify_url=verify_url, email=current_user.email)


@app.route('/verify-email/<token>')
def verify_email(token):
    email = verify_token(token)
    if not email:
        flash('Verification link is invalid or has expired.', 'error')
        return redirect(url_for('login'))
    user = User.query.filter_by(email=email).first()
    if user:
        if user.is_verified:
            flash('Your email is already verified! You can log in.', 'info')
        else:
            user.is_verified = True
            db.session.commit()
            login_user(user)
            flash(f'Email verified! Welcome, {user.username}!', 'success')
            return redirect(url_for('dashboard'))
    return redirect(url_for('login'))


@app.route('/resend-verification')
@login_required
def resend_verification():
    if current_user.is_verified:
        flash('Your email is already verified.', 'info')
        return redirect(url_for('dashboard'))
    return redirect(url_for('verify_pending'))

# ── Main routes ──────────────────────────────────────────────────────────

@app.route('/')
def index():
    careers = list(CAREER_DATA.keys())
    return render_template('index.html', careers=careers)


@app.route('/roadmap', methods=['POST'])
def roadmap_api():
    data = request.get_json()
    career_goal = data.get('career_goal', '').strip()
    if not career_goal:
        return jsonify({'error': 'Please provide a career goal.'}), 400
    result = generate_roadmap_data(career_goal)
    return jsonify(result)


@app.route('/save-roadmap', methods=['POST'])
@login_required
def save_roadmap():
    data = request.get_json()
    career_goal = data.get('career_goal', '').strip()
    roadmap_data = data.get('roadmap_data')
    if not career_goal or not roadmap_data:
        return jsonify({'error': 'Missing required data.'}), 400
    rm = Roadmap(
        user_id=current_user.id,
        career_goal=career_goal,
        roadmap_data=json.dumps(roadmap_data)
    )
    db.session.add(rm)
    db.session.commit()
    return jsonify({'success': True, 'roadmap_id': rm.id})


@app.route('/dashboard')
@login_required
def dashboard():
    roadmaps = Roadmap.query.filter_by(user_id=current_user.id).order_by(Roadmap.created_at.desc()).all()
    total_tasks = completed_tasks = 0
    for rm in roadmaps:
        c, t, _ = rm.get_progress()
        completed_tasks += c
        total_tasks += t
    overall_pct = int((completed_tasks / total_tasks) * 100) if total_tasks else 0
    return render_template('dashboard.html',
        roadmaps=roadmaps,
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        overall_pct=overall_pct
    )


@app.route('/roadmap/<int:roadmap_id>')
@login_required
def view_roadmap(roadmap_id):
    rm = Roadmap.query.filter_by(id=roadmap_id, user_id=current_user.id).first_or_404()
    data = rm.get_data()
    progress_records = TaskProgress.query.filter_by(roadmap_id=roadmap_id).all()
    completed_set = {(p.phase_index, p.task_index) for p in progress_records if p.is_completed}
    completed, total, pct = rm.get_progress()

    # Pre-process phases and tasks with explicit indices so the template
    # never needs to rely on nested Jinja2 loop scoping.
    indexed_phases = []
    for ph_idx, phase in enumerate(data.get('roadmap', [])):
        indexed_tasks = []
        for tk_idx, task_name in enumerate(phase.get('tasks', [])):
            indexed_tasks.append({
                'idx': tk_idx,
                'name': task_name,
                'done': (ph_idx, tk_idx) in completed_set,
            })
        indexed_phases.append({
            'idx': ph_idx,
            'phase': phase.get('phase', ''),
            'tasks': indexed_tasks,
        })

    return render_template('roadmap_view.html',
        rm=rm, data=data,
        indexed_phases=indexed_phases,
        completed=completed, total=total, pct=pct
    )


@app.route('/roadmap/<int:roadmap_id>/delete', methods=['POST'])
@login_required
def delete_roadmap(roadmap_id):
    rm = Roadmap.query.filter_by(id=roadmap_id, user_id=current_user.id).first_or_404()
    db.session.delete(rm)
    db.session.commit()
    flash('Roadmap deleted.', 'info')
    return redirect(url_for('dashboard'))


@app.route('/progress/<int:roadmap_id>/update', methods=['POST'])
@login_required
def update_progress(roadmap_id):
    rm = Roadmap.query.filter_by(id=roadmap_id, user_id=current_user.id).first_or_404()
    data = request.get_json()
    phase_idx = data.get('phase_index')
    task_idx = data.get('task_index')
    is_completed = data.get('is_completed', False)

    record = TaskProgress.query.filter_by(
        roadmap_id=roadmap_id, phase_index=phase_idx, task_index=task_idx
    ).first()

    if record:
        record.is_completed = is_completed
        record.completed_at = datetime.utcnow() if is_completed else None
    else:
        record = TaskProgress(
            roadmap_id=roadmap_id,
            phase_index=phase_idx,
            task_index=task_idx,
            is_completed=is_completed,
            completed_at=datetime.utcnow() if is_completed else None
        )
        db.session.add(record)

    db.session.commit()
    c, t, pct = rm.get_progress()
    return jsonify({'success': True, 'completed': c, 'total': t, 'pct': pct})


@app.route('/download-pdf/<int:roadmap_id>')
@login_required
def download_pdf(roadmap_id):
    rm = Roadmap.query.filter_by(id=roadmap_id, user_id=current_user.id).first_or_404()
    data = rm.get_data()
    from pdf_utils import generate_pdf
    pdf_bytes = generate_pdf(data, rm.career_goal)
    response = make_response(pdf_bytes)
    response.headers['Content-Type'] = 'application/pdf'
    fname = ''.join(c if c.isalnum() else '_' for c in rm.career_goal).lower()
    response.headers['Content-Disposition'] = f'attachment; filename="{fname}_roadmap.pdf"'
    return response

# ── Admin routes ─────────────────────────────────────────────────────────

@app.route('/admin')
@login_required
@admin_required
def admin_panel():
    users = User.query.order_by(User.created_at.desc()).all()
    total_roadmaps = Roadmap.query.count()
    total_tasks_done = TaskProgress.query.filter_by(is_completed=True).count()
    total_tasks = TaskProgress.query.count()
    return render_template('admin.html',
        users=users,
        total_roadmaps=total_roadmaps,
        total_tasks_done=total_tasks_done,
        total_tasks=total_tasks
    )


@app.route('/admin/users/<int:user_id>/toggle-admin', methods=['POST'])
@login_required
@admin_required
def toggle_admin(user_id):
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash('You cannot change your own admin status.', 'error')
    else:
        user.is_admin = not user.is_admin
        db.session.commit()
        status = 'granted' if user.is_admin else 'revoked'
        flash(f'Admin access {status} for {user.username}.', 'success')
    return redirect(url_for('admin_panel'))


@app.route('/admin/users/<int:user_id>/delete', methods=['POST'])
@login_required
@admin_required
def admin_delete_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash('You cannot delete your own account from the admin panel.', 'error')
    else:
        username = user.username
        db.session.delete(user)
        db.session.commit()
        flash(f'User "{username}" has been deleted.', 'success')
    return redirect(url_for('admin_panel'))


@app.route('/admin/users/<int:user_id>/toggle-verify', methods=['POST'])
@login_required
@admin_required
def toggle_verify(user_id):
    user = User.query.get_or_404(user_id)
    user.is_verified = not user.is_verified
    db.session.commit()
    status = 'verified' if user.is_verified else 'unverified'
    flash(f'{user.username} marked as {status}.', 'success')
    return redirect(url_for('admin_panel'))

# ── Error handlers ───────────────────────────────────────────────────────

@app.errorhandler(403)
def forbidden(e):
    return render_template('error.html', code=403, msg='Access Denied', detail='You do not have permission to view this page.'), 403

@app.errorhandler(404)
def not_found(e):
    return render_template('error.html', code=404, msg='Page Not Found', detail='The page you are looking for does not exist.'), 404

# ── Init ─────────────────────────────────────────────────────────────────

with app.app_context():
    db.create_all()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
