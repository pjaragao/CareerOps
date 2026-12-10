# CareerOps — System Architecture & Development Guide

> **Last Updated**: 2026-10-31
> **Maintainer**: @pjaragao
> **Rule**: This document MUST be updated whenever features are added, removed, or modified.

---

## 1. System Overview

CareerOps is an AI-powered career automation platform that helps users:
- Import LinkedIn job postings and profile data via a browser extension
- Generate ATS-optimized resumes and cover letters using a **Modular AI Skills Engine**
- Evaluate and score jobs against the user's career goals
- Prepare for interviews with STAR+R story generation
- **Build a Knowledge Base** from uploaded documents (PDF, DOCX) via **MarkItDown**
- **Deep Context Engine**: Injects validated results/STAR cases into all AI flows ([docs/AI_CONTEXT_ENGINE.md](AI_CONTEXT_ENGINE.md))
- Optimize their LinkedIn profile with AI-powered suggestions
- Track applications through a Kanban board

### Architecture Diagram

```
┌─────────────────┐     ┌──────────────────────────────────┐     ┌──────────────────┐
│  Chrome Extension│────▶│  FastAPI Backend (:8005)         │────▶│  PostgreSQL (DB) │
│  (content.js)   │     │  SkillService (Jinja2 Templates) │     │  (JSONB Storage) │
└─────────────────┘     └────────────────┬─────────────────┘     └──────────────────┘
        │                                │
        │                   ┌────────────▼────────────┐
        └───────────────────▶  React Frontend (:5173) │
                            │  /frontend/src/          │
                            └────────────┬────────────┘
                                         │
                            ┌────────────▼────────────┐
                            │  WeasyPrint (HTML→PDF)  │
                            │  (in-process, adaptive) │
                            └─────────────────────────┘
```

### Technology Stack

| Layer | Technology | Port |
|-------|-----------|------|
| Frontend | React 18 + TypeScript + Vite (mobile-first) | 5173 |
| Backend | FastAPI (Python 3.12, `lifespan`) | 8005 |
| Database | PostgreSQL 15 (Supabase/Local) | 5432 |
| AI Engine | **SkillService** (Jinja2 + Modular Prompts) | N/A |
| PDF Engine | **WeasyPrint** (in-process, optional Gotenberg fallback) | N/A |
| Extension | Chrome Manifest V3 | N/A |

---

## 2. Project Structure

```
linkedin_resume/
├── backend/                    # FastAPI (v2) — Primary backend
│   ├── app/
│   │   ├── api/                # Route handlers
│   │   ├── db/
│   │   │   └── session.py      # DB connection factory
│   │   ├── skills/             # AI Skills (Modular .md Prompts)
│   │   │   ├── common/         # Shared constraints & rules
│   │   │   ├── profile/        # LinkedIn optimization skills
│   │   │   ├── onboarding/     # Document parsing & resume optimization
│   │   │   ├── knowledge/      # Aggregated context generation
│   │   │   ├── jobs/           # Evaluation & ATS skills
│   │   │   ├── interview/      # STAR+R & question generation
│   │   │   └── analytics/      # Skill gaps & career insights
│   │   ├── services/
│   │   │   ├── ai_service.py       # Multi-provider AI abstraction
│   │   │   ├── skill_service.py    # Skill execution engine (Jinja2)
│   │   │   ├── interview_service.py # Refactored Interview skills
│   │   │   ├── job_service.py       # Job DB operations
│   │   │   ├── pdf_service.py       # Gotenberg PDF generation
│   │   │   ├── profile_service.py   # DB-only profile operations
│   │   │   └── document_service.py  # MarkItDown + Knowledge Base management
│   ├── scripts/                # Utility scripts (e.g. migration)
│   └── main.py
│
├── frontend/                   # React + Vite app — five screens (App.tsx)
│   └── src/
│       ├── pages/Home.tsx           # Início: today's actions
│       ├── pages/Profile.tsx · DocumentRepository.tsx · LinkedInTexts.tsx   # Meu Perfil tabs
│       ├── pages/JobBoard.tsx · Interview.tsx   # Vagas tabs
│       ├── pages/LinkedInCopilot.tsx
│       └── pages/Settings.tsx · InstallExtension.tsx   # Configurações tabs
│
├── extension/                  # Chrome Extension (Manifest V3)
│   ├── content.js              # Job and profile import (one page at a time)
│   ├── profile_filler.js       # "CareerOps · Perfil" panel on linkedin.com
│   ├── linkedin_assist.js      # AI comment on posts, connect-without-note on profiles (also opened from the app), scoring of listed people (user clicks send)
│   ├── background.js           # Sync to backend + "Enviar ao CareerOps Copilot" menu
│   ├── popup.html              # Import button
│   (download zip is built on the fly by GET /api/linkedin-copilot/extension/download)
│
├── linkedin-jobs/.env(.example) # Environment file used by docker-compose (the legacy Flask app was removed)
```

---

## 3. Data Flow

### 3.1 Job Import (via Extension)

**Individual**: LinkedIn Page → Extension extracts DOM → Background.js POSTs to `/api/jobs/import-extension`.
Bulk capture and search-strategy automation were removed: the extension only reads the page the user is on.

### 3.3 AI Onboarding & Knowledge Injection

1. **Upload**: User uploads PDF/DOCX → `DocumentService` converts to Markdown via **MarkItDown**.
2. **Extract**: `onboarding/process_document.md` skill extracts structured facts.
3. **Validate**: User reviews and approves findings in the UI.
4. **Aggregate**: `knowledge/compile_knowledge.md` builds `user_data.md` (Knowledge Base).
5. **Inject**: Other skills (`interview`, `jobs`, `profile`) include `common/user_context.md` which pulls from the Knowledge Base via the **Deep Context Engine**.

### 3.3.1 Two markets, CV 2.1 & Interview Prep 2.0

The profile targets **Brazil** (Portuguese: applied AI/FDE, infrastructure, sanitation engineering, financial modeling) and **abroad / multinational hubs** (English: Forward Deployed AI Engineering, Enterprise LLM & Agentic Systems, Evaluation Suites, Production Automation, Backend/Data Platform, and Infrastructure/FP&A Modeling). Master CVs live in `config/` (mounted into the container): `resume_en.md` (international — FDE, Enterprise Agentic AI & Finance), `resume_pt.md` (Brazil), and `resume_en_generic.md`. `ProfileService.get_resume_base(lang)` reads them; `/api/profile/resume?lang=en|pt` edits them; CV 2.1 skills (`common/cv_recruiter_rules.md`, `common/cv_evidence_rules.md`, `jobs/resume.md`, `jobs/cv_review.md`, `jobs/cover_letter.md`, `resumes/improve.md`) enforce **Dual-Audience 2-Layer prose** ("plain business/product capability first -> technical mechanism + 1-2 headline metrics second"), **zero orphan internal benchmark/table/bot names** in `Skills` or unexplained bullets, **single-discipline skill buckets**, **one cohesive topic per bullet**, **role-calibrated technical depth** (reserving deep post-training/kernel acronyms strictly for Post-Training/Research JDs), and **clean architectural prose** across the 4 Enterprise Agentic Pillars (`CentralOps` 16 MCP RPCs, expanding operational WhatsApp ERP assistant with `UUID v5` idempotency, custom domain-specific evaluation benchmarks raising strict accuracy `49% -> 94%`, deterministic post-validators `0/149`, observability, circuit breakers, smart model routing, and US$100M+ Top-50 Brazilian corporate group modeling under NDA) without cross-job frozen `cv_archetypes` (`cv_archetypes: false` in `config/automation.yml`). `cover_cache` keys on company + role title + language, `cv_autofix` normalizes contact/links cleanly without mutating Portuguese nouns, `trim_once` trims older roles first, and `PDFService` renders PDFs in-process via **WeasyPrint** with adaptive 2-page auto-fit typography (`9.4pt -> 8.6pt`), dedicated editorial cover letter styling, HTML escaping, and selectable UTF-8 text (Gotenberg remains optional for JS job-link scraping in `job_link_service.py`). Live noVNC uses loopback/Tailscale passwordless access by default (`VNC_NOPW=true` in `docker-compose.yml` + `autoconnect=true&resize=scale` in `settings.novnc_url()`). The frontend provides a mobile-first layout (bottom nav bar, swipeable `.tab-bar`, full-screen mobile sheets, responsive tables). Interactive Interview Prep 2.0 (`InterviewService` + `api/interview.py` + `pages/Interview.tsx`) supports round-calibrated practice (`round_type`: `general`, `hr_cto`, `technical_design`, `business_case`), a one-click FDE Enterprise Agents preset, BLUF Top-Down scoring (`top_down_score` & `estimated_spoken_seconds`), and bilingual playbooks (`docs/interview_prep_wizhire_FDE.md` + `.pdf`).

### 3.4 LinkedIn Copilot

Tables (`migrations_v7.sql`): `linkedin_posts`, `linkedin_engagement`, `linkedin_prospects`, `linkedin_auth`, `linkedin_oauth_states`, `linkedin_metrics_weekly`.
Code: `api/linkedin_copilot.py` → `services/linkedin_copilot_service.py` (+ `services/linkedin_api_service.py` for OAuth and posting); skills in `skills/linkedin/` (posts use `ai_model_optimizer`, comments/notes `ai_model_outreach`); UI `pages/LinkedInCopilot.tsx`.

1. **Posts**: generate for a market (`br` in Portuguese or `intl` in English, each with its own audience and pillars; `migrations_v9.sql` adds `market`) (`linkedin/post_drafts.md`) → `draft` → user approves (optionally with a time) → `approved` → published by the API (button, or the 60-s scheduler started in `main.py`) → `published`. Editing an approved post sends it back to `draft`; publishing claims the row first (`approved → published`) so a post never goes out twice; failures go to `failed` with the error; `LINKEDIN_MAX_POSTS_PER_DAY` caps the rate.
2. **OAuth**: `/api/linkedin-copilot/oauth/start` → LinkedIn consent (`openid profile w_member_social`) → `/oauth/callback` validates the one-time `state`, stores the 60-day token and the member URN, redirects to the UI.
3. **Engagement / prospects**: the extension's context menu or post assistant (`extension/linkedin_assist.js` + `services/linkedin_copilot_service.py`) captures posts and drafts 5 distinct comment archetypes (`insight`, `pergunta`, `contraponto`, `sintese`, `bastidor`; legacy names normalized via `LEGACY_ANGLE_MAP`). `skills/linkedin/engagement_comment.md` + `skills/common/comment_context.md` classify the post's rhetorical pattern (`post_pattern`, `recommended_angle`, `pattern_reason`, stored in `linkedin_engagement` via `migrations_v26.sql`) to select the sharpest non-repetitive angle instead of defaulting to one template, with variant chips and instant switching in `LinkedInCopilot.tsx` and `Automation.tsx`. `AutomationService.sync_proposals()` syncs up to 40 open comment proposals (prioritizing posts from the last 7 days and refreshing edited drafts) and `AutomationService.inbox()` partitions proposals per kind (`apply <= 200`, others `<= 50`) so job proposals never starve comments, connections, or follows; `POST /automation/approve-batch` accepts up to 500 IDs (chunked by 100 in `Automation.tsx`).
4. **Profile filler 2.0**: `GET /api/linkedin-copilot/profile-copy` serves `config/linkedin_profile.json` (EN + PT, generated by `international/build_linkedin_profile.py`, which enforces LinkedIn's field limits, deduplicates skills, and excludes anti-vanity/NDA terms — upgraded to 2.0 Top-Down FDE/Agentic AI + CFO positioning informed by WizHire benchmark profiles in `international/linkedin_en.md`). `extension/profile_filler.js` shows a shadow-DOM panel on linkedin.com; *Inserir* writes into the last focused field (native value setter + input/change events); the user saves on LinkedIn.
4b. **Post links** (`linkedin_assist.js` `postUrn`, `urn_bridge.js`): a saved post's link comes from, in order, the HTML (data-urn/data-id, `/feed/update/` and `/posts/…-activity-…` links), React's props (first post id on the way up from the post's first buttons; an id already given to another post is refused — a deeper props walk was tried and returned other posts' ids), LinkedIn's own request right after you click Comment/Publicar on that post (fetch/XHR seen by the bridge; two different ids in the 4-s window are dropped), and the page address on a single-post page. Group posts use `urn:li:groupPost:<group>-<id>`. When all fail, `_save_inspiration` matches the post by its opening text (`_text_key`), so saving it again fills the link instead of duplicating it; `GET /inspirations/missing-links` + `PATCH /inspirations/{id}/link` let the extension fill it when the post shows up on any LinkedIn page, and `set_post_link` copies it to the same post's comment-queue item and line-of-thought records.
5. **Metrics**: weekly counts from the tables + manual LinkedIn analytics in `linkedin_metrics_weekly`; day/week boundaries use `APP_TIMEZONE`.
6. **Line of thought** (`migrations_v12.sql`, applied on startup by `linkedin_voice_service.ensure_schema`, which also backfills sent comments and published posts): `linkedin_voice` holds what you sent (comment, reply, message, post) or wrote (position), with topic, stance and your request to the AI; `ref` keeps one row per sent text (`comment:<hash of post>`, `message:<prospect id>`, `post:<id>`). Comments are recorded when a queue item goes to `done`, by `reconcile_engagement` and by the "Você comentou" theme; replies by the extension on LinkedIn's send (`POST /voice`). The consolidated profile lives in `app_ai_settings` (`voice_profile`, skill `linkedin/voice_profile.md`). Templates call `{{ line_of_thought(text) }}` (`SkillService`): profile + pinned rows + the 6 rows with the highest weighted word overlap (topic ×3, stance/request ×2, text).
7. **Networking** (`linkedin_networking_service.py`, `linkedin/networking_plan.md`, table `linkedin_networking_plans`): one AI call over up to 18 jobs (applied/interviewing/offer, then the last 45 days) → `contacts` (per pursued job: hiring-team members by name, else the likely hiring manager/recruiter as a people search; each with `note` ≤300 and `message`, in the ad's language), `companies`, `follow` and `posts` (per hiring company: the hiring team's `/recent-activity/all/` and a content search for the quoted company name, sorted by date, plus the angle). Named contacts are kept only when they match a hiring-team member or a prospect at that company. The extension sends `hiringTeam` (found by the "Meet the hiring team" heading) with `/jobs/import-extension`; `save_hiring_team` stores it in `job_listings.hiring_team_json` and adds the people as prospects (`segment = hiring_team`). `POST /prospects/{id}/message` (only for people at the company of one of your jobs, `job_ties`) drafts a connection note or, once connected, a DM (`linkedin/prospect_message.md`); `/message/sent` stores it (`message_draft`, `message_sent_at`) and in the line of thought.

### 3.5 Autopilot (you approve, the system executes)

Tables (`migrations_v15.sql`): `automation_state` (one row: mode, account kind, halted lanes, ramp), `automation_actions`, `automation_events`, `automation_runs`, `automation_limits`, `automation_answers`, `job_searches`, `job_email_events`. Code: `api/automation.py` → `services/automation_service.py`, `services/job_search_service.py`, `services/email_monitor_service.py`; worker in `automation/worker/`; extension in `linkedin_assist.js` section 8 (managed mode, only when the worker set `careeropsManaged` in `chrome.storage`); routine in `automation/claude_runner/run.py`; screen `pages/Automation.tsx`. Go-live steps: `automation/README.md`.

1. **Access** (`core/auth.py`): `X-CareerOps-Token`. The approver (you) decides; the worker only claims and reports, and can never approve. A role with no token configured refuses everything. Other sites' pages are refused by Origin on these routes and on post approve/publish.
2. **States**: `proposed → approved → (review_docs) → queued → running_ext → verifying → done`. Elsewhere: `escalated → running_claude`, `needs_user`, `awaiting_confirm`, `unknown_outcome`, `discarded`, `rejected`, `expired`, `cancelled`. Approving freezes the payload (`payload_hash`); a difference at claim time refuses it.
3. **Claim** (`AutomationService.claim`): the only way anything starts. Under a lock on the state row it checks mode, halted lanes, the window, the gap between writes, windows per lane, the limit of each kind at the current ramp step, the hash and the content guard. `unknown_outcome` comes first and only looks at the page.
4. **Never twice**: the extension reports `executed`, the worker opens the page and calls `verify`. Clicked but not seen: one more look, then `needs_user`, never a second click. Crash or lost lease: `unknown_outcome`.
5. **Final click** (`_allow_final`): an application needs mode `live` + main account + `allow_final_submit` + env `AUTOMATION_ALLOW_FINAL_SUBMIT`; anything else goes up to the last screen and reports a dry run. A test account only comments on or invites `test_account.allowed_targets`. An `executed` report with no permission halts everything. The first CVs wait for your reading (`review_cv_left`) and the first submissions for your click (`confirm_submit_left`).
6. **Failures & observability** (`escalate`, `Housekeeping`): `CLAUDE_CODES` go to the routine (one attempt, `claude.per_day` excluding `deferred`/`provider_error`/free Hermes runs), `HALT_CODES` stop the LinkedIn lanes and lower the ramp, `DISCARD_CODES` end it, everything else comes to you with an expandable Event Timeline (`Automation.tsx`). `safety.py` inspects pages first; ATS CAPTCHAs call `SiteService.record_block`, and the Live CAPTCHA Session (`noVNC`, `NeedsYouTab` controls + Live Questions banner via `/api/automation/live-questions`) handles human-solved CAPTCHAs without automated bypassing.
7. **Search, Discovery & Lower-Token Routing**: `schedule_reads` queues LinkedIn search rounds prioritizing `ia` (Forward Deployed AI / AI Solutions / Applied AI / Agentic Systems), `dados` (BI / Power BI / Data Analysis / Analytics Engineering), `financas` (FP&A / Financial Modeling / FinOps), and `nicho` (Infrastructure Finance); `config/job_sources.yml` includes recruiting/staffing & LATAM-remote ATS boards (including Ashby boards `Scale Army Careers`, `truelogic`, `mercor`, `turing`, `devsu`, `toptal`, plus Forward Deployed AI & BI/FP&A leaders) alongside zero-AI pre-filtering (`discovery/filters.py` affinity bonuses for Forward Deployed AI & BI/FP&A). `triage_tick()` (`JobSearchService.triage_pending`, `jobs/eligibility.md`, `jobs/triage.md`) runs on its own 60s loop (`main._triage`) using compact candidate digests (~1,200 chars) and head+tail JD slicing (`compact_jd`, 4,500/5,000 chars). Routine classification, batch prospect scoring (`linkedin/prospect_batch.md`), and JSON reviews (`jobs/cv_review.md`, `resumes/ats_review.md`, `linkedin/easy_apply.md`) route to low-token/cheap models (`default` Flash Low / Hermes or `claude-haiku-5-5` via `SkillService.FORM_SKILLS`), reserving heavier writing models strictly for final prose and tailor-made documents.
8. **Company sites & ATS Adapters** (`jobs.external_apply`): `ats` lane opens a clean browser (23 ATS adapters + iframe scanning in `automation/worker/ats_adapters.py`; `ATS_SLOTS` defaults to `2`; race-free `AtsAuthService.get_or_create_account`). `apply_copilot.js` handles React segmented button groups, React-Select dropdowns, and iframe form bridging; Hydrogen/Claude expose `CareerOpsMcpServer` helpers (`careerops_lookup_answer`, `careerops_write_answer`, `careerops_ask_candidate`), capture `confirmation_proof`, and `verify.py` retries hydrated LinkedIn Applied badges and honors confirmation proofs.
9. **Claude routine**: cron on the host, so credentials never enter a container. Browser tools (`@playwright/mcp`) + safe `CareerOpsMcpServer` helpers only, no arbitrary shell/files, no tokens. `audit` inspects every tool call; going off target halts the lane. Saying "done" leads to `verify.py` checking the page (`confirmation_proof` fallback supported).
10. **Salary and years** (`LinkedInCopilotService._salary_answer`, `_facts`, `FormMapper`): salary comes from `config/easy_apply.yml` floors; `AutomationService._deterministic_answer` delegates to `FormMapper` (`years` matched before `remote`, skipping `None` values). Total years count from `career_start_year`.
11. **Content guard** (`services/content_guard.py`, `config/automation.yml`): `SkillService.OUTGOING_SKILLS` get the rule in the prompt, one rewrite if the answer breaks it, then refusal. Checked again at approval, at claim and when a job's PDF is served.
12. **Email monitor**: `EXAMINE` + `BODY.PEEK` only. Filter without AI, one AI reading with no tools per message, `job_email_events` keeps a summary and a quote. The first read only suggests; status changes need `email.auto_status`. `funnel` compares by age of the ad at application.

---

## 4. Feature Parity: v1 (Flask) vs v2 (FastAPI)

| Feature | v1 (Legacy) | v2 (Modern) | Status |
|---------|-------------|-------------|--------|
| Job Evaluation | `job_evaluator.py` | `job_evaluation_service.py` | ✅ Migrated |
| Interview Stories | `job_evaluator.py` | `interview_service.py` | ✅ Migrated |
| Customizable Prompts | `profile_prompts.py`| `app/skills/` (Jinja2) | ✅ Migrated |
| Profile Storage | `profile.yml` (YAML) | PostgreSQL (JSONB) | ✅ Migrated |
| Resume HTML Template | `resume_template.py`| `pdf_service.py` | ✅ Migrated |
| PDF via Gotenberg | `resume_generator.py`| `pdf_service.py` | ✅ Migrated |
| Scrapers (Playwright) | Server-side | Browser-side (Extension) | ✅ Modernized |
| Auto-Apply | `auto_applier.py` | Extension + AI Chat | ✅ Modernized |

---

## 5. Development Workflow Rules

### 5.1 Documentation & Workflow Rule

> [!IMPORTANT]
> **MANDATORY**: Whenever you add, remove, or significantly modify a feature, you MUST follow the [docs/WORKFLOW.md](WORKFLOW.md) steps and update:
> 1. This file (`docs/SYSTEM.md`)
> 2. `README.md`
> 3. Task status in `task.md`
> 4. **Extensive Investigation**: Always use the methodology in [docs/DEBUGGING_GUIDE.md](DEBUGGING_GUIDE.md) for troubleshooting.

### 5.2 Extension-First Policy and Autopilot

The backend itself never drives a browser. Everything that happens on a page happens through the Extension, in your browser or in the worker's (`automation/`), so there is one implementation of each action. The rules live only in `automation_service.py`.

LinkedIn's rules forbid software that automates activity on the site. The Autopilot exists by the owner's decision, with that risk accepted (2026-10-31). Keep it honest: every action needs your approval; no stealth, fingerprint spoofing, proxies or captcha solving; any warning stops the lane until you turn it on again; a test account never submits an application.


---

## 6. Docker Deployment

### v2 Stack (Primary)
```bash
docker compose -f docker-compose.v2.yml up --build -d
```
Includes: FastAPI, React (Vite), Gotenberg, PostgreSQL.
