"""Verification suite for CV 2.0, Interview Prep 2.0, WizHire FDE docs, and LinkedIn Profile 2.0."""
import asyncio
import io
import json
import re
from pathlib import Path

from pypdf import PdfReader

from app.services import content_guard
from app.services.cv_autofix import autofix
from app.services.cv_review_service import ats_issues, quick_issues
from app.services.interview_service import InterviewService
from app.services.pdf_service import PDFService
from app.services.skill_service import SkillService

ROOT = Path(__file__).resolve().parents[2]

CV_FILES = [
    ROOT / "config" / "resume_en.md",
    ROOT / "config" / "resume_en_generic.md",
    ROOT / "config" / "resume_pt.md",
    ROOT / "docs" / "cv_wizhire_FDE_sao_paulo.md",
]

FORBIDDEN_VANITY_OR_CLAIMS = (
    "homelab",
    "self-hosted",
    "team of one",
    "side project",
    "95k lines",
    "48 containers",
    "10,000 concurrent",
    "10k concurrent",
    "(estimate)",
)

FORBIDDEN_RAW_SYNTAX = (
    "...",
    "begin read only",
    "--no-kv-unified",
    "ungrounded_price",
    "stock_contradiction",
    "discount_not_allowed",
)

ORPHAN_INTERNAL_NAMES = (
    "cetrabench",
    "s2-bench100",
    "ai.runs",
    "ai.model_routes",
    "sie joy",
    "siê joy",
    "mr irrelevant",
)


def test_cv_and_interview_v2_templates_render_round_type_and_four_pillars():
    resume_prompt = asyncio.run(
        SkillService.render_prompt(
            "jobs/resume.md",
            {
                "job_title": "Forward Deployed Engineer",
                "company": "Acme AI",
                "lang_name": "English",
                "job_description": "Build autonomous agents with evals and guardrails.",
                "resume_base": "BASE",
                "max_chars": 5600,
                "orientation": "",
            },
        )
    )
    assert "Forward Deployed Engineer (FDE)" in resume_prompt
    assert "Dual-Audience 2-Layer prose" in resume_prompt
    assert "No orphan internal names" in resume_prompt or "zero orphan internal benchmark" in resume_prompt
    for tmpl in ("common/cv_evidence_rules.md", "jobs/resume.md", "jobs/cover_letter.md"):
        src = (ROOT / "backend" / "app" / "skills" / tmpl).read_text(encoding="utf-8")
        assert "BEGIN READ ONLY" not in src and "--no-kv-unified" not in src, f"Raw syntax leaked in {tmpl}"
    recruiter_rules = (ROOT / "backend" / "app" / "skills" / "common" / "cv_recruiter_rules.md").read_text(encoding="utf-8")
    assert "no raw code/CLI leakage" in recruiter_rules
    assert "Dual-Audience 2-Layer Bullets" in recruiter_rules
    assert "No orphan internal names" in recruiter_rules
    assert "Role-calibrated technical depth" in recruiter_rules

    questions_prompt = asyncio.run(
        SkillService.render_prompt(
            "interview/questions.md",
            {
                "count": 6,
                "lang_name": "English",
                "job_title": "Forward Deployed Engineer",
                "job_description": "Enterprise AI Agents",
                "profile_summary": "SUMMARY",
                "round_type": "technical_design",
            },
        )
    )
    assert 'round_type = "technical_design"' in questions_prompt
    assert "15-20m MVP scoping" in questions_prompt

    eval_prompt = asyncio.run(
        SkillService.render_prompt(
            "interview/evaluate_answer.md",
            {
                "question": "How do you prevent duplicate writes?",
                "answer": "We use UUID v5 idempotency keys.",
                "job_title": "Forward Deployed Engineer",
                "round_type": "business_case",
            },
        )
    )
    assert "Round Mode: business_case" in eval_prompt
    assert "top_down_score" in eval_prompt
    assert "estimated_spoken_seconds" in eval_prompt


def test_interview_service_passes_round_type_with_backward_compatibility(monkeypatch):
    seen = []

    async def fake_run(path, context, response_format="json"):
        seen.append((path, context))
        if path == "interview/questions.md":
            return {"questions": [{"text": "Q?", "category": "technical", "intent": "idempotency"}]}
        return {"score": 9, "top_down_score": 9, "estimated_spoken_seconds": 45, "feedback": "Tight", "improved_answer": "BLUF", "tips": []}

    from app.services.profile_service import ProfileService

    monkeypatch.setattr(SkillService, "run_skill", staticmethod(fake_run))
    monkeypatch.setattr(ProfileService, "get_profile", staticmethod(lambda: {"languages": {"en": {"about": "", "experience": [], "skills": []}}}))

    qs = asyncio.run(InterviewService.generate_questions(job_title="FDE", round_type="hr_cto"))
    assert len(qs) == 1 and seen[-1][1]["round_type"] == "hr_cto"

    ev = asyncio.run(InterviewService.evaluate_answer("Why FDE?", "Top-down answer", job_title="FDE", round_type="technical_design"))
    assert ev["top_down_score"] == 9 and seen[-1][1]["round_type"] == "technical_design"

    ev_default = asyncio.run(InterviewService.evaluate_answer("Why?", "Answer"))
    assert ev_default["score"] == 9 and seen[-1][1]["round_type"] == "general"


def test_master_and_wizhire_cvs_pass_nda_privacy_anti_vanity_ats_and_two_page_budget():
    for path in CV_FILES:
        raw = path.read_text(encoding="utf-8")
        low = raw.lower()
        assert content_guard.forbidden_in(raw) == [], f"NDA match in {path.name}"
        for banned in FORBIDDEN_VANITY_OR_CLAIMS:
            assert banned not in low, f"Banned phrase '{banned}' in {path.name}"
        for raw_tok in FORBIDDEN_RAW_SYNTAX:
            assert raw_tok not in low, f"Raw code/ellipsis '{raw_tok}' in {path.name}"
        for internal in ORPHAN_INTERNAL_NAMES:
            assert internal not in low, f"Orphan internal name '{internal}' in {path.name}"
        assert "100M+" in raw and "Top" in raw and "NDA" in raw, f"Missing US$100M+ Top-50 NDA consulting in {path.name}"
        assert "00000-0000" in raw, f"Git-tracked {path.name} must keep placeholder phone"

        simulated = re.sub(r"(?:\+55\s*)?\(?00\)?\s*00000-0000", "+55 48 99999-1234", raw)
        fixed = autofix(
            simulated,
            base=simulated,
            personal={
                "email": "pjaragaojr@gmail.com",
                "phone": "+55 48 99999-1234",
                "linkedin": "linkedin.com/in/paulojrarj",
                "github": "github.com/pjaragao",
            },
        )
        pdf = PDFService.generate_pdf(fixed, path.stem + ".pdf")
        pages = len(PdfReader(io.BytesIO(pdf)).pages)
        assert 1 <= pages <= 2, f"{path.name} rendered to {pages} pages"
        assert quick_issues(fixed, "Clean top-down cover letter.", pages) == [], f"quick_issues on {path.name}"
        assert ats_issues(fixed, pdf, expect_portfolio=False) == [], f"ats_issues on {path.name}"


def test_linkedin_profile_json_clean_and_within_limits():
    profile_path = ROOT / "config" / "linkedin_profile.json"
    data = json.loads(profile_path.read_text(encoding="utf-8"))
    published_payload = json.dumps({k: v for k, v in data.items() if k != "remove"}, ensure_ascii=False)
    low = published_payload.lower()
    assert content_guard.forbidden_in(published_payload) == []
    for banned in FORBIDDEN_VANITY_OR_CLAIMS:
        assert banned not in low, f"Banned phrase '{banned}' in linkedin_profile.json"
    for raw_tok in FORBIDDEN_RAW_SYNTAX:
        assert raw_tok not in low, f"Raw code/ellipsis '{raw_tok}' in linkedin_profile.json"
    for internal in ORPHAN_INTERNAL_NAMES:
        assert internal not in low, f"Orphan internal name '{internal}' in linkedin_profile.json"
    assert "Financial Modeling" in data["skills_top"]
    assert "100M+" in data["en"]["about"] and "100M+" in data["pt"]["about"]
    all_skills = data["skills_top"] + data["skills"]
    assert len(all_skills) == len(set(all_skills))
    assert len(data["en"]["headline"]) <= 220 and len(data["pt"]["headline"]) <= 220
    assert len(data["en"]["about"]) <= 2600 and len(data["pt"]["about"]) <= 2600
