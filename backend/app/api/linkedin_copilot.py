import io
import json
import zipfile
from datetime import date, datetime
from typing import Any, Dict, List, Literal, Optional

from fastapi import APIRouter, Depends, HTTPException
from urllib.parse import quote

from fastapi.responses import RedirectResponse, Response
from pydantic import BaseModel, Field

from app.core.auth import require_approver
from app.core.config import settings
from app.services.linkedin_api_service import LinkedInApiError, LinkedInApiService
from app.services.linkedin_copilot_service import LinkedInCopilotService as Copilot
from app.services.linkedin_networking_service import NetworkingService
from app.services.linkedin_voice_service import VoiceService

router = APIRouter(prefix="/linkedin-copilot", tags=["linkedin-copilot"])


def _found(item):
    if not item:
        raise HTTPException(status_code=404, detail="Not found or not in a state that allows this action")
    return item


# ── OAuth / connection ───────────────────────────────────────────────────
@router.get("/status")
async def status():
    return LinkedInApiService.status()


@router.get("/oauth/start")
async def oauth_start():
    try:
        return {"url": LinkedInApiService.authorization_url()}
    except LinkedInApiError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/oauth/callback")
async def oauth_callback(code: Optional[str] = None, state: Optional[str] = None, error: Optional[str] = None,
                         error_description: Optional[str] = None):
    target = f"{settings.FRONTEND_URL}/linkedin-copilot"
    if error or not code or not state:
        return RedirectResponse(f"{target}?linkedin=error&reason={quote(error_description or error or 'missing_code')}")
    try:
        LinkedInApiService.handle_callback(code, state)
    except LinkedInApiError as e:
        return RedirectResponse(f"{target}?linkedin=error&reason={quote(str(e)[:200])}")
    return RedirectResponse(f"{target}?linkedin=connected")


@router.post("/disconnect")
async def disconnect():
    LinkedInApiService.disconnect()
    return {"ok": True}


# ── Profile copy (field-by-field texts the extension fills into LinkedIn's edit forms) ──
@router.get("/profile-copy")
async def profile_copy():
    path = settings.CONFIG_DIR / "linkedin_profile.json"
    if not path.exists():
        raise HTTPException(status_code=404, detail="config/linkedin_profile.json not found — run international/build_linkedin_profile.py")
    return json.loads(path.read_text(encoding="utf-8"))


# ── Browser extension download (zip built from the extension folder baked into the image) ──
EXTENSION_FILES = ["manifest.json", "background.js", "content.js", "content.css", "profile_filler.js", "apply_rules.js", "post_text.js", "linkedin_assist.js", "urn_bridge.js", "apply_copilot.js", "popup.html", "popup.js"]


def _extension_dir():
    path = settings.PROJECT_DIR / "extension"
    if not (path / "manifest.json").exists():
        raise HTTPException(status_code=404, detail="Extension folder not found in the backend image")
    return path


@router.get("/extension/info")
async def extension_info():
    return {"version": json.loads((_extension_dir() / "manifest.json").read_text(encoding="utf-8"))["version"]}


@router.get("/extension/download")
async def extension_download():
    root = _extension_dir()
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        # one top-level folder, so "Extract here" gives the folder to select in chrome://extensions
        for name in EXTENSION_FILES:
            z.write(root / name, f"careerops-extension/{name}")
        for icon in sorted((root / "icons").iterdir()):
            z.write(icon, f"careerops-extension/icons/{icon.name}")
    return Response(buf.getvalue(), media_type="application/zip",
                    headers={"Content-Disposition": 'attachment; filename="careerops-extension.zip"'})


# ── Posts ────────────────────────────────────────────────────────────────
class GenerateRequest(BaseModel):
    market: Literal["br", "intl"] = "intl"
    inspiration_id: Optional[int] = None
    count: int = Field(2, ge=1, le=5)
    pillar: Optional[str] = None
    topic: Optional[str] = None
    source_notes: Optional[str] = None


class PostUpdate(BaseModel):
    body: Optional[str] = None
    scheduled_for: Optional[datetime] = None


class ApproveRequest(BaseModel):
    scheduled_for: Optional[datetime] = None


@router.get("/posts")
async def list_posts(status: Optional[str] = None):
    return {"posts": Copilot.list_posts(status)}


@router.post("/posts/generate")
async def generate_posts(req: GenerateRequest):
    try:
        return {"posts": await Copilot.generate_posts(req.count, req.pillar, req.topic, req.source_notes, req.market, req.inspiration_id)}
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e))


@router.patch("/posts/{post_id}")
async def update_post(post_id: int, req: PostUpdate):
    return _found(Copilot.update_post(post_id, req.body, req.scheduled_for))


@router.post("/posts/{post_id}/approve", dependencies=[Depends(require_approver)])
async def approve_post(post_id: int, req: ApproveRequest):
    return _found(Copilot.approve_post(post_id, req.scheduled_for))


@router.post("/posts/{post_id}/unapprove")
async def unapprove_post(post_id: int):
    return _found(Copilot.unapprove_post(post_id))


@router.post("/posts/{post_id}/publish", dependencies=[Depends(require_approver)])
async def publish_post(post_id: int):
    try:
        return Copilot.publish_post(post_id)
    except LinkedInApiError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/posts/{post_id}/mark-published")
async def mark_published(post_id: int):
    return _found(Copilot.mark_published_manually(post_id))


@router.delete("/posts/{post_id}")
async def discard_post(post_id: int):
    return _found(Copilot.discard_post(post_id))


# ── Inspirations (topics of interest saved from the feed) ────────────────
class InspirationIn(BaseModel):
    post_text: str = Field(..., min_length=20)
    post_url: Optional[str] = None
    author_name: Optional[str] = None
    author_headline: Optional[str] = None
    note: Optional[str] = None


@router.get("/inspirations")
async def list_inspirations():
    return {"items": Copilot.list_inspirations()}


@router.post("/inspirations")
async def add_inspiration(req: InspirationIn):
    return Copilot.add_inspiration(req.post_text, req.post_url, req.author_name, req.author_headline, req.note)


@router.get("/inspirations/missing-links")
async def inspirations_missing_links():
    """Saved posts without a link: the extension fills them in when the post appears on LinkedIn again."""
    return {"items": Copilot.missing_links()}


class PostLinkIn(BaseModel):
    post_url: str = Field(..., pattern=r"^https://www\.linkedin\.com/feed/update/urn:li:(activity|ugcPost|share|groupPost):[\d-]+/?$")


@router.patch("/inspirations/{item_id}/link")
async def set_inspiration_link(item_id: int, req: PostLinkIn):
    return _found(Copilot.set_post_link(item_id, req.post_url))


@router.delete("/inspirations/{item_id}")
async def delete_inspiration(item_id: int):
    return _found(Copilot.delete_inspiration(item_id))


# ── Engagement ───────────────────────────────────────────────────────────
class EngagementIn(BaseModel):
    post_text: str = Field(..., min_length=20)
    post_url: Optional[str] = None
    author_name: Optional[str] = None
    author_headline: Optional[str] = None
    other_comments: Optional[str] = None
    instruction: Optional[str] = None
    regenerate: bool = False
    angle: Optional[str] = None
    post_meta: Optional[Dict[str, Any]] = None


class EngagementUpdate(BaseModel):
    status: Optional[Literal["pending", "done", "skipped"]] = None
    comment_draft: Optional[str] = None


@router.get("/engagement/angles")
async def engagement_angles():
    from app.services.linkedin_copilot_service import COMMENT_ANGLES
    return [{"key": k, "label": v[0]} for k, v in COMMENT_ANGLES.items()]


@router.get("/engagement")
async def engagement_queue():
    return Copilot.engagement_queue()


@router.post("/engagement")
async def add_engagement(req: EngagementIn):
    try:
        return await Copilot.add_engagement(req.post_text, req.post_url, req.author_name, req.author_headline,
                                            req.other_comments, req.instruction, req.regenerate, req.angle,
                                            post_meta=req.post_meta)
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e))


class ReplyIn(BaseModel):
    post_text: str = Field(..., min_length=10)
    target_text: str = Field(..., min_length=1)
    thread: Optional[str] = None
    target_author: Optional[str] = None
    my_comment: Optional[str] = None
    my_name: Optional[str] = None
    author_name: Optional[str] = None
    instruction: Optional[str] = None
    previous_draft: Optional[str] = None


@router.post("/engagement/reply")
async def draft_reply(req: ReplyIn):
    """Drafts an answer to a reply in a comment thread (not stored: the extension inserts it and you send it)."""
    try:
        return await Copilot.draft_reply(**req.model_dump())
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e))


class ChatMessageIn(BaseModel):
    from_: Literal["me", "them"] = Field(..., alias="from")
    text: str = Field(..., max_length=6000)


class ChatSuggestIn(BaseModel):
    name: Optional[str] = Field(None, max_length=300)
    headline: Optional[str] = Field(None, max_length=500)
    profile_url: Optional[str] = Field(None, max_length=500)
    messages: List[ChatMessageIn] = Field(..., min_length=1, max_length=60)
    instruction: Optional[str] = Field(None, max_length=1000)


@router.post("/inbox/suggest")
async def inbox_suggest(req: ChatSuggestIn):
    """The conversation open in your browser: translation, who they are to you and the next message (not stored, not sent)."""
    from app.services.linkedin_inbox_service import InboxService
    try:
        return await InboxService.suggest(req.name, req.headline, [{"from": m.from_, "text": m.text} for m in req.messages],
                                          req.profile_url, req.instruction)
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e))


@router.patch("/engagement/{item_id}")
async def update_engagement(item_id: int, req: EngagementUpdate):
    return _found(Copilot.update_engagement(item_id, req.status, req.comment_draft))


# ── Prospects ────────────────────────────────────────────────────────────
class ProspectIn(BaseModel):
    profile_text: str = Field(..., min_length=20)
    profile_url: Optional[str] = None
    name: Optional[str] = None
    headline: Optional[str] = None
    company: Optional[str] = None


class ProspectUpdate(BaseModel):
    status: Optional[Literal["to_contact", "invited", "accepted", "replied", "skipped"]] = None
    note_draft: Optional[str] = None
    notes: Optional[str] = None


@router.get("/prospects")
async def list_prospects(status: Optional[str] = None):
    data = Copilot.list_prospects(status)
    ties = NetworkingService.job_ties(data["items"])   # people at the companies of your jobs: they get "Mensagem"
    for p in data["items"]:
        p["jobs"] = ties.get(p["id"], [])
    return data


@router.post("/prospects")
async def add_prospect(req: ProspectIn):
    try:
        return await Copilot.add_prospect(req.profile_text, req.profile_url, req.name, req.headline, req.company)
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e))


class PersonIn(BaseModel):
    profile_url: str
    name: Optional[str] = None
    headline: Optional[str] = None


class PeopleBatchIn(BaseModel):
    people: List[PersonIn] = Field(..., min_length=1, max_length=40)
    topic: Optional[str] = Field(None, max_length=600)   # the saved post they were found on


@router.post("/prospects/batch")
async def score_people(req: PeopleBatchIn):
    """Scores the people visible on a LinkedIn list page (search, My Network) and stores them as prospects."""
    try:
        return {"items": await Copilot.score_people([p.model_dump() for p in req.people], req.topic)}
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e))


class SeenPerson(BaseModel):
    name: Optional[str] = Field(None, max_length=300)
    profile_url: Optional[str] = None
    replied: bool = False


class ProspectCheckIn(BaseModel):
    connections: List[SeenPerson] = Field(default_factory=list, max_length=1000)
    conversations: List[SeenPerson] = Field(default_factory=list, max_length=500)
    sent: List[SeenPerson] = Field(default_factory=list, max_length=1000)


@router.post("/prospects/check")
async def check_prospects(req: ProspectCheckIn):
    """Prospects found among your sent invitations → invited; in your connections → accepted; replying in Messaging →
    replied. The extension reads those three lists on LinkedIn (no profile is opened, nothing is clicked)."""
    dump = lambda people: [p.model_dump() for p in people]
    return Copilot.check_prospects(dump(req.connections), dump(req.conversations), dump(req.sent))


@router.patch("/prospects/{item_id}")
async def update_prospect(item_id: int, req: ProspectUpdate):
    return _found(Copilot.update_prospect(item_id, req.status, req.note_draft, req.notes))


class MessageIn(BaseModel):
    instruction: Optional[str] = Field(None, max_length=1000)


class MessageSentIn(BaseModel):
    text: str = Field(..., min_length=3, max_length=3000)
    instruction: Optional[str] = None
    topic: Optional[str] = None
    stance: Optional[str] = None


@router.post("/prospects/{item_id}/message")
async def draft_message(item_id: int, req: MessageIn):
    """Message to someone at the company of one of your jobs: a connection note, or a DM once connected."""
    try:
        return _found(await NetworkingService.draft_message(item_id, req.instruction))
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e))


@router.post("/prospects/{item_id}/message/sent")
async def message_sent(item_id: int, req: MessageSentIn):
    """You sent the message on LinkedIn: stored on the prospect and in the line of thought."""
    return _found(NetworkingService.message_sent(item_id, req.text, req.instruction, req.topic, req.stance))


# ── Line of thought (what you already said, so new texts stay consistent) ─
class VoiceIn(BaseModel):
    kind: Literal["comment", "reply", "message", "post", "position"] = "position"
    text: str = Field(..., min_length=3, max_length=3000)
    context: Optional[str] = Field(None, max_length=4000)
    topic: Optional[str] = Field(None, max_length=200)
    stance: Optional[str] = Field(None, max_length=500)
    instruction: Optional[str] = Field(None, max_length=1000)
    post_url: Optional[str] = None
    pinned: bool = True   # positions you write are fixed by default


class VoiceUpdate(BaseModel):
    topic: Optional[str] = Field(None, max_length=200)
    stance: Optional[str] = Field(None, max_length=500)
    text: Optional[str] = Field(None, min_length=3, max_length=3000)
    pinned: Optional[bool] = None


class VoiceProfileIn(BaseModel):
    text: str = Field(..., max_length=6000)


@router.get("/voice")
async def list_voice(kind: Optional[str] = None, q: Optional[str] = None):
    return {"items": VoiceService.list(kind, q), **VoiceService.status()}


@router.post("/voice")
async def add_voice(req: VoiceIn):
    """A position you write (kind=position), or a text the extension saw you send (a reply in a comment thread)."""
    if req.kind == "position":
        return _found(VoiceService.add_position(req.text, req.topic, req.pinned))
    return _found(VoiceService.record(req.kind, req.text, req.context, req.topic, req.stance, req.instruction, req.post_url))


@router.patch("/voice/{item_id}")
async def update_voice(item_id: int, req: VoiceUpdate):
    return _found(VoiceService.update(item_id, req.model_dump()))


@router.delete("/voice/{item_id}")
async def delete_voice(item_id: int):
    return _found(VoiceService.delete(item_id))


@router.put("/voice-profile")
async def save_voice_profile(req: VoiceProfileIn):
    return VoiceService.save_profile(req.text)


@router.post("/voice-profile/consolidate")
async def consolidate_voice_profile():
    try:
        return await VoiceService.consolidate()
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e))


# ── Networking from the jobs (companies, people, posts, messages) ────────
class PlanMark(BaseModel):
    key: str = Field(..., pattern=r"^(contacts|companies|follow|posts):\d+$")
    done: bool = True


@router.get("/networking")
async def networking_plan():
    return {"plan": NetworkingService.latest()}


@router.post("/networking/generate")
async def generate_networking_plan():
    try:
        return {"plan": await NetworkingService.build()}
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e))


@router.patch("/networking/{plan_id}")
async def mark_networking_item(plan_id: int, req: PlanMark):
    _found(NetworkingService.mark(plan_id, req.key, req.done))
    return {"plan": NetworkingService.latest()}


# ── Capture from the browser extension (user-triggered only) ─────────────
class CaptureIn(BaseModel):
    url: str
    text: str = Field(..., min_length=20)
    title: Optional[str] = None


class EasyApplyField(BaseModel):
    key: str
    type: Literal["text", "textarea", "number", "select", "radio", "checkbox"] = "text"
    label: str = ""
    options: List[str] = []
    current: Optional[str] = None


class EasyApplyIn(BaseModel):
    job: dict = {}
    fields: List[EasyApplyField] = Field(..., max_length=100)   # a whole step, filled fields included (they are checked)


@router.post("/easy-apply/answers")
async def easy_apply_answers(req: EasyApplyIn):
    """Answers for one step of a LinkedIn Easy Apply form. The extension fills them in; the user reviews and submits."""
    try:
        return await Copilot.easy_apply_answers(req.job, [f.model_dump() for f in req.fields])
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e))


@router.post("/capture")
async def capture(req: CaptureIn):
    try:
        return await Copilot.capture(req.url, req.text, req.title)
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e))


# ── Weekly metrics ───────────────────────────────────────────────────────
class WeeklyMetricsIn(BaseModel):
    profile_views: Optional[int] = None
    search_appearances: Optional[int] = None
    post_impressions: Optional[int] = None
    recruiter_messages: Optional[int] = None
    interviews: Optional[int] = None
    notes: Optional[str] = None


@router.get("/metrics")
async def weekly_metrics(weeks: int = 8):
    return {"weeks": Copilot.weekly_summary(min(max(weeks, 1), 26))}


@router.put("/metrics/{week_start}")
async def save_weekly_metrics(week_start: date, req: WeeklyMetricsIn):
    return Copilot.save_weekly_metrics(week_start, req.model_dump())
