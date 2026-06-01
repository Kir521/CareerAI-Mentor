---
name: Career Mentor Flask SaaS
description: Architecture decisions and gotchas for the AI Career Mentor Flask app
---

**App location:** `artifacts/career-mentor/app.py` — single-file Flask app (no blueprints).

**DB:** SQLite via Flask-SQLAlchemy. URI `sqlite:///career_mentor.db` stored in `artifacts/career-mentor/instance/career_mentor.db`.

**First user is auto-admin.** Check `User.query.count() == 0` on signup.

**Email verification:** No SMTP configured. Token link shown directly in a flash message (category `verify`) after signup. Users can log in without verifying (banner shown). `/resend-verification` re-generates the link.

**Why:** Replit free tier — no email provider configured. Flash-link approach works for demo/dev.

**PDF:** `fpdf2` via `pdf_utils.py`. `safe()` strips non-latin-1 chars. `pdf.output()` returns bytes.

**Routing:** Proxy routes `/` → Flask port 5000. Express api-server handles `/api`. No conflict.

**Theme:** Dark mode default via `:root` CSS vars. Light mode via `[data-theme="light"]` override. Stored in localStorage.
