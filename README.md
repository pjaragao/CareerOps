# 🚀 CareerOps — AI-Powered Career Automation

<div align="center">

**Automate your job search. Optimize your LinkedIn. Land interviews faster.**

[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)](https://reactjs.org/)
[![TypeScript](https://img.shields.io/badge/TypeScript-007ACC?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)
[![Chrome](https://img.shields.io/badge/Chrome_Extension-4285F4?style=for-the-badge&logo=googlechrome&logoColor=white)](https://developer.chrome.com/docs/extensions/)

</div>

---

## ✨ Features

### 🔌 Browser Extension
- **One-click job capture** from any LinkedIn job page
- **Smart profile import** with multi-page navigation (experience, education, skills)
- **AI-powered extraction** — sends raw page text to backend for structured parsing
- Auto-syncs with backend via REST API

### 🤖 Modular AI Skills Engine
- **Template-driven architecture** using Jinja2 for all AI prompts
- **Isolated Skill folders** (`profile`, `jobs`, `interview`, `analytics`) for easy prompt maintenance
- **Per-task AI model mapping** — assign a model to each task (posts, style, writing, default) via Settings
- **Common rule inheritance** — centralized anti-hallucination and output format rules
- Multi-provider support: **Gemini** (Flash 3.8 and Argon tiers), **NVIDIA NIM**, **Alibaba Cloud**, **Ollama**

### 🧠 Knowledge Base Stack & Workflow
- **High-Fidelity Parsing**: Uses **MarkItDown** to convert PDF, DOCX, and XLSX into clean Markdown, preserving document structure for better AI comprehension.
- **AI-Powered Extraction**: Modular skills analyze raw text to extract professional facts, skills, and structured **STAR Cases** (Situation, Task, Action, Result).
- **Human-in-the-Loop Validation**: A dedicated Validation Wizard allows users to review, edit, and approve AI-extracted data before it enters the knowledge base.
- **Intelligent Consolidation**: Automatically merges and de-duplicates information from multiple sources into a **single source of truth**: one persistent `user_data.md` that every CV, cover letter, outreach message and interview answer is generated from, so nothing the AI writes can drift from your validated history.
- **Dynamic Context Injection**: Grounded AI responses via Jinja2 `{% include %}` — your validated history is automatically injected into interview prep, job matching, and LinkedIn optimization prompts.

### 🧭 Six screens
- **Início** — what to do today: what to approve, drafts to review, comments and invites against targets, applications in progress
- **Automação** — approve, what needs you, what is running, history, answers by email, searches and limits (below)
- **Meu Perfil** — profile data and the two master CVs (Brazil PT / abroad EN), the knowledge base, and the LinkedIn texts in both languages
- **Vagas** — job list and Kanban (Applied → Interview → Offer); per job: tailored CV, cover letter, DM, chat and PDF; interview prep (STAR stories)
- **LinkedIn Copilot** — posts, engagement, prospecting and metrics (below)
- **Configurações** — AI keys/models and the extension install guide

### 📣 LinkedIn Copilot (human-in-the-loop)
- **Two markets, CV 2.0 & Interview Prep 2.0** — Brazil (Portuguese) and abroad/global hubs (English: Forward Deployed AI, Enterprise Agentic/LLM Systems, Evaluation Suites, Production Automation, Data/Backend, and Infrastructure/FP&A Modeling), with upgraded 2.0 master CVs in `config/` structured around the **4 Enterprise Agentic Pillars (12 competencies)** and **Top-Down Precision**, per-job tailored resumes (`cv_archetypes: false`), in-process **WeasyPrint** PDF engine with adaptive 2-page auto-fit & editorial cover letters, **Interview Prep 2.0** (round-mode practice `hr_cto`/`technical_design`/`business_case`, BLUF `top_down_score` + spoken-duration feedback, and FDE preset), and a **mobile-first UI** (bottom nav, swipeable tabs, full-screen mobile sheets)
- **Engagement & 5-archetype comments** — capture posts while browsing or via `✨ Comentário IA`; classifier detects the post's rhetorical pattern (`post_pattern`, `recommended_angle`, `pattern_reason`) and generates 5 distinct archetypes (`insight`, `pergunta`, `contraponto`, `sintese`, `bastidor`) instead of repeating one template, with instant variant switching in the extension and dashboard
- **Prospecting** — capture profiles; AI scores fit and drafts a ≤300-char connection note; track invited → accepted → replied against a weekly target
- **Weekly metrics** — posts, comments and invites counted automatically, plus profile views / impressions / recruiter messages entered from LinkedIn analytics
- **Profile filler 2.0 (EN + PT)** — extension panel *CareerOps · Perfil* on linkedin.com with the benchmark-informed 2.0 headline, About, positions, skills, and projects in both languages (`config/linkedin_profile.json`, built by `international/build_linkedin_profile.py`); click a LinkedIn field, press *Inserir*, review and Save
- **LinkedIn assist (extension)** — `✨ Comentário IA` on every post (drafts and fills the comment box; clicking Publicar marks it done), `🤝 Convite IA` on profiles (scores fit and fills the invite note; clicking Enviar marks it invited), `⭐ Avaliar pessoas da página` on search and My Network (scores everyone visible in one AI call and saves good fits with a ready note)
- **Easy Apply assistant (extension)** — `✨ Preencher com IA` inside LinkedIn's Easy Apply: fills each step from `config/easy_apply.yml` (contact, work authorization, years of experience, salary) and the CV in the job's language; demographic questions and anything unknown are left for you (orange). You review, click Next and Submit; the job is marked applied on submit
- **Line of thought** — every comment and thread reply you send (extension), every published post and every message marked as sent is recorded with its topic, the stance it takes and the request you gave the AI; Copilot → *Linha de pensamento* consolidates them into a list of positions you edit. Every comment, reply, post and DM prompt gets those positions plus the records closest to the subject (and the ones you pin), so everything reads as the same person
- **Networking from the jobs** — Copilot → *Networking*: for every job you applied to, the people who could hire you — the "Meet the hiring team" read from the job page when you import it (📥 CareerOps), otherwise the likely hiring manager and recruiter as a LinkedIn search — each with a connection note (≤300 chars) and a message for after they accept, putting you at their disposal for that job, in the ad's language. Also the hiring team's and the companies' recent posts with the angle to comment, companies to follow and people to follow. Prospects at those companies get a *Mensagem* button
- **Saved topics** — `📌 Salvar tema` on any post stores it as a topic of interest; the Copilot's Posts tab turns it into a post of yours on the same theme (never copying it)
- **AI writing style and models** — Configurações → Estilo e modelos: per kind of text (posts, comments, invites, Easy Apply, CV/cover letter, messages) a preset plus tone, formality, length, emojis, hashtags and extra instructions, or "Ajustar com IA" from a plain-language request; the language always follows the content; comments avoid repeating the post's other comments and your own recent ones. Routine classification, scoring, triage, eligibility, and JSON reviews route to low-token models (Flash Low / Hermes / Haiku), while high-impact writing and tailored CVs use Argon/Flash Medium/Sonnet with automatic fallback when quota runs out
- **Job pages** — `📥 CareerOps` next to LinkedIn's Save (and Save imports automatically); `📥 Importar vagas salvas` on the Job tracker

### 🤖 Autopilot: you approve, the system executes
- **Automação** screen: jobs, comments, connections and follows wait for your approval, on the phone or the computer; the server browser does the rest. Switched off by default (`automation/README.md` has the go-live steps)
- **Risk you accepted**: LinkedIn's rules forbid software that automates activity on the site, so this can get the account limited or restricted. The system keeps to low volumes, one write at a time with a gap between them, and stops everything at any warning. It does not hide what it is: no stealth plugins, fingerprint spoofing, proxies or captcha solving
- **Search & recruiting boards**: daily searches and ATS discovery (`config/job_sources.yml`, including LATAM/remote staffing boards such as Scale Army Careers, Truelogic, Mercor, Turing, Devsu, Toptal alongside Forward Deployed AI, BI/Data Analytics, and FP&A/FinOps leaders) rank high-conversion profiles (Forward Deployed Engineer / AI Solutions / BI / Data Analysis / FP&A) first; compact-context triage reads each ad (score ≥ 70, foreign employers only, eligibility) and no CV or cover letter is generated before you approve
- **Post drafts & approve → publish** — AI writes posts per market from your knowledge base and fresh notes, rotating each market's content pillars; only posts you approve go out through the official LinkedIn API (`w_member_social`), now or at a scheduled time; max posts per day is capped
- **Execution & HITL** — the extension (with 23 ATS portal adapters + iframe scanning) runs first. What it can't finish goes to a Claude/Hydrogen routine (with 45s lease heartbeats, LinkedIn/ATS MCP helpers, and confirmation proof), and human-gated blockers come to you in *Precisa de você* with Live Questions answers, Event Timelines, and a passwordless local/Tailscale **Live CAPTCHA Session (`noVNC`, 1-tap `autoconnect` & touch scaling)** — zero automated CAPTCHA bypassing
- **Never invented, never twice**: salary comes from your floors, an unknown question comes to you, a write is only done once the worker has seen it on the page, and after a crash it looks at the page before anything else
- **Daily email monitor**: reads the mailbox at 07:30, read-only, and records confirmations, rejections and interview invitations per job; the funnel shows whether applying early really brings more interviews in your case
- **NDA guard** (`config/automation.yml`): subjects that never appear in anything sent out, checked when text is written and again before it goes

---

## 🏗️ Architecture

```
Chrome Extension ──▶ FastAPI Backend (Skills + Jinja2) ──▶ PostgreSQL (JSONB)
                          │                   ▲
                    React Dashboard ──────────┘
                          │
                    WeasyPrint (PDF)

Worker (Chromium + the extension) ◀──claims──▶ Backend ◀── Claude routine (host, cron)
```

| Component | Tech | Port |
|-----------|------|------|
| Frontend | React 18 + Vite + TypeScript | 5173 |
| Backend | FastAPI + Python 3.12 + Jinja2 | 8005 |
| Database | PostgreSQL 15 (Supabase/Local) | 5432 |
| AI Engine | SkillService (Modular Templates) | — |
| Parsing Engine | MarkItDown (Markdown) | — |
| PDF Engine | WeasyPrint (in-process) · Gotenberg optional for JS links | — |

---

## 🚀 Quick Start

### Prerequisites
- Docker + Docker Compose
- Supabase (self-hosted or cloud)
- Gemini API key (or another AI provider)
- Chrome browser (for the extension)

### 1. Clone & Configure

```bash
git clone https://github.com/pjaragao/CareerOps.git
cd CareerOps

# Copy and fill environment variables
cp .env.example .env
# Edit .env with your Supabase credentials and AI API keys
```

> Personal data in `config/` (phone, email, resumes) are placeholders or sample content: replace them with your own before using the app.

### 2. Start Services

```bash
# Start the full stack
docker compose up --build -d
```

---

## 🔧 AI Model Routing

Models are chosen **per task**, not per prompt folder, and can be changed in *Settings → Style and models*. Requests go through
an OpenAI-compatible provider layer (Gemini API, NVIDIA NIM, Alibaba Cloud, Ollama, or a local CLI shim); if a configured model
is unavailable it falls back to the default.

| Task | Used for | Default model |
|---|---|---|
| `posts` | generating LinkedIn posts | `gemini-4-argon-high` |
| `style` | AI style adjustment of texts | `gemini-4-argon-medium` |
| `writing` | comments, invites, CV, cover letter, Easy Apply answers | `gemini-3.8-flash-medium` |
| `default` | usual tasks: extraction, scoring, analysis | `gemini-3.8-flash-low` |

Fallbacks when a model fails: `gemini-3.8-flash-high`, then `gemini-flash-latest`.

---

## 📁 Project Structure

```
├── backend/          # FastAPI backend
│   ├── app/
│   │   ├── services/ # Business logic (SkillService, ProfileService...)
│   │   ├── skills/   # 🤖 AI Prompt Templates (.md)
│   │   └── api/      # REST Endpoints
├── frontend/         # React dashboard
├── extension/        # Chrome extension
├── docs/             # Documentation
│   └── SYSTEM.md     # Full technical specification
└── docker-compose.yml
```

> 📖 See [docs/SYSTEM.md](docs/SYSTEM.md) for the complete system architecture and development guidelines.

---

## 🔄 Development

### Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

### Extension
Load the `extension/` folder as an unpacked extension in Chrome.

---

## 📝 Contributing

1. Read `docs/SYSTEM.md` before making changes
2. When adding/removing features, update `docs/SYSTEM.md`
3. Follow the AI prompt guidelines in the system docs
4. Test extension changes on both profile and job pages

---

## 📄 License

Published for portfolio and code-review purposes. All rights reserved; please contact the author before reuse.

---

<div align="center">
  <sub>Built with ❤️ by <b>Paulo Aragão Jr</b> · <a href="https://github.com/pjaragao">GitHub</a> · <a href="https://www.linkedin.com/in/paulojrarj">LinkedIn</a></sub>
</div>
