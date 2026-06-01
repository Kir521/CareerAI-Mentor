import os
import json
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

def get_gemini_client():
    if not GEMINI_API_KEY:
        return None
    try:
        from google import genai
        return genai.Client(api_key=GEMINI_API_KEY)
    except Exception:
        return None

CAREER_DATA = {
    "Software Engineer": {
        "skills": ["Python", "JavaScript", "Data Structures & Algorithms", "System Design", "Git", "SQL", "REST APIs", "Docker"],
        "certifications": ["AWS Certified Developer", "Google Associate Cloud Engineer", "Meta Backend Developer Certificate", "freeCodeCamp Full Stack"],
        "projects": ["Build a full-stack CRUD web app", "Create a RESTful API with authentication", "Develop a real-time chat application", "Build a CI/CD pipeline with Docker"],
        "interview_tips": ["Practice LeetCode (focus on arrays, strings, trees)", "Study system design (scalability, databases)", "Mock interviews on Pramp or Interviewing.io", "Review STAR method for behavioral questions"],
        "roadmap": [
            {"phase": "Foundation (0–3 months)", "tasks": ["Learn Python/JavaScript basics", "Understand OOP concepts", "Practice on HackerRank", "Build simple projects"]},
            {"phase": "Intermediate (3–6 months)", "tasks": ["Data structures & algorithms", "Databases & SQL", "Version control with Git", "Build a portfolio project"]},
            {"phase": "Advanced (6–12 months)", "tasks": ["System design fundamentals", "Cloud basics (AWS/GCP)", "Contribute to open source", "Apply for internships/jobs"]},
            {"phase": "Job Ready (12+ months)", "tasks": ["Polish resume & portfolio", "Network on LinkedIn", "Apply broadly & iterate", "Prep for technical interviews"]}
        ]
    },
    "Data Scientist": {
        "skills": ["Python", "R", "Machine Learning", "Statistics", "Pandas", "NumPy", "SQL", "Data Visualization", "TensorFlow/PyTorch"],
        "certifications": ["IBM Data Science Professional Certificate", "Google Data Analytics Certificate", "Coursera Machine Learning Specialization", "DataCamp Data Scientist Track"],
        "projects": ["EDA on a Kaggle dataset", "Build a classification model (e.g., spam detector)", "Create an interactive dashboard with Tableau/Power BI", "Time series forecasting project"],
        "interview_tips": ["Revise probability & statistics", "Practice SQL queries on mode.com", "Explain ML models in plain English", "Prepare a project walkthrough"],
        "roadmap": [
            {"phase": "Foundation (0–3 months)", "tasks": ["Python fundamentals", "Statistics & linear algebra basics", "Learn Pandas & NumPy", "Exploratory data analysis"]},
            {"phase": "Intermediate (3–6 months)", "tasks": ["Machine learning algorithms (scikit-learn)", "Data visualization (Matplotlib, Seaborn)", "SQL for data analysis", "Kaggle competitions"]},
            {"phase": "Advanced (6–12 months)", "tasks": ["Deep learning (TensorFlow/PyTorch)", "Feature engineering", "Model deployment (Flask/FastAPI)", "End-to-end ML projects"]},
            {"phase": "Job Ready (12+ months)", "tasks": ["Build a strong portfolio on GitHub", "Get Kaggle ranking", "Network at data meetups", "Apply & prepare for case studies"]}
        ]
    },
    "Cybersecurity Analyst": {
        "skills": ["Network Security", "Linux", "Python scripting", "Ethical Hacking", "SIEM tools", "Incident Response", "Cryptography", "Firewalls & IDS"],
        "certifications": ["CompTIA Security+", "CEH (Certified Ethical Hacker)", "CISSP", "Google Cybersecurity Certificate"],
        "projects": ["Set up a home lab with Kali Linux", "Perform a CTF (Capture the Flag) challenge", "Conduct a vulnerability assessment on a test network", "Build a basic intrusion detection system"],
        "interview_tips": ["Know the CIA Triad inside out", "Practice TryHackMe & HackTheBox", "Study common attack vectors (phishing, SQLi, XSS)", "Review NIST and OWASP frameworks"],
        "roadmap": [
            {"phase": "Foundation (0–3 months)", "tasks": ["Networking fundamentals (TCP/IP, DNS, HTTP)", "Linux basics", "CompTIA A+ concepts", "Cybersecurity concepts (CIA Triad)"]},
            {"phase": "Intermediate (3–6 months)", "tasks": ["Security+ prep", "Ethical hacking basics (Kali Linux)", "TryHackMe beginner paths", "Python scripting for security"]},
            {"phase": "Advanced (6–12 months)", "tasks": ["CEH or OSCP prep", "SIEM tools (Splunk)", "Penetration testing projects", "Bug bounty programs"]},
            {"phase": "Job Ready (12+ months)", "tasks": ["Get Security+ or CEH certified", "Build a home lab portfolio", "Apply for SOC Analyst roles", "Practice incident response scenarios"]}
        ]
    },
    "AI Engineer": {
        "skills": ["Python", "Machine Learning", "Deep Learning", "NLP", "LLMs & Prompt Engineering", "MLOps", "TensorFlow/PyTorch", "Vector Databases", "APIs"],
        "certifications": ["DeepLearning.AI TensorFlow Developer", "Coursera Deep Learning Specialization", "Hugging Face NLP Course", "AWS Machine Learning Specialty"],
        "projects": ["Build a chatbot with LangChain & OpenAI", "Fine-tune an open-source LLM", "Deploy an ML model as an API", "Create a RAG (Retrieval-Augmented Generation) system"],
        "interview_tips": ["Understand transformer architecture", "Study prompt engineering techniques", "Know MLOps pipelines", "Prepare to discuss tradeoffs in model selection"],
        "roadmap": [
            {"phase": "Foundation (0–3 months)", "tasks": ["Python & math for ML", "ML fundamentals (scikit-learn)", "Neural network basics", "Experiment with pre-built APIs (OpenAI, Gemini)"]},
            {"phase": "Intermediate (3–6 months)", "tasks": ["Deep learning (PyTorch/TensorFlow)", "NLP basics & transformers", "Hugging Face ecosystem", "Build AI-powered apps"]},
            {"phase": "Advanced (6–12 months)", "tasks": ["LLM fine-tuning", "RAG pipelines & vector DBs", "MLOps (Docker, CI/CD for ML)", "LangChain / LangGraph projects"]},
            {"phase": "Job Ready (12+ months)", "tasks": ["Portfolio of AI projects on GitHub", "Publish on HuggingFace", "Contribute to AI open source", "Apply for AI/ML Engineer roles"]}
        ]
    },
    "Digital Marketer": {
        "skills": ["SEO", "Google Analytics", "Social Media Marketing", "Content Writing", "Email Marketing", "Paid Ads (Google/Meta)", "Copywriting", "CRM Tools"],
        "certifications": ["Google Digital Marketing Certificate", "HubSpot Marketing Certification", "Meta Blueprint", "Semrush SEO Certification"],
        "projects": ["Run an SEO audit on a real website", "Launch a social media campaign with analytics", "Build and grow an email newsletter", "Create a Google Ads campaign with a small budget"],
        "interview_tips": ["Know key metrics (CTR, CPA, ROAS, CPC)", "Prepare a campaign case study", "Show data-driven decision making", "Discuss tools you've used (GA4, HubSpot, etc.)"],
        "roadmap": [
            {"phase": "Foundation (0–3 months)", "tasks": ["Marketing fundamentals", "SEO basics (on-page & off-page)", "Google Analytics setup", "Start a personal blog/brand"]},
            {"phase": "Intermediate (3–6 months)", "tasks": ["Social media strategy", "Email marketing campaigns", "Content marketing", "Google Ads basics"]},
            {"phase": "Advanced (6–12 months)", "tasks": ["Advanced SEO & link building", "Paid social ads (Meta/LinkedIn)", "Marketing automation (HubSpot)", "Analytics & reporting"]},
            {"phase": "Job Ready (12+ months)", "tasks": ["Build a portfolio of campaigns", "Get Google & HubSpot certified", "Freelance to build experience", "Apply for digital marketing roles"]}
        ]
    }
}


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


@app.route("/")
def index():
    careers = list(CAREER_DATA.keys())
    return render_template("index.html", careers=careers)


@app.route("/api/roadmap", methods=["POST"])
def generate_roadmap():
    data = request.get_json()
    career_goal = data.get("career_goal", "").strip()

    if not career_goal:
        return jsonify({"error": "Please provide a career goal."}), 400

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
            return jsonify(result)
        except Exception as e:
            app.logger.warning(f"Gemini failed, using fallback: {e}")

    matched_key = None
    for key in CAREER_DATA:
        if key.lower() in career_goal.lower() or career_goal.lower() in key.lower():
            matched_key = key
            break

    if matched_key:
        result = dict(CAREER_DATA[matched_key])
        result["career"] = matched_key
        result["source"] = "static"
        result["summary"] = f"Here is your personalized career roadmap for becoming a {matched_key}. This path is designed for students and freshers looking to break into the field with structured learning and hands-on projects."
        return jsonify(result)

    return jsonify({
        "career": career_goal,
        "source": "ai_generic",
        "summary": f"Here is a general roadmap for your goal: {career_goal}. Adapt these steps to your specific domain.",
        "skills": ["Communication", "Problem Solving", "Domain Knowledge", "Continuous Learning", "Networking", "Time Management", "Technical Writing", "Critical Thinking"],
        "certifications": ["LinkedIn Learning Certificates", "Coursera Specializations", "Google Career Certificates", "Industry-specific credentials"],
        "projects": ["Build a personal portfolio website", "Complete a capstone project in your domain", "Contribute to open source or community projects", "Document your learning journey publicly"],
        "interview_tips": ["Research the company and role thoroughly", "Prepare STAR-format answers", "Practice mock interviews", "Build a strong LinkedIn profile", "Follow up after every interview"],
        "roadmap": [
            {"phase": "Foundation (0–3 months)", "tasks": ["Identify core skills for your role", "Take foundational online courses", "Build a learning schedule", "Join relevant communities"]},
            {"phase": "Intermediate (3–6 months)", "tasks": ["Apply skills in small projects", "Get a mentor or accountability partner", "Start networking on LinkedIn", "Earn a beginner certification"]},
            {"phase": "Advanced (6–12 months)", "tasks": ["Build 2–3 portfolio projects", "Contribute publicly (blog, GitHub, etc.)", "Attend industry events or meetups", "Apply for internships or freelance gigs"]},
            {"phase": "Job Ready (12+ months)", "tasks": ["Polish your resume & portfolio", "Apply to 5–10 roles per week", "Iterate based on feedback", "Negotiate your first offer confidently"]}
        ]
    })


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
