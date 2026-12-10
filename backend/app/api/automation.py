import re
from typing import List, Literal, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from app.core.auth import APPROVER, BOT, WORKER, require, require_approver, require_decider
from app.core.config import settings
from app.services import content_guard
from app.services.automation_service import AutomationService as Auto
from app.services.bot_service import BotService
from app.services.email_monitor_service import EmailMonitorService
from app.services.job_search_service import JobSearchService

router = APIRouter(prefix="/automation", tags=["automation"])
require_worker = require(WORKER)
require_any = require(APPROVER, WORKER, BOT)
require_bot = require(BOT)


def _found(item):
    if not item:
        raise HTTPException(status_code=404, detail="Não encontrado, ou o estado atual não permite esta ação")
    return item


# ── Who you are, and the state of everything ─────────────────────────────
@router.get("/status")
async def status(role: str = Depends(require_any)):
    return {"ok": True, "role": role, **Auto.status()}


class StateIn(BaseModel):
    mode: Optional[Literal["off", "dry_run", "live"]] = None
    account_kind: Optional[Literal["test", "main"]] = None
    allow_final_submit: Optional[bool] = None
    ramp_step: Optional[int] = Field(None, ge=0, le=2)
    ramp_auto: Optional[bool] = None


@router.patch("/state", dependencies=[Depends(require_approver)])
async def update_state(req: StateIn):
    return Auto.update_state(req.mode, req.account_kind, req.allow_final_submit, req.ramp_step, req.ramp_auto)


class HaltIn(BaseModel):
    reason: str = Field("Parado por você", max_length=500)


class CaptchaSessionIn(BaseModel):
    minutes: int = Field(60, ge=10, le=240)


@router.post("/captcha-session/start", dependencies=[Depends(require_decider)])
async def captcha_session_start(req: CaptchaSessionIn):
    """Live CAPTCHA session: only the applies stuck on a CAPTCHA run, one at a time, in the browser you watch in noVNC.
    You solve the challenge; the system fills and sends the rest. Lolo tells you on WhatsApp which one is on screen."""
    return Auto.captcha_session_start(req.minutes)


@router.post("/captcha-session/stop", dependencies=[Depends(require_decider)])
async def captcha_session_stop():
    return Auto.captcha_session_stop()


@router.post("/halt", dependencies=[Depends(require_decider)])
async def halt(req: HaltIn):
    return Auto.halt(req.reason)


@router.post("/resume", dependencies=[Depends(require_decider)])
async def resume():
    return Auto.resume()


class LimitIn(BaseModel):
    step0: int = Field(..., ge=0, le=200)
    step1: int = Field(..., ge=0, le=200)
    step2: int = Field(..., ge=0, le=200)


@router.put("/limits/{kind}", dependencies=[Depends(require_approver)])
async def set_limit(kind: str, req: LimitIn):
    return _found(Auto.set_limit(kind, req.step0, req.step1, req.step2))


# ── A new browser of yours: a one-time link instead of typing the token ──
@router.post("/login-links", dependencies=[Depends(require_approver)])
async def login_link():
    return {"url": Auto.login_link()}


class RedeemIn(BaseModel):
    code: str = Field(..., min_length=10, max_length=100)


@router.post("/login-links/redeem")
async def redeem_login(req: RedeemIn):
    token = Auto.redeem_login(req.code)
    if not token:
        raise HTTPException(status_code=410, detail="Link já usado ou expirado: peça outro")
    return {"token": token}


# ── What you decide ──────────────────────────────────────────────────────
@router.get("/inbox", dependencies=[Depends(require_decider)])
async def inbox():
    return Auto.inbox()


class ApproveIn(BaseModel):
    text: Optional[str] = Field(None, max_length=3000)
    run_now: bool = False   # True = does not wait for the time window


def _job_ids(ids: List[int]) -> set:
    from app.services.automation_service import _rows
    return {r["id"] for r in _rows("SELECT id FROM public.automation_actions WHERE id = ANY(%s) AND kind = 'apply'", (list(ids),))}


def _no_jobs_by_bot(role: str, action_id: int) -> None:
    """Jobs are approved with the link (2026-11-22): a reply to Lolo never approves or discards a job."""
    if role == BOT and _job_ids([action_id]):
        raise HTTPException(status_code=403, detail="Vagas se aprovam pelo link de aprovação, não por resposta no WhatsApp")


@router.post("/actions/{action_id}/approve")
async def approve(action_id: int, req: ApproveIn, role: str = Depends(require_decider)):
    _no_jobs_by_bot(role, action_id)
    try:
        return _found(Auto.approve(action_id, req.text, req.run_now))
    except (ValueError, content_guard.BlockedContent) as e:
        raise HTTPException(status_code=422, detail=str(e))


class ReviseIn(BaseModel):
    instruction: str = Field("", max_length=1000)
    text: Optional[str] = Field(None, max_length=3000)
    angle: Optional[str] = Field(None, max_length=30)   # kind of comment (COMMENT_ANGLES): técnico, elogio, pergunta…


@router.post("/actions/{action_id}/revise", dependencies=[Depends(require_decider)])   # Lolo too: it only rewrites a draft that still waits for approval
async def revise(action_id: int, req: ReviseIn):
    """A comment still to approve, rewritten by the AI with your request; it waits for your approval again."""
    try:
        if len(req.instruction.strip()) < 2 and not req.angle:
            raise ValueError("Diga o que mudar ou o tipo de comentário")
        return _found(await Auto.revise(action_id, req.instruction.strip(), req.text, req.angle))
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))


class BatchIn(BaseModel):
    ids: List[int] = Field(..., min_length=1, max_length=500)
    run_now: bool = False


@router.post("/approve-batch")
async def approve_batch(req: BatchIn, role: str = Depends(require_decider)):
    approved, refused = [], []
    jobs = _job_ids(req.ids) if role == BOT else set()
    for action_id in req.ids:
        if action_id in jobs:   # jobs: only with the link
            refused.append(action_id)
            continue
        try:
            (approved if Auto.approve(action_id, run_now=req.run_now) else refused).append(action_id)
        except (ValueError, content_guard.BlockedContent):
            refused.append(action_id)
    return {"approved": approved, "refused": refused}


@router.post("/actions/{action_id}/reject")
async def reject(action_id: int, role: str = Depends(require_decider)):
    _no_jobs_by_bot(role, action_id)
    return _found(Auto.reject(action_id))


# ── The approval link (jobs, from the phone): a new one for Lolo or the app; revoke all ──
@router.post("/approval-links", dependencies=[Depends(require_decider)])
async def new_approval_link():
    from app.services.approval_link_service import ApprovalLinkService
    return {"url": ApprovalLinkService.create_link()}


@router.get("/approval-links", dependencies=[Depends(require_approver)])
async def approval_links():
    from app.services.approval_link_service import ApprovalLinkService
    return ApprovalLinkService.active()


@router.delete("/approval-links", dependencies=[Depends(require_approver)])
async def revoke_approval_links():
    from app.services.approval_link_service import ApprovalLinkService
    return {"revoked": ApprovalLinkService.revoke_all()}


@router.post("/actions/{action_id}/approve-docs", dependencies=[Depends(require_decider)])
async def approve_docs(action_id: int):
    return _found(Auto.approve_docs(action_id))


@router.post("/actions/{action_id}/confirm-submit", dependencies=[Depends(require_decider)])
async def confirm_submit(action_id: int):
    return _found(Auto.confirm_submit(action_id))


@router.post("/actions/{action_id}/cancel", dependencies=[Depends(require_decider)])
async def cancel(action_id: int):
    return _found(Auto.cancel(action_id))


@router.post("/actions/{action_id}/applied-by-hand", dependencies=[Depends(require_decider)])
async def applied_by_hand(action_id: int):
    """You applied yourself: the application counts as sent and the job as applied."""
    return _found(Auto.applied_by_hand(action_id))


@router.post("/actions/{action_id}/retry", dependencies=[Depends(require_decider)])
async def retry(action_id: int):
    return _found(Auto.retry(action_id))


@router.post("/jobs/{job_id}/recover", dependencies=[Depends(require_decider)])
async def recover_job(job_id: int):
    return _found(Auto.recover_job(job_id))


@router.get("/needs-user", dependencies=[Depends(require_decider)])
async def needs_user():
    return {"items": Auto.needs_user()}


class AnswerIn(BaseModel):
    question: str = Field(..., max_length=500)
    answer: str = Field(..., max_length=3000)
    field_type: str = "text"
    save: bool = True


class AnswersIn(BaseModel):
    answers: List[AnswerIn] = Field(default_factory=list, max_length=50)


@router.post("/needs-user/{action_id}/answer", dependencies=[Depends(require_decider)])
async def answer(action_id: int, req: AnswersIn):
    return _found(Auto.answer(action_id, [a.model_dump() for a in req.answers]))


@router.get("/answers", dependencies=[Depends(require_approver)])
async def answers():
    return {"items": Auto.answers_list()}


@router.delete("/answers/{answer_id}", dependencies=[Depends(require_approver)])
async def delete_answer(answer_id: int):
    return _found(Auto.delete_answer(answer_id))


@router.get("/running", dependencies=[Depends(require_decider)])   # read-only: Lolo shows what is approved and waiting
async def running():
    return {"items": Auto.running()}


@router.get("/history", dependencies=[Depends(require_decider)])
async def history(limit: int = Query(100, ge=1, le=500)):
    return {"items": Auto.history(limit)}


@router.get("/actions/{action_id}/events", dependencies=[Depends(require_decider)])
async def events(action_id: int):
    return {"items": Auto.events(action_id)}


@router.get("/searches", dependencies=[Depends(require_approver)])
async def searches():
    return {"items": JobSearchService.list_searches()}


class SearchToggle(BaseModel):
    enabled: bool


@router.patch("/searches/{search_id}", dependencies=[Depends(require_approver)])
async def toggle_search(search_id: int, req: SearchToggle):
    return _found(JobSearchService.set_enabled(search_id, req.enabled))


# ── Your saved jobs on LinkedIn: when they are read (Configurações), and now (the button, or Lolo) ─────
class SavedImportIn(BaseModel):
    enabled: bool = True
    day_start: int = Field(8, ge=0, le=23)
    day_end: int = Field(24, ge=1, le=24)
    day_every: int = Field(1, ge=1, le=24)
    night_every: int = Field(2, ge=0, le=24)   # 0: nothing outside the day hours


@router.get("/saved-import", dependencies=[Depends(require_decider)])
async def saved_import():
    return Auto.saved_import_overview()


@router.put("/saved-import", dependencies=[Depends(require_approver)])
async def set_saved_import(req: SavedImportIn):
    return Auto.set_saved_import(req.enabled, req.day_start, req.day_end, req.day_every, req.night_every)


@router.post("/scans/{kind}/run", dependencies=[Depends(require_decider)])
async def run_scan(kind: Literal["inbox_scan", "reply_scan"]):
    """Now (Lolo, or by hand): the invitations and conversations, or the replies to your comments, without waiting for the hour."""
    return {**Auto.run_scan(kind), "mode": Auto.state().get("mode")}


@router.post("/saved-import/run", dependencies=[Depends(require_decider)])
async def run_saved_import():
    return {**Auto.run_saved_import(), "mode": Auto.state().get("mode")}


# ── What the executors report ────────────────────────────────────────────
class ClaimIn(BaseModel):
    lane: Literal["linkedin_read", "linkedin_write", "ats"]
    worker: str = Field("worker", max_length=100)


@router.post("/claim", dependencies=[Depends(require_worker)])
async def claim(req: ClaimIn):
    return Auto.claim(req.lane, req.worker)


@router.get("/actions/{action_id}/run", dependencies=[Depends(require_worker)])
async def run_info(action_id: int, nonce: Optional[str] = None):
    return _found(Auto.run_info(action_id, nonce))


@router.post("/actions/{action_id}/heartbeat", dependencies=[Depends(require_worker)])
async def heartbeat(action_id: int):
    return _found(Auto.heartbeat(action_id))


class EventIn(BaseModel):
    source: str = Field("extension", max_length=30)
    event: str = Field(..., max_length=100)
    data: dict = {}
    level: Literal["info", "warning", "error"] = "info"
    screenshot: Optional[str] = Field(None, max_length=500)


@router.post("/actions/{action_id}/events", dependencies=[Depends(require_worker)])
async def add_event(action_id: int, req: EventIn):
    Auto.add_event(action_id, req.source, req.event, req.data, req.level, req.screenshot)
    return {"ok": True}


class ReadyIn(BaseModel):
    fields: list = []


class RecipeIn(BaseModel):
    adapter: str = Field("generic", max_length=40)
    next: List[str] = Field(default_factory=list, max_length=20)
    submit: List[str] = Field(default_factory=list, max_length=5)


class TextCacheIn(BaseModel):
    kind: str = Field("answer", max_length=40)
    text: str = Field(..., min_length=1, max_length=6000)


@router.get("/text-cache/{key}", dependencies=[Depends(require_worker)])
async def text_cache_get(key: str):
    """A text written before (token plan, phase 3): a motivation answer for this company and question."""
    from app.services.site_service import TextCache
    return {"text": TextCache.get(key[:300])}


@router.put("/text-cache/{key}", dependencies=[Depends(require_worker)])
async def text_cache_put(key: str, req: TextCacheIn):
    from app.services.site_service import TextCache
    TextCache.put(key[:300], req.kind, req.text)
    return {"ok": True}


@router.get("/answers/lookup", dependencies=[Depends(require_worker)])
async def lookup_answer(q: str):
    """The saved answers closest to one form question (the Claude routine asks instead of carrying them all)."""
    return Auto.lookup_answers(q[:500])


@router.get("/recipes/{host}", dependencies=[Depends(require_worker)])
async def recipe(host: str):
    """How the forms of this site were navigated before (token plan, phase 2): the worker's adapter tries these first."""
    from app.services.site_service import SiteService
    return {"recipe": SiteService.recipe(host.lower()[:200])}


@router.post("/recipes/{host}", dependencies=[Depends(require_worker)])
async def save_recipe(host: str, req: RecipeIn):
    from app.services.site_service import SiteService
    SiteService.save_recipe(host.lower()[:200], req.adapter, req.next, req.submit)
    return {"ok": True}


class CaptchaVisionIn(BaseModel):
    image_b64: str = Field(..., max_length=3_000_000)
    instruction: str = Field(..., max_length=600)
    cells: int = Field(9, ge=1, le=16)


@router.post("/captcha/vision", dependencies=[Depends(require_worker)])
def captcha_vision(req: CaptchaVisionIn):
    """The CAPTCHA solver's image question (worker/captcha_solver.py), answered by the CareerOps Hermes's vision model through the host
    shim (model "hermes-vision"): the worker holds no AI key. {"cells": [1-based numbers]} or {"error"}."""
    from app.services.captcha_vision import ask_cells
    return ask_cells(req.image_b64, req.instruction, req.cells)


class CaptchaReasonIn(BaseModel):
    images_b64: List[str] = Field(..., min_length=1, max_length=6)
    system: str = Field("", max_length=20000)
    prompt: str = Field("", max_length=8000)
    schema_: dict = Field(default_factory=dict, alias="schema")
    kind: str = Field("other", max_length=20)   # grid | point | drag | router | ...: the shim picks the model by it


@router.post("/captcha/reason", dependencies=[Depends(require_worker)])
def captcha_reason(req: CaptchaReasonIn):
    """hcaptcha-challenger's model calls (worker/hcaptcha_agent.py): screenshots, its instructions and the JSON schema of
    the answer, passed to the host shim (model "captcha-reason"), which holds the keys. {"text"} or {"error"}."""
    from app.services.captcha_vision import reason
    if sum(len(b) for b in req.images_b64) > 12_000_000:
        return {"error": "images too large"}
    return reason(req.images_b64, req.system, req.prompt, req.schema_, req.kind)


@router.post("/actions/{action_id}/ready", dependencies=[Depends(require_worker)])
async def ready(action_id: int, req: ReadyIn):
    return _found(Auto.ready_to_submit(action_id, req.fields))


class CompleteIn(BaseModel):
    outcome: Literal["executed", "dry_run", "read"]
    data: dict = {}
    source: str = Field("extension", max_length=30)


@router.post("/actions/{action_id}/complete", dependencies=[Depends(require_worker)])
async def complete(action_id: int, req: CompleteIn):
    return _found(Auto.complete(action_id, req.outcome, req.data, req.source))


class VerifyIn(BaseModel):
    proof: bool
    evidence: dict = {}


@router.post("/actions/{action_id}/verify", dependencies=[Depends(require_worker)])
async def verify(action_id: int, req: VerifyIn):
    return _found(Auto.verify(action_id, req.proof, req.evidence))


class EscalateIn(BaseModel):
    code: str = Field(..., max_length=60)
    text: str = Field("", max_length=2000)
    questions: list = []
    source: str = Field("extension", max_length=30)
    screenshot: Optional[str] = Field(None, max_length=500)


@router.post("/actions/{action_id}/escalate", dependencies=[Depends(require_worker)])
async def escalate(action_id: int, req: EscalateIn):
    return _found(Auto.escalate(action_id, req.code, req.text, req.questions, req.source, req.screenshot))


class AbortIn(BaseModel):
    reason: str = Field("stopped", max_length=200)
    retry_after: int = Field(0, ge=0, le=3600)


@router.post("/actions/{action_id}/abort", dependencies=[Depends(require_worker)])
async def abort(action_id: int, req: AbortIn):
    return _found(Auto.abort(action_id, req.reason, req.retry_after))


class HandoffIn(BaseModel):
    url: str = Field(..., max_length=2000)


@router.post("/actions/{action_id}/handoff", dependencies=[Depends(require_worker)])
async def handoff(action_id: int, req: HandoffIn):
    return _found(Auto.handoff(action_id, req.url))


class IdsIn(BaseModel):
    ids: List[str] = Field(..., max_length=100)


class SearchCard(BaseModel):
    id: str = Field(..., max_length=50)
    title: Optional[str] = Field(None, max_length=500)     # with the company: the same job in another place is not read again
    company: Optional[str] = Field(None, max_length=300)
    location: Optional[str] = Field(None, max_length=300)
    posted: Optional[str] = Field(None, max_length=100)


class UnseenIn(IdsIn):
    cards: List[SearchCard] = Field(default_factory=list, max_length=100)   # a search's cards: the old and off-place ones are left out
    search: Optional[str] = Field(None, max_length=100)


@router.post("/discovered/unseen", dependencies=[Depends(require_worker)])
async def unseen(req: UnseenIn):
    return JobSearchService.unseen(req.ids, [c.model_dump() for c in req.cards], req.search)


class DiscoveredJob(BaseModel):
    linkedin_job_id: str = Field(..., max_length=50)
    title: Optional[str] = Field(None, max_length=500)
    company: Optional[str] = Field(None, max_length=300)
    location: Optional[str] = Field(None, max_length=300)
    description: str = Field("", max_length=30000)
    posted: Optional[str] = Field(None, max_length=100)
    easy_apply: bool = False


class DiscoveredIn(BaseModel):
    jobs: List[DiscoveredJob] = Field(..., max_length=100)
    search: Optional[str] = Field(None, max_length=100)


@router.post("/discovered", dependencies=[Depends(require_worker)])
async def discovered(req: DiscoveredIn):
    return {"added": JobSearchService.add_discovered([j.model_dump() for j in req.jobs], req.search)}


class SavedJobsIn(BaseModel):
    jobs: List[DiscoveredJob] = Field(..., max_length=60)
    ids: List[str] = Field(..., max_length=200)


@router.post("/saved-jobs", dependencies=[Depends(require_worker)])
async def saved_jobs(req: SavedJobsIn):
    return JobSearchService.add_saved([j.model_dump() for j in req.jobs], req.ids)


class FollowTarget(BaseModel):
    url: str = Field(..., pattern=r"^https://www\.linkedin\.com/(in|company)/[^/?#]+")
    name: Optional[str] = Field(None, max_length=300)
    why: Optional[str] = Field("", max_length=500)
    market: Optional[str] = Field(None, max_length=10)


class FollowTargetsIn(BaseModel):
    targets: List[FollowTarget] = Field(..., max_length=10)


@router.post("/follow-targets", dependencies=[Depends(require_worker)])
async def follow_targets(req: FollowTargetsIn):
    made = [Auto.follow_target(t.url, t.name or "", t.why or "", t.market) for t in req.targets]
    return {"proposed": sum(bool(m) for m in made)}


# ── Replies to your comments, and the inbox (read by the scans in the server's browser) ──────────────
class ReplyNotice(BaseModel):
    url: str = Field(..., pattern=r"^https://www\.linkedin\.com/")
    key: Optional[str] = Field(None, max_length=500)
    text: Optional[str] = Field("", max_length=1000)
    actor: Optional[str] = Field(None, max_length=200)


class ReplyNoticesIn(BaseModel):
    notices: List[ReplyNotice] = Field(..., max_length=30)


@router.post("/reply-notices", dependencies=[Depends(require_worker)])
async def reply_notices(req: ReplyNoticesIn):
    from app.services.linkedin_inbox_service import InboxService
    return {"queued": InboxService.add_reply_notices([n.model_dump() for n in req.notices])}


class ReplyThreadIn(BaseModel):
    post_text: str = Field("", max_length=8000)
    post_author: Optional[str] = Field(None, max_length=300)
    my_comment: str = Field(..., min_length=1, max_length=4000)
    reply_text: str = Field(..., min_length=1, max_length=4000)
    reply_author: Optional[str] = Field(None, max_length=300)
    thread: Optional[str] = Field(None, max_length=8000)


@router.post("/replies/{reply_id}", dependencies=[Depends(require_worker)])
async def reply_thread(reply_id: int, req: ReplyThreadIn):
    from app.services.linkedin_inbox_service import InboxService
    try:
        row = await InboxService.read_reply(reply_id, **req.model_dump())
    except (RuntimeError, content_guard.BlockedContent) as e:
        InboxService.reply_read_failed(reply_id)
        raise HTTPException(status_code=502, detail=str(e))
    return _found(row)


class InboxMessage(BaseModel):
    from_: Literal["me", "them"] = Field(..., alias="from")
    text: str = Field(..., max_length=6000)
    key: Optional[str] = Field(None, max_length=300)


class InboxItem(BaseModel):
    kind: Literal["invite", "chat"]
    key: Optional[str] = Field(None, max_length=500)
    name: Optional[str] = Field(None, max_length=300)
    headline: Optional[str] = Field(None, max_length=500)
    profile_url: Optional[str] = Field(None, max_length=500)
    thread_url: Optional[str] = Field(None, pattern=r"^https://www\.linkedin\.com/messaging/")
    messages: List[InboxMessage] = Field(..., max_length=40)


class InboxItemsIn(BaseModel):
    items: List[InboxItem] = Field(..., max_length=30)


def _messages(items) -> list:
    return [{**i.model_dump(exclude={"messages"}), "messages": [{"from": m.from_, "text": m.text, "key": m.key} for m in i.messages]} for i in items]


_inbox_tasks: set = set()


@router.post("/inbox-items", dependencies=[Depends(require_worker)])
async def inbox_items(req: InboxItemsIn, wait: bool = False):
    """Two AI calls per new message: with several of them it outlasts the extension's wait (2026-11-08: 3 min). The scan gets
    its answer now and the analysis goes on here; what it finds reaches you on WhatsApp. wait=true (tests) answers at the end."""
    import asyncio
    import logging
    from app.services.linkedin_inbox_service import InboxService
    items = _messages(req.items)
    if wait:
        try:
            return await InboxService.ingest(items)
        except RuntimeError as e:
            raise HTTPException(status_code=502, detail=str(e))

    async def run():
        try:
            logging.getLogger("linkedin_inbox").info("inbox ingest: %s", await InboxService.ingest(items))
        except Exception:
            logging.getLogger("linkedin_inbox").exception("inbox ingest failed")
    task = asyncio.create_task(run())
    _inbox_tasks.add(task)   # kept until it ends (a task with no reference may be collected)
    task.add_done_callback(_inbox_tasks.discard)
    return {"accepted": len(items)}


@router.get("/worker-config", dependencies=[Depends(require_worker)])
async def worker_config():
    from app.services.automation_service import config
    cfg = config()
    return {"lanes": (cfg.get("automation") or {}).get("lanes") or {}, "external_apply": bool((cfg.get("jobs") or {}).get("external_apply"))}


class SessionIn(BaseModel):
    status: Literal["logged_in", "logged_out"]


@router.post("/session", dependencies=[Depends(require_worker)])
async def session(req: SessionIn):
    Auto.set_session(req.status)
    return {"ok": True}


@router.get("/actions/{action_id}/artifacts/{name}", dependencies=[Depends(require_decider)])
async def artifact(action_id: int, name: str):
    """A screenshot the worker kept of this action (the folder is shared with the backend)."""
    if not re.fullmatch(r"[\w.-]+\.(png|html)", name):
        raise HTTPException(status_code=404)
    path = settings.OUTPUT_DIR / "automation" / str(action_id) / name
    if not path.is_file():
        raise HTTPException(status_code=404)
    return FileResponse(path)


class ClaudeClaimIn(BaseModel):
    runner: str = Field("claude-runner", max_length=100)
    hermes: bool = False   # the runner can run the CareerOps Hermes agent: it may claim company forms while Claude is paused
    lanes: Optional[List[str]] = Field(None, max_length=5)   # one runner per lane, in parallel (2026-11-17)


@router.post("/escalated/claim", dependencies=[Depends(require_worker)])
async def claude_claim(req: ClaudeClaimIn):
    return Auto.claude_claim(req.runner, hermes=req.hermes, lanes=req.lanes)


class ClaudeResultIn(BaseModel):
    run_id: int
    status: Literal["done", "needs_user", "failed", "job_closed", "already_applied", "deferred"]
    summary: str = Field("", max_length=3000)
    questions: list = []
    audit_flags: list = []
    cost_usd: Optional[float] = None
    transcript: dict = {}
    usage: dict = {}                 # model and tokens of the run (token plan, phase 0)
    provider_error: bool = False     # usage limit / 5xx / quota: the breaker pauses all runs
    confirmation_proof: Optional[dict] = None


@router.post("/actions/{action_id}/claude-result", dependencies=[Depends(require_worker)])
async def claude_result(action_id: int, req: ClaudeResultIn):
    return _found(Auto.claude_result(action_id, req.run_id, req.status, req.summary, req.questions, req.audit_flags, req.cost_usd,
                                     req.transcript, req.usage, req.provider_error, req.confirmation_proof))


class SiteAccountIn(BaseModel):
    domain: str = Field(..., min_length=3, max_length=500)
    email: Optional[str] = Field(None, max_length=255)
    password: Optional[str] = Field(None, max_length=255)
    status: Optional[str] = Field(None, max_length=40)
    notes: Optional[str] = Field(None, max_length=1000)
    new_password: bool = False   # a password reset: a fresh one, saved and sent to you on WhatsApp


@router.post("/site-accounts", dependencies=[Depends(require_worker)])
async def site_account(req: SiteAccountIn):
    from app.services.ats_auth_service import AtsAuthService
    if req.new_password:
        return AtsAuthService.new_password(req.domain, req.email)
    if req.status or req.password or req.notes is not None:
        return AtsAuthService.update_account(req.domain, req.status, req.password, req.email, req.notes)
    return AtsAuthService.get_or_create_account(req.domain, req.email)


class VerificationLookupIn(BaseModel):
    query_hint: str = Field("", max_length=300)
    since_seconds: int = Field(900, ge=60, le=86400)
    wait_seconds: int = Field(0, ge=0, le=90)


@router.post("/email/verification", dependencies=[Depends(require_worker)])
async def email_verification(req: VerificationLookupIn):
    import asyncio
    from app.services.ats_auth_service import AtsAuthService
    return await asyncio.to_thread(AtsAuthService.find_verification, req.query_hint, req.since_seconds, req.wait_seconds)


class VerificationIngestIn(BaseModel):
    message_id: str = Field(..., min_length=1, max_length=500)
    sender: str = Field("", max_length=500)
    subject: str = Field("", max_length=1000)
    body: str = Field("", max_length=20000)


@router.post("/email/verification/ingest", dependencies=[Depends(require_any)])
async def email_verification_ingest(req: VerificationIngestIn):
    from app.services.ats_auth_service import AtsAuthService
    row = AtsAuthService.ingest_verification_email(req.message_id, req.sender, req.subject, req.body)
    return {"ok": True, "code": row.get("code"), "links": row.get("links")}


# ── Answers by email ─────────────────────────────────────────────────────
@router.get("/email/events", dependencies=[Depends(require_decider)])
async def email_events(limit: int = Query(100, ge=1, le=500)):
    return EmailMonitorService.events_view(limit)


@router.get("/email/funnel", dependencies=[Depends(require_decider)])
async def email_funnel():
    return EmailMonitorService.funnel()


class EmailReview(BaseModel):
    classification: Optional[str] = Field(None, max_length=30)
    job_id: Optional[int] = None


@router.post("/email/events/{event_id}/review", dependencies=[Depends(require_decider)])
async def email_review(event_id: int, req: EmailReview):
    return _found(EmailMonitorService.review(event_id, req.classification, req.job_id))


@router.post("/email/run", dependencies=[Depends(require_approver)])
async def email_run():
    import asyncio
    return await asyncio.to_thread(EmailMonitorService.run)


class IngestMessage(BaseModel):
    message_id: str = Field(..., min_length=1, max_length=500)
    thread_id: Optional[str] = Field(None, max_length=500)
    sender: str = Field("", max_length=500)
    subject: str = Field("", max_length=1000)
    received_at: Optional[str] = Field(None, max_length=40)
    body: str = Field("", max_length=20000)


class IngestIn(BaseModel):
    messages: List[IngestMessage] = Field(..., max_length=300)
    source: str = Field("lolo", max_length=30)
    baseline: Optional[bool] = None   # the sender's first read, in parts: none of them changes a status


@router.post("/email/ingest", dependencies=[Depends(require_decider)])
async def email_ingest(req: IngestIn):
    """Messages Lolo read from Gmail with its own access: the same filter and reading as the IMAP check."""
    import asyncio
    return await asyncio.to_thread(EmailMonitorService.ingest, [m.model_dump() for m in req.messages], req.source, req.baseline)


class ArchivedIn(BaseModel):
    message_ids: List[str] = Field(..., min_length=1, max_length=300)


@router.post("/email/archived", dependencies=[Depends(require_decider)])
async def email_archived(req: ArchivedIn):
    """Lolo archived these in Gmail: they are not handed back to it again."""
    return {"marked": EmailMonitorService.mark_archived(req.message_ids)}


@router.get("/email/gmail-query", dependencies=[Depends(require_decider)])
async def email_gmail_query(days: int = Query(2, ge=1, le=60)):
    return {"query": EmailMonitorService.gmail_query(days)}


# ── Suggestions from the e-mails (grouped by theme) ──────────────────────
@router.get("/suggestions", dependencies=[Depends(require_decider)])
async def suggestions(status: Literal["new", "accepted", "dismissed"] = "new"):
    return {"groups": BotService.suggestions(status), "text": BotService.suggestions_text() if status == "new" else ""}


class SuggestionIn(BaseModel):
    status: Literal["new", "accepted", "dismissed"]


@router.patch("/suggestions/{suggestion_id}", dependencies=[Depends(require_decider)])
async def set_suggestion(suggestion_id: int, req: SuggestionIn):
    return _found(BotService.set_suggestion(suggestion_id, req.status))


@router.get("/ops", dependencies=[Depends(require_approver)])
async def ops():
    return Auto.ops()


# ── Which engine does each kind of AI work (2026-11-17) ──
@router.get("/ai-engine", dependencies=[Depends(require_approver)])
async def ai_engine():
    return {"engine": Auto.ai_engine(fresh=True), "choices": {k: list(v) for k, v in Auto.AI_ENGINE_CHOICES.items()}}


class AiEngineIn(BaseModel):
    agent: Optional[Literal["hermes", "auto", "claude"]] = None
    documents: Optional[Literal["claude", "hermes"]] = None
    forms: Optional[Literal["claude", "hermes"]] = None
    texts: Optional[Literal["hermes", "agy"]] = None


@router.post("/ai-engine", dependencies=[Depends(require_decider)])
async def set_ai_engine(req: AiEngineIn):
    return {"engine": Auto.set_ai_engine(req.model_dump(exclude_none=True))}


# ── Live questions: the apply agent asks, you answer on WhatsApp (2026-11-16) ──
class AskIn(BaseModel):
    question: str = Field(..., min_length=1, max_length=1000)
    options: List[str] = Field(default_factory=list, max_length=30)
    field_type: str = Field("text", max_length=20)


@router.post("/actions/{action_id}/ask", dependencies=[Depends(require_worker)])
async def ask_live(action_id: int, req: AskIn):
    return Auto.ask_live(action_id, req.question, req.options, req.field_type)


@router.get("/live-questions/{question_id}", dependencies=[Depends(require_worker)])
async def live_answer(question_id: int):
    return _found(Auto.live_answer(question_id))


class LiveAnswerIn(BaseModel):
    answer: str = Field(..., min_length=1, max_length=3000)


@router.post("/bot/live-questions/{question_id}/answer", dependencies=[Depends(require_bot)])
async def bot_live_answer(question_id: int, req: LiveAnswerIn):
    return _found(Auto.answer_live(question_id, req.answer))


@router.get("/bot/live-questions", dependencies=[Depends(require_bot)])
async def bot_live_questions():
    return {"items": Auto.open_live_questions()}


@router.get("/live-questions", dependencies=[Depends(require_decider)])
async def ui_live_questions():
    return {"items": Auto.open_live_questions()}


@router.post("/live-questions/{question_id}/answer", dependencies=[Depends(require_decider)])
async def ui_live_answer(question_id: int, req: LiveAnswerIn):
    return _found(Auto.answer_live(question_id, req.answer))


# ── Lolo (WhatsApp) ──────────────────────────────────────────────────────
@router.get("/bot/notifications", dependencies=[Depends(require_bot)])
async def bot_notifications(limit: int = Query(20, ge=1, le=50)):
    return {"items": BotService.pending(limit)}


class AckIn(BaseModel):
    ids: List[int] = Field(..., min_length=1, max_length=100)


@router.post("/bot/notifications/ack", dependencies=[Depends(require_bot)])
async def bot_ack(req: AckIn):
    return {"acked": BotService.ack(req.ids)}


# Job CVs go to Google Drive through Lolo (it holds the Google access); the portfolio only redirects to the file.
@router.get("/bot/portfolio/cv-queue", dependencies=[Depends(require_bot)])
async def bot_cv_queue(limit: int = Query(15, ge=1, le=30)):
    from app.services.portfolio_service import PortfolioService
    return {"items": PortfolioService.cv_queue(limit)}


@router.get("/bot/portfolio/cv/{job_id}", dependencies=[Depends(require_bot)])
async def bot_cv_pdf(job_id: int):
    from fastapi.responses import Response
    from app.services.portfolio_service import PortfolioService
    got = PortfolioService.cv_pdf(job_id)
    if not got:
        raise HTTPException(status_code=404, detail="Sem CV com o link do portfólio")
    name, pdf, digest = got
    return Response(content=pdf, media_type="application/pdf", headers={"X-CV-Name": name, "X-CV-Hash": digest})


class CvDoneIn(BaseModel):
    drive_id: str = Field(..., min_length=10, max_length=80)
    hash: str = Field(..., min_length=64, max_length=64)


@router.post("/bot/portfolio/cv/{job_id}/done", dependencies=[Depends(require_bot)])
async def bot_cv_done(job_id: int, req: CvDoneIn):
    from app.services.portfolio_service import PortfolioService
    try:
        ok = PortfolioService.cv_done(job_id, req.drive_id, req.hash)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    return _found({"ok": True} if ok else None)


@router.get("/bot/summary", dependencies=[Depends(require_decider)])
async def bot_summary():
    """The short summary for the good morning and when you ask: what waits for you, and the link."""
    try:   # views not told yet are shown, not marked: the next summary still tells them
        from app.services.portfolio_service import PortfolioService
        views = PortfolioService.news()
    except Exception:
        views = []
    return {"text": BotService.summary_text(views=views)}


@router.get("/bot/overview", dependencies=[Depends(require_decider)])
async def bot_overview():
    return {"text": BotService.overview_text()}


@router.get("/bot/inbox", dependencies=[Depends(require_decider)])
async def bot_inbox():
    text, ids = BotService.inbox()
    return {"text": text, "ids": ids}


class CommentLinkIn(BaseModel):
    url: str = Field(..., max_length=1000)
    suggestion: str = Field("", max_length=1500)
    post_text: str = Field("", max_length=8000)
    author: str = Field("", max_length=200)
    angle: Optional[str] = Field(None, max_length=30)


@router.post("/bot/comment-link", dependencies=[Depends(require_decider)])
async def bot_comment_link(req: CommentLinkIn):
    """A post you sent to be commented: the draft comes back and waits for your OK, like any other comment."""
    try:
        return await BotService.comment_link(req.url, req.suggestion, req.post_text, req.author, req.angle)
    except (ValueError, content_guard.BlockedContent) as e:
        raise HTTPException(status_code=422, detail=str(e))
