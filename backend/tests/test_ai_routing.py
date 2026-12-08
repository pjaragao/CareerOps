import asyncio

from app.services.ai_settings_service import AISettingsService
from app.services.skill_service import SkillService


def test_skill_routing_delegates_routine_tasks_to_lower_token_models(monkeypatch):
    routed = []

    class DummyProvider:
        def __init__(self, tag):
            self.tag = tag

        def generate_json(self, prompt):
            return {"ok": True}

    monkeypatch.setattr("app.services.skill_service.AIService.get_provider", staticmethod(lambda key: routed.append(("provider", key)) or DummyProvider(key)))
    monkeypatch.setattr("app.services.skill_service.AIService.get_document_provider", staticmethod(lambda key, model=None: routed.append(("doc", key, model)) or DummyProvider(model or key)))

    async def fake_render(skill_path, context):
        return "prompt"

    monkeypatch.setattr(SkillService, "render_prompt", fake_render)

    asyncio.run(SkillService.run_skill("jobs/triage.md", {}))
    asyncio.run(SkillService.run_skill("linkedin/score_post.md", {}))
    asyncio.run(SkillService.run_skill("jobs/cv_review.md", {}))
    asyncio.run(SkillService.run_skill("resumes/ats_review.md", {}))
    asyncio.run(SkillService.run_skill("linkedin/engagement_comment.md", {}))
    asyncio.run(SkillService.run_skill("jobs/resume.md", {}))

    assert routed == [
        ("provider", "ai_model_optimizer"),
        ("provider", "ai_model_optimizer"),
        ("doc", "ai_model_optimizer", "claude-haiku-5-5"),
        ("doc", "ai_model_optimizer", "claude-haiku-5-5"),
        ("provider", "ai_model_writing"),
        ("doc", "ai_model_writing", None),
    ]
    assert AISettingsService.task_for_model_key("ai_model_optimizer") == "default"
    assert AISettingsService.task_for_model_key("ai_model_writing") == "writing"
