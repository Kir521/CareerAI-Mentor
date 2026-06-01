# CareerAI — AI-Powered Career Mentor

> Get a complete, personalized career roadmap in seconds — powered by Google Gemini AI.

![CareerAI](https://img.shields.io/badge/Powered%20by-Gemini%20AI-blue?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.11-green?style=flat-square)
![Flask](https://img.shields.io/badge/Flask-3.x-lightgrey?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-yellow?style=flat-square)

---

## Overview

**CareerAI** is a full-stack SaaS web application that generates personalized career roadmaps for any profession using Google's Gemini AI. Enter a career goal — like "Data Scientist" or "Cybersecurity Analyst" — and receive a structured, phase-by-phase plan including skills to learn, certifications to earn, projects to build, and interview tips.

Users can create an account, save multiple roadmaps, track their progress task-by-task, and download a professional PDF version of any roadmap.

---

## Features

- **AI-Generated Roadmaps** — Gemini AI produces a complete, phase-by-phase career plan tailored to any role
- **User Authentication** — Secure signup, login, and session management with Flask-Login
- **Email Verification** — Token-based email verification via itsdangerous
- **Save & Revisit** — All generated roadmaps saved to your personal dashboard
- **Progress Tracker** — Check off tasks as you complete them; live progress bar updates via AJAX
- **PDF Download** — Download any roadmap as a clean, formatted PDF (fpdf2)
- **Dark / Light Mode** — Theme toggle with localStorage persistence
- **Mobile Responsive** — Hamburger nav, fluid layouts, full mobile support
- **Admin Panel** — Manage all users: promote/demote admin, toggle verification, delete accounts
- **Quick Pick Chips** — One-click popular career presets to get started instantly

---

## Tech Stack

| Layer | Technology |
|---|---|
| **Backend** | Python 3.11, Flask 3.x, Flask-SQLAlchemy, Flask-Login |
| **Database** | SQLite (via SQLAlchemy ORM) |
| **AI** | Google Gemini 2.5 Flash (`google-genai` SDK) |
| **PDF** | fpdf2 |
| **Auth Tokens** | itsdangerous (URLSafeTimedSerializer) |
| **Frontend** | Vanilla JS, CSS custom properties (dark/light theme) |
| **Fonts** | Inter (Google Fonts) |
| **Hosting** | Replit (proxied via artifact routing) |

---

## Installation

### Prerequisites

- Python 3.11+
- A [Google AI Studio](https://aistudio.google.com/) API key (Gemini)

### Steps

```bash
# 1. Clone the repository
git clone https://github.com/Kir521/CareerAI.git
cd CareerAI

# 2. Navigate to the Flask app
cd artifacts/career-mentor

# 3. Install dependencies
pip install flask flask-sqlalchemy flask-login flask-cors fpdf2 itsdangerous google-genai

# 4. Set environment variables
export GEMINI_API_KEY=your_gemini_api_key_here
export SESSION_SECRET=your_secret_key_here

# 5. Run the app
python app.py
```

The app will be available at `http://localhost:5000`.

---

## Usage

1. **Sign Up** — Create a free account (first account auto-becomes admin)
2. **Generate a Roadmap** — Type any career goal or pick a quick-start chip
3. **Save It** — Click "Save Roadmap" to add it to your dashboard
4. **Track Progress** — Open a saved roadmap and check off tasks as you complete them
5. **Download PDF** — Click the PDF button to save your roadmap locally
6. **Switch Themes** — Use the 🌙/☀️ toggle in the navbar anytime
7. **Admin Panel** — Accessible from the navbar if you have admin privileges

---

## Project Structure

```
artifacts/career-mentor/
├── app.py                  # Main Flask application (routes, models, auth)
├── pdf_utils.py            # PDF generation with fpdf2
├── templates/
│   ├── base.html           # Shared layout, navbar, theme toggle
│   ├── index.html          # Homepage with AI roadmap generator
│   ├── dashboard.html      # User dashboard with saved roadmaps
│   ├── roadmap_view.html   # Roadmap detail with progress tracker
│   ├── login.html          # Login page
│   ├── signup.html         # Signup page
│   ├── admin.html          # Admin panel
│   └── error.html          # Error pages (403, 404, 500)
├── static/
│   ├── css/style.css       # All styles, dark/light theme vars
│   ├── js/main.js          # Theme toggle, AJAX progress, roadmap fetch
│   └── favicon.svg         # SVG favicon
└── instance/
    └── career_mentor.db    # SQLite database (auto-created on first run)
```

---

## Environment Variables

| Variable | Required | Description |
|---|---|---|
| `GEMINI_API_KEY` | Yes | Google AI Studio API key for Gemini 2.5 Flash |
| `SESSION_SECRET` | Yes | Flask secret key for session signing |

---

## Future Improvements

- [ ] **SMTP Email Delivery** — Send real verification and password-reset emails
- [ ] **OAuth Login** — Sign in with Google / GitHub
- [ ] **Roadmap Sharing** — Public share links for roadmaps
- [ ] **AI Chat** — Follow-up questions and clarifications on your roadmap
- [ ] **Job Board Integration** — Match roadmap skills to live job listings
- [ ] **Progress Reminders** — Email/push reminders based on your progress
- [ ] **Team Accounts** — Mentors can track multiple mentees
- [ ] **Export to Notion / Trello** — Push roadmap tasks to external tools
- [ ] **Subscription Tier** — Premium features (unlimited saves, advanced AI models)

---

## License

MIT License — see [LICENSE](LICENSE) for details.

---

<p align="center">Built with ❤️ using Flask + Gemini AI</p>
