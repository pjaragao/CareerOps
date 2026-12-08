import threading
from datetime import timedelta

import pytest

from app.services import automation_service
from app.services.automation_service import AutomationService as Auto, _one, now
from app.services import content_guard


def comment(key="c1", text="Ótimo ponto", status="proposed", target_id=1, rank=10):
    return Auto.create_action("comment", key, "Post", f"https://www.linkedin.com/feed/update/urn:li:activity:{key}/",
                              {"text": text, "post_head": "Post", "post_url": "x"}, status=status, target_type="engagement", target_id=target_id, rank=rank)


def queued_follow(key="f1"):
    return Auto.create_action("follow", key, "Empresa", f"https://www.linkedin.com/company/{key}", {"url": key}, status="queued")


def claim(lane="linkedin_write"):
    return Auto.claim(lane, "test")


def status_of(action_id):
    return _one("SELECT status FROM public.automation_actions WHERE id = %s", (action_id,))["status"]


# ── Approval ─────────────────────────────────────────────────────────────
def test_nothing_runs_without_approval(db):
    comment()
    assert claim()["action"] is None


def test_approved_goes_with_what_you_approved(db):
    a = comment()
    Auto.approve(a["id"], "Texto editado por você")
    got = claim()["action"]
    assert got["id"] == a["id"] and got["payload"]["text"] == "Texto editado por você"


def test_same_thing_is_proposed_only_once(db):
    assert comment("same") and comment("same") is None


def test_a_tampered_action_is_refused(db, sql):
    a = comment()
    Auto.approve(a["id"])
    sql("""UPDATE public.automation_actions SET payload = jsonb_set(payload, '{text}', '"outro texto"') WHERE id = %s""", (a["id"],))
    assert claim() == {"action": None, "reason": "payload_changed"}
    assert status_of(a["id"]) == "needs_user"


def test_approving_a_forbidden_text_is_refused(db):
    a = comment(text="Trabalhei com solid waste")
    with pytest.raises(content_guard.BlockedContent):
        Auto.approve(a["id"])
    assert status_of(a["id"]) == "proposed"


def test_forbidden_text_is_caught_again_when_it_runs(db, add_job, sql):
    job = add_job(resume="CV com sanitary landfill")
    a = Auto.propose_job(job)
    sql("UPDATE public.automation_actions SET status = 'queued' WHERE id = %s", (a["id"],))
    assert claim()["reason"] == "content_blocked"
    assert status_of(a["id"]) == "needs_user"


def test_approving_a_job_brings_it_to_the_board(db, add_job, sql):
    job = add_job()
    Auto.approve(Auto.propose_job(job)["id"])
    assert sql("SELECT status FROM public.job_listings WHERE id = %s", (job["id"],))[0]["status"] == "new"


def test_rejecting_a_job_never_brings_it_back(db, add_job, sql):
    from app.services.job_search_service import JobSearchService
    job = add_job("777")
    Auto.reject(Auto.propose_job(job)["id"])
    assert sql("SELECT status FROM public.job_listings WHERE id = %s", (job["id"],))[0]["status"] == "archived"
    assert JobSearchService.unseen(["777", "778"])["unseen"] == ["778"]


# ── What stops it ────────────────────────────────────────────────────────
def test_off_hands_out_nothing(db):
    Auto.update_state(mode="off")
    queued_follow()
    assert claim() == {"action": None, "reason": "off"}


def test_halt_stops_everything_until_you_resume(db):
    queued_follow()
    Auto.halt("Parado por você")
    assert claim()["reason"] == "halted"
    assert claim("ats")["reason"] == "halted"
    Auto.resume()
    assert claim()["action"]


def test_outside_the_window_nothing_is_claimed(db, monkeypatch):
    cfg = {**db, "automation": {**db["automation"], "window": {"start_hour": 3, "end_hour": 3}}}
    monkeypatch.setattr(automation_service, "config", lambda: cfg)
    queued_follow()
    assert claim()["reason"] == "outside_window"


def test_a_warning_from_linkedin_stops_the_lanes_and_lowers_the_ramp(db):
    queued_follow("a")
    got = claim()["action"]
    Auto.escalate(got["id"], "checkpoint", "tela de verificação", source="worker")
    state = Auto.state()
    assert set(state["halted_lanes"]) == {"linkedin_read", "linkedin_write"} and state["ramp_step"] == 1
    assert claim()["reason"] == "halted" and claim("linkedin_read")["reason"] == "halted"
    assert claim("ats")["reason"] != "halted"   # company sites don't use the LinkedIn session
    assert status_of(got["id"]) == "queued"


def test_session_lost_opens_the_login_for_you(db):
    got = (queued_follow(), claim()["action"])[1]
    Auto.escalate(got["id"], "session_expired", source="worker")
    assert Auto.state()["session_status"] == "logged_out"


def test_writes_keep_a_gap(db, monkeypatch):
    cfg = {**db, "automation": {**db["automation"], "write_gap_minutes": [5, 20]}}
    monkeypatch.setattr(automation_service, "config", lambda: cfg)
    queued_follow("a"), queued_follow("b")
    first = claim()["action"]
    Auto.complete(first["id"], "dry_run")
    assert claim()["reason"] == "gap"
    assert timedelta(minutes=4) < Auto.state()["next_write_at"] - now() <= timedelta(minutes=21)


def test_one_write_at_a_time(db):
    queued_follow("a"), queued_follow("b")
    assert claim()["action"]
    assert claim()["reason"] == "lane_busy"


def test_daily_limit(db, sql):
    sql("UPDATE public.automation_limits SET step2 = 1 WHERE kind = 'follow'")
    try:
        queued_follow("a"), queued_follow("b")
        Auto.complete(claim()["action"]["id"], "dry_run")
        assert claim() == {"action": None, "reason": "empty"}
        assert next(l for l in Auto.limits() if l["kind"] == "follow")["left"] == 0
    finally:
        sql("UPDATE public.automation_limits SET step2 = 10 WHERE kind = 'follow'")


def test_a_write_that_stopped_before_the_final_click_does_not_use_the_limit(db, sql):
    sql("UPDATE public.automation_limits SET step2 = 1 WHERE kind = 'follow'")
    try:
        queued_follow("a"), queued_follow("b")
        Auto.escalate(claim()["action"]["id"], "selector_not_found", "sem botão")   # nothing was clicked
        assert next(l for l in Auto.limits() if l["kind"] == "follow")["left"] == 1
        got = claim()["action"]
        assert next(l for l in Auto.limits() if l["kind"] == "follow")["left"] == 0   # running counts
        Auto.complete(got["id"], "executed")
        Auto.verify(got["id"], False)   # clicked, not seen yet: it may have gone out
        assert next(l for l in Auto.limits() if l["kind"] == "follow")["left"] == 0
    finally:
        sql("UPDATE public.automation_limits SET step2 = 10 WHERE kind = 'follow'")


def test_ramp_goes_by_steps(db, sql):
    sql("UPDATE public.automation_state SET ramp_step = 0")
    assert next(l for l in Auto.limits() if l["kind"] == "apply")["limit"] == 3
    sql("UPDATE public.automation_state SET ramp_step_at = NOW() - INTERVAL '8 days'")
    Auto.housekeeping()
    assert Auto.state()["ramp_step"] == 1


def test_the_step_you_pick_stays_when_the_climb_is_off(db, sql, client):
    from tests.conftest import APPROVER, BOT
    assert client.patch("/api/automation/state", json={"ramp_step": 0, "ramp_auto": False}, headers=BOT).status_code == 401
    assert client.patch("/api/automation/state", json={"ramp_step": 0, "ramp_auto": False}, headers=APPROVER).status_code == 200
    assert next(l for l in Auto.limits() if l["kind"] == "apply")["limit"] == 3
    sql("UPDATE public.automation_state SET ramp_step_at = NOW() - INTERVAL '8 days'")
    Auto.housekeeping()
    assert Auto.state()["ramp_step"] == 0
    Auto.update_state(ramp_auto=True)
    Auto.housekeeping()
    assert Auto.state()["ramp_step"] == 1


def test_you_set_each_step_of_a_limit(db, sql, client):
    from tests.conftest import APPROVER
    try:
        assert client.put("/api/automation/limits/comment", json={"step0": 1, "step1": 2, "step2": 4}, headers=APPROVER).status_code == 200
        assert next(l for l in Auto.limits() if l["kind"] == "comment")["limit"] == 4   # tests run on step 2
        assert client.put("/api/automation/limits/nope", json={"step0": 1, "step1": 2, "step2": 4}, headers=APPROVER).status_code == 404
    finally:
        sql("UPDATE public.automation_limits SET step0 = 3, step1 = 5, step2 = 10 WHERE kind = 'comment'")


def test_ramp_does_not_climb_while_halted(db, sql):
    sql("UPDATE public.automation_state SET ramp_step = 0, ramp_step_at = NOW() - INTERVAL '8 days', halted_at = NOW()")
    Auto.housekeeping()
    assert Auto.state()["ramp_step"] == 0


def test_invites_stop_for_a_week_at_the_limit_and_the_rest_goes_on(db, sql):
    a = Auto.create_action("connect", "p1", "Ana", "https://www.linkedin.com/in/ana", {}, status="queued", target_type="prospect", target_id=1)
    got = claim()["action"]
    Auto.escalate(got["id"], "weekly_invite_limit")
    assert Auto.state()["invites_paused_until"] > now() + timedelta(days=6)
    assert status_of(a["id"]) == "queued"
    Auto.create_action("connect", "p2", "Bia", "https://www.linkedin.com/in/bia", {}, status="queued", target_type="prospect", target_id=2)
    queued_follow("still-goes")
    assert claim()["action"]["kind"] == "follow"


def test_concurrent_claims_never_hand_the_same_action_twice(db, monkeypatch):
    for i in range(6):
        Auto.create_action("search", f"s{i}", "busca", "u", {}, status="queued")
    cfg = {**db, "automation": {**db["automation"], "lanes": {"linkedin_read": 6}, "max_windows": 6}}
    monkeypatch.setattr(automation_service, "config", lambda: cfg)
    got, lock = [], threading.Lock()

    def work():
        action = Auto.claim("linkedin_read", "t")["action"]
        with lock:
            got.append(action and action["id"])

    threads = [threading.Thread(target=work) for _ in range(6)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    ids = [g for g in got if g]
    assert len(ids) == 6 and len(set(ids)) == 6


# ── The final click ──────────────────────────────────────────────────────
def state(**kw):
    return {"mode": "live", "account_kind": "main", "allow_final_submit": True, "confirm_submit_left": 0, "halted_lanes": [], **kw}


def test_a_test_account_never_submits(db):
    assert Auto._allow_final(state(account_kind="test"), "apply", None) is False


def test_submit_needs_all_the_locks(db, monkeypatch):
    assert Auto._allow_final(state(), "apply", None) is True
    assert Auto._allow_final(state(mode="dry_run"), "apply", None) is False
    assert Auto._allow_final(state(allow_final_submit=False), "apply", None) is False
    monkeypatch.setattr(automation_service.settings, "AUTOMATION_ALLOW_FINAL_SUBMIT", False)
    assert Auto._allow_final(state(), "apply", None) is False


def test_test_account_only_touches_allowed_targets(db, monkeypatch):
    cfg = {**db, "test_account": {"allowed_targets": ["https://www.linkedin.com/feed/update/mine/"]}}
    monkeypatch.setattr(automation_service, "config", lambda: cfg)
    assert Auto._allow_final(state(account_kind="test"), "comment", "https://www.linkedin.com/feed/update/mine/") is True
    assert Auto._allow_final(state(account_kind="test"), "comment", "https://www.linkedin.com/feed/update/theirs/") is False
    assert Auto._allow_final(state(account_kind="test"), "connect", "https://www.linkedin.com/in/stranger") is False


def test_an_executed_report_without_permission_stops_everything(db):
    Auto.update_state(account_kind="test")
    queued_follow()
    got = claim()["action"]
    Auto.update_state(mode="dry_run")
    Auto.complete(got["id"], "executed", {})
    assert "all" in Auto.state()["halted_lanes"]


def test_first_submissions_wait_for_your_click(db, add_job, sql):
    sql("UPDATE public.automation_state SET confirm_submit_left = 3")
    job = add_job()
    a = Auto.propose_job(job)
    sql("UPDATE public.automation_actions SET status = 'queued' WHERE id = %s", (a["id"],))
    got = claim()["action"]
    assert got["allow_final"] and got["confirm_required"]
    Auto.ready_to_submit(got["id"], [{"label": "x", "value": "y"}])
    assert status_of(got["id"]) == "awaiting_confirm"
    info = Auto.run_info(got["id"])
    assert info["confirm_required"] and not info["confirmed"]
    Auto.confirm_submit(got["id"])
    info = Auto.run_info(got["id"])
    assert info["confirmed"] and not info["confirm_required"]
    assert Auto.state()["confirm_submit_left"] == 2


def test_your_ok_after_the_wait_ran_out_sends_it_without_another_wait(db, add_job, sql):
    sql("UPDATE public.automation_state SET confirm_submit_left = 3")
    a = Auto.propose_job(add_job())
    sql("UPDATE public.automation_actions SET status = 'queued' WHERE id = %s", (a["id"],))
    got = claim()["action"]
    Auto.ready_to_submit(got["id"], [])
    sql("UPDATE public.automation_actions SET status = 'needs_user', error_code = 'confirm_timeout' WHERE id = %s", (got["id"],))
    assert Auto.confirm_submit(got["id"])["status"] == "queued"
    again = claim()["action"]
    assert again["id"] == got["id"] and not again["confirm_required"] and again["confirmed"]
    assert Auto.state()["confirm_submit_left"] == 2   # one OK, counted once


def test_nonce_is_required_for_the_extension(db):
    queued_follow()
    got = claim()["action"]
    assert Auto.run_info(got["id"], "wrong") is None
    assert Auto.run_info(got["id"], got["nonce"])["id"] == got["id"]


# ── Never twice ──────────────────────────────────────────────────────────
def test_done_only_after_the_page_shows_it(db, add_job, sql):
    job = add_job()
    a = Auto.propose_job(job)
    sql("UPDATE public.automation_actions SET status = 'queued' WHERE id = %s", (a["id"],))
    got = claim()["action"]
    Auto.complete(got["id"], "executed", {"fields": []})
    assert status_of(got["id"]) == "verifying"
    assert sql("SELECT status FROM public.job_listings WHERE id = %s", (job["id"],))[0]["status"] == "discovered"
    Auto.verify(got["id"], True, {"url": "x"})
    assert status_of(got["id"]) == "done"
    row = sql("SELECT status, applied_via_bot, applied_at FROM public.job_listings WHERE id = %s", (job["id"],))[0]
    assert row["status"] == "applied" and row["applied_via_bot"] and row["applied_at"]


def test_clicked_but_not_seen_is_looked_at_again_then_asks_you_never_repeats(db, sql):
    queued_follow()
    got = claim()["action"]
    Auto.complete(got["id"], "executed")
    Auto.verify(got["id"], False)
    assert status_of(got["id"]) == "unknown_outcome"
    sql("UPDATE public.automation_actions SET scheduled_for = NULL WHERE id = %s", (got["id"],))
    again = claim()["action"]
    assert again["verify_only"] is True
    Auto.verify(again["id"], False)
    assert status_of(got["id"]) == "needs_user"
    assert _one("SELECT attempts FROM public.automation_actions WHERE id = %s", (got["id"],))["attempts"] == 1


def test_a_crash_is_never_assumed_either_way(db, sql):
    queued_follow()
    got = claim()["action"]
    sql("UPDATE public.automation_actions SET lease_until = NOW() - INTERVAL '1 minute' WHERE id = %s", (got["id"],))
    Auto.housekeeping()
    assert status_of(got["id"]) == "unknown_outcome"
    again = claim()["action"]
    assert again["verify_only"] is True and again["id"] == got["id"]
    Auto.verify(got["id"], True, {})
    assert status_of(got["id"]) == "done"


def test_crash_before_the_click_runs_again_only_after_looking(db, sql):
    queued_follow()
    got = claim()["action"]
    Auto.abort(got["id"], "docker kill")
    assert status_of(got["id"]) == "unknown_outcome"
    assert claim()["action"]["verify_only"] is True
    Auto.verify(got["id"], False)
    assert status_of(got["id"]) == "queued"
    assert _one("SELECT scheduled_for FROM public.automation_actions WHERE id = %s", (got["id"],))["scheduled_for"] > now()


def test_what_may_have_gone_out_never_goes_to_claude(db):
    queued_follow()
    got = claim()["action"]
    Auto.complete(got["id"], "executed")
    Auto.escalate(got["id"], "unexpected_layout", "o navegador caiu", source="worker")
    row = _one("SELECT status, error_text FROM public.automation_actions WHERE id = %s", (got["id"],))
    assert row["status"] == "needs_user" and "Pode já ter sido enviado" in row["error_text"]
    assert Auto.claude_claim("r")["action"] is None


def test_a_retry_after_keeps_it_out_of_the_queue_for_a_while(db):
    queued_follow()
    got = claim()["action"]
    Auto.abort(got["id"], "no browser", 120)
    assert status_of(got["id"]) == "queued"   # no window ever opened: a new attempt, not a check (2026-11-19)
    assert claim()["action"] is None


def test_a_read_that_crashes_just_runs_again(db, sql):
    a = Auto.create_action("search", "s", "busca", "u", {}, status="queued")
    got = claim("linkedin_read")["action"]
    sql("UPDATE public.automation_actions SET lease_until = NOW() - INTERVAL '1 minute' WHERE id = %s", (got["id"],))
    Auto.housekeeping()
    assert status_of(a["id"]) == "queued"


def test_a_dry_run_changes_nothing_else(db, add_job, sql):
    job = add_job()
    a = Auto.propose_job(job)
    sql("UPDATE public.automation_actions SET status = 'queued' WHERE id = %s", (a["id"],))
    got = claim()["action"]
    Auto.complete(got["id"], "dry_run", {"reached_final_step": True})
    assert status_of(got["id"]) == "done"
    assert sql("SELECT status FROM public.job_listings WHERE id = %s", (job["id"],))[0]["status"] == "discovered"


# ── Where a failure goes ─────────────────────────────────────────────────
@pytest.mark.parametrize("code,expected", [("selector_not_found", "escalated"), ("step_stuck", "escalated"), ("unknown_required_question", "needs_user"),
                                           ("captcha", "needs_user"), ("account_required", "needs_user"), ("whatever_else", "needs_user"),
                                           ("already_following", "discarded"), ("post_deleted", "discarded")])
def test_routing(db, code, expected):
    queued_follow()
    got = claim()["action"]
    Auto.escalate(got["id"], code, "x")
    assert status_of(got["id"]) == expected


def test_already_applied_marks_the_job(db, add_job, sql):
    job = add_job()
    a = Auto.propose_job(job)
    sql("UPDATE public.automation_actions SET status = 'queued' WHERE id = %s", (a["id"],))
    Auto.escalate(claim()["action"]["id"], "already_applied")
    assert sql("SELECT status FROM public.job_listings WHERE id = %s", (job["id"],))[0]["status"] == "applied"


def test_an_answer_goes_to_the_bank_and_back_to_the_queue(db, sql):
    queued_follow()
    got = claim()["action"]
    Auto.escalate(got["id"], "unknown_required_question", "x", [{"label": "Notice period?"}])
    Auto.answer(got["id"], [{"question": "Notice period?", "answer": "30 days"}])
    assert status_of(got["id"]) == "queued"
    assert Auto.known_answer("Notice period? *", "text") == "30 days"


def test_handoff_stays_with_you_while_company_sites_are_off(db):
    queued_follow()
    got = claim()["action"]
    Auto.handoff(got["id"], "https://boards.greenhouse.io/acme/jobs/1")
    row = _one("SELECT status, error_code FROM public.automation_actions WHERE id = %s", (got["id"],))
    assert row["status"] == "needs_user" and row["error_code"] == "external_manual"


def test_handoff_moves_to_the_browser_without_your_session(db, monkeypatch):
    cfg = {**db, "jobs": {**db["jobs"], "external_apply": True}}
    monkeypatch.setattr(automation_service, "config", lambda: cfg)
    queued_follow()
    got = claim()["action"]
    Auto.handoff(got["id"], "https://boards.greenhouse.io/acme/jobs/1")
    row = _one("SELECT status, lane, target_url FROM public.automation_actions WHERE id = %s", (got["id"],))
    assert (row["status"], row["lane"]) == ("queued", "ats") and "greenhouse" in row["target_url"]


# ── Claude fallback ──────────────────────────────────────────────────────
def stuck():
    queued_follow()
    got = claim()["action"]
    Auto.escalate(got["id"], "selector_not_found", "sem botão")
    return got


def test_claude_takes_what_is_stuck_once(db):
    got = stuck()
    first = Auto.claude_claim("r")["action"]
    assert first["id"] == got["id"] and first["dossier"]["why_stuck"] == "sem botão"
    assert Auto.claude_claim("r") == {"action": None, "reason": "empty"}
    Auto.claude_result(got["id"], first["run_id"], "failed", "não deu")
    assert status_of(got["id"]) == "needs_user"


def test_claude_saying_done_is_not_enough(db):
    got = stuck()
    first = Auto.claude_claim("r")["action"]
    Auto.claude_result(got["id"], first["run_id"], "done", "feito")
    assert status_of(got["id"]) == "unknown_outcome"
    check = claim()["action"]
    assert check["verify_only"] is True
    Auto.verify(check["id"], False)
    assert status_of(got["id"]) == "unknown_outcome"   # one more look; never a second click


def test_claude_going_off_target_stops_the_lane(db):
    got = stuck()
    first = Auto.claude_claim("r")["action"]
    Auto.claude_result(got["id"], first["run_id"], "done", "feito", audit_flags=["navegou para fora do alvo"])
    assert status_of(got["id"]) == "needs_user"
    assert "linkedin_write" in Auto.state()["halted_lanes"]


def test_claude_daily_cap(db, monkeypatch, sql):
    cfg = {**db, "claude": {"per_day": 1, "lanes": ["linkedin_write"]}}
    monkeypatch.setattr(automation_service, "config", lambda: cfg)
    got = stuck()
    Auto.claude_result(got["id"], Auto.claude_claim("r")["action"]["run_id"], "failed", "x")
    assert Auto.claude_claim("r") == {"action": None, "reason": "daily_cap"}


def test_a_stuck_action_goes_to_you_when_claude_is_off_for_that_lane(db, monkeypatch):
    cfg = {**db, "claude": {"per_day": 15, "lanes": ["ats"]}}
    monkeypatch.setattr(automation_service, "config", lambda: cfg)
    got = stuck()
    assert status_of(got["id"]) == "needs_user"


def test_the_dossier_carries_no_secrets(db, add_job, sql):
    job = add_job()
    a = Auto.propose_job(job)
    sql("UPDATE public.automation_actions SET status = 'queued' WHERE id = %s", (a["id"],))
    got = claim()["action"]
    Auto.escalate(got["id"], "step_stuck", "x")
    dossier = Auto.claude_claim("r")["action"]["dossier"]
    text = str(dossier)
    assert "worker-token" not in text and "approver-token" not in text
    assert dossier["facts"]["salary_expectation"]["abroad_usd_monthly"] == 7000
    assert dossier["files"]["resume"].startswith(f"/tmp/careerops-run/{got['id']}/")


# ── Proposals and expiry ─────────────────────────────────────────────────
def test_proposals_come_from_what_is_ready(db, sql, add_job):
    sql("INSERT INTO public.linkedin_prospects (profile_url, name, fit, status) VALUES ('https://www.linkedin.com/in/ana', 'Ana', 80, 'to_contact'), (NULL, 'Sem link', 90, 'to_contact')")
    sql("INSERT INTO public.linkedin_engagement (post_url, post_text, comment_draft, relevance) VALUES ('https://www.linkedin.com/feed/update/urn:li:activity:1/', 'Texto do post aqui', 'Comentário', 70), (NULL, 'Sem link no post', 'Comentário', 70)")
    add_job("200", status="new", resume=None, cover=None)
    add_job("201", status="applied")
    assert Auto.sync_proposals() == 3
    assert Auto.sync_proposals() == 0
    box = Auto.inbox()
    assert len(box["connect"]) == 1 and len(box["comment"]) == 1 and len(box["apply"]) == 1


def test_newest_job_first(db, add_job):
    old = add_job("1", posted_at=now() - timedelta(hours=40))
    new = add_job("2", posted_at=now() - timedelta(hours=2), title="Another role")   # same title = the same job (2026-11-19)
    Auto.propose_job(old), Auto.propose_job(new)
    assert [a["target_id"] for a in Auto.inbox()["apply"]] == [new["id"], old["id"]]


def test_approval_expires(db, sql):
    a = comment()
    Auto.approve(a["id"])
    sql("UPDATE public.automation_actions SET expires_at = NOW() - INTERVAL '1 minute' WHERE id = %s", (a["id"],))
    assert claim()["action"] is None
    Auto.housekeeping()
    assert status_of(a["id"]) == "expired"


def test_documents_are_made_only_after_approval_and_then_it_queues(db, add_job, sql, monkeypatch):
    calls = []

    async def fake_docs(job_id):
        calls.append(job_id)
        sql("UPDATE public.job_listings SET resume_markdown = 'CV gerado', cover_letter = 'Carta' WHERE id = %s", (job_id,))

    monkeypatch.setattr("app.services.job_pipeline_service.JobPipelineService.generate_docs", staticmethod(fake_docs))
    job = add_job(resume=None, cover=None)
    a = Auto.propose_job(job)
    Auto.prepare_documents()
    assert calls == []
    Auto.approve(a["id"])
    Auto.prepare_documents()
    assert calls == [job["id"]] and status_of(a["id"]) == "queued"


def test_first_cvs_wait_for_your_reading(db, add_job, sql, monkeypatch):
    async def fake_docs(job_id):
        pass

    monkeypatch.setattr("app.services.job_pipeline_service.JobPipelineService.generate_docs", staticmethod(fake_docs))
    sql("UPDATE public.automation_state SET review_cv_left = 20")
    a = Auto.propose_job(add_job())
    Auto.approve(a["id"])
    Auto.prepare_documents()
    assert status_of(a["id"]) == "review_docs"
    Auto.approve_docs(a["id"])
    assert status_of(a["id"]) == "queued" and Auto.state()["review_cv_left"] == 19


def test_documents_that_fail_come_to_you(db, add_job, sql, monkeypatch):
    async def boom(job_id):
        raise content_guard.BlockedContent("cita assunto protegido")

    monkeypatch.setattr("app.services.job_pipeline_service.JobPipelineService.generate_docs", staticmethod(boom))
    a = Auto.propose_job(add_job(resume=None))
    Auto.approve(a["id"])
    Auto.prepare_documents()
    assert status_of(a["id"]) == "needs_user"


def test_tick_does_only_the_books_while_off(db, sql):
    from app.services.job_search_service import JobSearchService
    JobSearchService.ensure_seeds()
    Auto.update_state(mode="off")
    Auto.tick()
    assert sql("SELECT COUNT(*) AS n FROM public.automation_actions")[0]["n"] == 0


def test_a_login_link_works_once(db, client):
    from tests.conftest import APPROVER, BOT
    assert client.post("/api/automation/login-links", headers=BOT).status_code == 401
    url = client.post("/api/automation/login-links", headers=APPROVER).json()["url"]
    code = url.split("codigo=")[1]
    first = client.post("/api/automation/login-links/redeem", json={"code": code})
    assert first.status_code == 200 and first.json()["token"] == APPROVER["X-CareerOps-Token"]
    assert client.post("/api/automation/login-links/redeem", json={"code": code}).status_code == 410


def test_an_expired_login_link_gives_nothing(db, client, sql):
    url = Auto.login_link()
    sql("UPDATE public.automation_login_links SET expires_at = NOW() - INTERVAL '1 minute'")
    assert client.post("/api/automation/login-links/redeem", json={"code": url.split("codigo=")[1]}).status_code == 410


# ── Revising a comment with the AI before approving ─────────────────────
def test_the_ai_rewrites_a_comment_from_your_edit_and_it_waits_again(db, sql, monkeypatch):
    import asyncio
    seen = {}

    async def fake_skill(path, context, model_key="ai_model_writing"):
        seen.update(context)
        return {"relevance": 80, "reason": "Tema seu", "comment": "Versão mais curta"}

    monkeypatch.setattr("app.services.linkedin_copilot_service._skill", fake_skill)
    url = "https://www.linkedin.com/feed/update/urn:li:activity:9/"
    eid = _one("INSERT INTO public.linkedin_engagement (post_url, post_text, comment_draft, relevance, status) "
               "VALUES (%s, 'Texto do post', 'Rascunho', 60, 'pending') RETURNING id", (url,))["id"]
    a = comment(target_id=eid)
    out = asyncio.run(Auto.revise(a["id"], "mais curto", "Meu texto editado"))
    assert seen["instruction"] == "mais curto" and seen["previous_draft"] == "Meu texto editado"
    assert out["payload"]["text"] == "Versão mais curta" and out["fit"] == 80 and out["status"] == "proposed"
    assert _one("SELECT comment_draft FROM public.linkedin_engagement WHERE id = %s", (eid,))["comment_draft"] == "Versão mais curta"


def test_every_kind_of_comment_comes_from_one_call_and_switching_is_free(db, sql, monkeypatch):
    import asyncio
    from app.services.linkedin_copilot_service import LinkedInCopilotService as Copilot, COMMENT_ANGLES
    calls = []

    async def fake_skill(path, context, model_key="ai_model_writing"):
        calls.append(context)
        return {"relevance": 80, "reason": "Tema seu", "comment": "insight v1",
                "post_pattern": "tese", "recommended_angle": "insight", "pattern_reason": "Post de tese técnica",
                "variants": {k: f"{k} v{len(calls)}" for k in COMMENT_ANGLES} | {"intruso": "x"}}

    monkeypatch.setattr("app.services.linkedin_copilot_service._skill", fake_skill)
    url = "https://www.linkedin.com/feed/update/urn:li:activity:7/"
    item = asyncio.run(Copilot.add_engagement("Um post sobre modelos de dados", url))
    assert len(calls) == 1 and [k for k, *_ in calls[0]["angles"]] == list(COMMENT_ANGLES)
    assert item["comment_draft"] == "insight v1" and set(item["comment_variants"]) == set(COMMENT_ANGLES)
    Auto.sync_proposals()
    a = _one("SELECT * FROM public.automation_actions WHERE kind = 'comment'")
    assert a["payload"]["variants"]["contraponto"] == "contraponto v1" and a["payload"]["post_full"] == "Um post sobre modelos de dados"
    # another kind (and legacy alias mapping): already drafted, no new AI call
    out = asyncio.run(Auto.revise(a["id"], "", angle="elogio"))
    assert len(calls) == 1 and out["payload"]["text"] == "sintese v1"
    # a request of yours: a new call, all the versions again
    out = asyncio.run(Auto.revise(a["id"], "mais curto"))
    assert len(calls) == 2 and out["payload"]["variants"]["pergunta"] == "pergunta v2"


def test_only_a_comment_still_to_approve_can_be_revised(db):
    import asyncio
    a = comment(status="queued")
    assert asyncio.run(Auto.revise(a["id"], "mais curto")) is None


def test_outside_the_window_what_you_approved_goes_and_executar_agora_goes_first(db, monkeypatch):
    cfg = {**db, "automation": {**db["automation"], "window": {"start_hour": 3, "end_hour": 3}}}
    monkeypatch.setattr(automation_service, "config", lambda: cfg)
    later, now_ = comment("later"), comment("now")
    Auto.approve(later["id"])
    Auto.approve(now_["id"], run_now=True)
    got = claim()["action"]
    assert got["id"] == now_["id"]
    assert status_of(later["id"]) == "queued"


def test_executar_agora_still_respects_the_stop(db, monkeypatch):
    cfg = {**db, "automation": {**db["automation"], "window": {"start_hour": 3, "end_hour": 3}}}
    monkeypatch.setattr(automation_service, "config", lambda: cfg)
    Auto.approve(comment()["id"], run_now=True)
    Auto.halt("teste")
    assert claim()["reason"] == "halted"


def test_batch_approval_can_run_now(db, client):
    from tests.conftest import APPROVER
    a, b = comment("a"), comment("b")
    r = client.post("/api/automation/approve-batch", json={"ids": [a["id"], b["id"]], "run_now": True}, headers=APPROVER)
    assert r.json()["approved"] == [a["id"], b["id"]]
    assert _one("SELECT COUNT(*) AS n FROM public.automation_actions WHERE run_now")["n"] == 2


def test_what_you_approve_or_retry_ignores_the_window_and_the_limit(db, sql, monkeypatch):
    """The window and the limits hold back only the automations (2026-11-04)."""
    sql("UPDATE public.automation_limits SET step2 = 1 WHERE kind = 'follow'")
    try:
        Auto.complete((queued_follow("auto1"), claim()["action"])[1]["id"], "dry_run")   # the automation used the limit
        queued_follow("auto2")
        mine = comment("mine", status="proposed")
        cfg = {**db, "automation": {**db["automation"], "window": {"start_hour": 3, "end_hour": 3}}}
        monkeypatch.setattr(automation_service, "config", lambda: cfg)
        Auto.approve(mine["id"])
        got = claim()["action"]
        assert got["id"] == mine["id"]
        Auto.complete(got["id"], "dry_run")
        assert next(l for l in Auto.limits() if l["kind"] == "comment")["used"] == 0
        assert claim()["reason"] == "outside_window"   # the automation still waits
        mine_follow = queued_follow("mine2")
        sql(f"UPDATE public.automation_actions SET status = 'needs_user', error_code = 'selector_not_found' WHERE id = {mine_follow['id']}")
        Auto.retry(mine_follow["id"])
        assert claim()["action"]["id"] == mine_follow["id"]   # retried: past the window and the spent follow limit
    finally:
        sql("UPDATE public.automation_limits SET step2 = 10 WHERE kind = 'follow'")


def test_de_novo_after_a_failed_check_sends_again_instead_of_checking_forever(db, sql):
    got = (queued_follow("vf"), claim()["action"])[1]
    # as invite 35 on 2026-11-05: clicked by the old flow, looked at twice, nothing on the page
    sql(f"""UPDATE public.automation_actions SET status = 'needs_user', error_code = 'verify_failed', lease_owner = NULL,
              result = '{{"executed": true, "recheck": true}}' WHERE id = {got['id']}""")
    again = Auto.retry(got["id"])
    assert again["status"] == "queued" and not again["result"].get("executed") and again["result"]["previous"]["executed"]
    assert claim()["action"]["id"] == got["id"]   # a real send, not only a look


def test_an_invite_the_page_proves_not_sent_goes_to_claude_not_to_you(db):
    """2026-11-05 (Gavin Nicholls): reloaded, sent list read, Connect still offered: nothing went out."""
    got = Auto.create_action("connect", "ns", "Pessoa", "https://www.linkedin.com/in/ns", {"name": "Pessoa"}, status="queued")
    claimed = claim()["action"]
    assert claimed["id"] == got["id"]
    _one("UPDATE public.automation_actions SET status = 'verifying', result = '{\"executed\": true}' WHERE id = %s RETURNING id", (got["id"],))
    Auto.verify(got["id"], False, {"not_sent": True})
    row = _one("SELECT status, error_code, result FROM public.automation_actions WHERE id = %s", (got["id"],))
    assert row["error_code"] == "unexpected_layout" and not row["result"].get("executed") and row["result"]["previous"]["executed"]
    assert row["status"] in ("escalated", "needs_user")   # Claude when its lane is on, else you, told it did not go out


# ── Token plan, phase 0: what is checked before a Claude run is spent ──────
def test_a_run_records_model_and_tokens_and_spends_the_budget(db, sql):
    got = stuck()
    first = Auto.claude_claim("r")["action"]
    usage = {"model": "claude-haiku-5-5", "input_tokens": 10, "output_tokens": 20, "cache_read_tokens": 300, "cache_write_tokens": 40}
    Auto.claude_result(got["id"], first["run_id"], "failed", "não deu", usage=usage)
    run = _one("SELECT * FROM public.automation_runs WHERE id = %s", (first["run_id"],))
    assert run["model"] == "claude-haiku-5-5" and run["input_tokens"] == 10 and run["cache_read_tokens"] == 300 and run["result_class"] == "failed"
    assert _one("SELECT tokens_spent FROM public.automation_actions WHERE id = %s", (got["id"],))["tokens_spent"] == 370


def test_an_action_over_its_token_budget_goes_to_you(db, sql):
    got = stuck()
    sql("UPDATE public.automation_actions SET tokens_spent = 99999999 WHERE id = %s", (got["id"],))
    assert Auto.claude_claim("r")["action"] is None
    assert _one("SELECT status, error_code FROM public.automation_actions WHERE id = %s", (got["id"],)) == {"status": "needs_user", "error_code": "token_budget"}


def test_a_provider_error_trips_the_breaker_and_does_not_count(db):
    got = stuck()
    first = Auto.claude_claim("r")["action"]
    Auto.claude_result(got["id"], first["run_id"], "failed", "Claude AI usage limit reached", provider_error=True)
    row = _one("SELECT status, claude_attempts, last_run_fingerprint FROM public.automation_actions WHERE id = %s", (got["id"],))
    assert row == {"status": "escalated", "claude_attempts": 0, "last_run_fingerprint": None}
    assert Auto.claude_claim("r") == {"action": None, "reason": "breaker"}


def test_nothing_new_since_the_last_run_means_no_new_run(db, sql):
    got = stuck()
    first = Auto.claude_claim("r")["action"]
    sql("UPDATE public.automation_actions SET status = 'escalated' WHERE id = %s", (got["id"],))   # an automatic retry
    assert Auto.claude_claim("r")["action"] is None
    assert _one("SELECT error_code FROM public.automation_actions WHERE id = %s", (got["id"],))["error_code"] == "no_change"
    Auto.retry(got["id"])                                                                           # you asked again: something changed
    sql("UPDATE public.automation_actions SET status = 'escalated' WHERE id = %s", (got["id"],))
    assert Auto.claude_claim("r")["action"]["id"] == got["id"] and first


def test_a_site_that_keeps_asking_for_a_captcha_skips_the_run(db):
    from app.services.site_service import SiteService
    a = Auto.create_action("apply", "apply:9", "Vaga", "https://jobs.blocked.example/apply/1", {}, status="escalated", target_type="job", target_id=9)
    SiteService.record_block("jobs.blocked.example", "hCaptcha challenge")
    SiteService.record_block("jobs.blocked.example", "Cloudflare Turnstile")
    assert Auto.claude_claim("r")["action"] is None
    assert _one("SELECT error_code FROM public.automation_actions WHERE id = %s", (a["id"],))["error_code"] == "captcha"


def test_the_same_page_twice_runs_once(db, sql):
    a = Auto.create_action("apply", "apply:1", "Vaga", "https://jobs.example/job/1?utm_source=a", {}, status="escalated", target_type="job", target_id=1)
    b = Auto.create_action("apply", "apply:2", "Vaga", "https://jobs.example/job/1?utm_source=b", {}, status="escalated", target_type="job", target_id=2)
    first = Auto.claude_claim("r")["action"]
    assert Auto.claude_claim("r")["action"] is None
    other = b["id"] if first["id"] == a["id"] else a["id"]
    assert _one("SELECT status, error_code FROM public.automation_actions WHERE id = %s", (other,)) == {"status": "discarded", "error_code": "duplicate"}


# ── Live CAPTCHA session ─────────────────────────────────────────────────
def test_a_captcha_session_runs_only_those_one_at_a_time(db, sql):
    cap = Auto.create_action("apply", "apply:31", "Vaga A", "https://jobs.a.example/1", {}, status="queued", target_type="job", target_id=31, lane="ats")
    sql("UPDATE public.automation_actions SET status = 'needs_user', error_code = 'claude_stopped', error_text = 'Blocked by an hCaptcha challenge' WHERE id = %s", (cap["id"],))
    other = Auto.create_action("apply", "apply:32", "Vaga B", "https://jobs.b.example/1", {}, status="queued", target_type="job", target_id=32, lane="ats")
    queued_follow("f9")
    out = Auto.captcha_session_start(30)
    assert out["queued"] == 1
    assert Auto.claim("linkedin_write", "t") == {"action": None, "reason": "captcha_session"}
    got = Auto.claim("ats", "t")["action"]
    assert got["id"] == cap["id"] and got["live_captcha"] is True
    assert Auto.claim("ats", "t") == {"action": None, "reason": "captcha_session_busy"}
    assert status_of(other["id"]) == "queued"
    Auto.captcha_session_stop()
    assert not Auto.captcha_session_active()


def test_captcha_session_start_routes_missing_cv_jobs_through_approved(db, add_job, sql):
    job_no_cv = add_job(job_id="901", resume=None, cover=None, title="AI Engineer")
    job_with_cv = add_job(job_id="902", resume="# CV", cover="Carta", title="AI Engineer")
    a_no = Auto.create_action("apply", "apply:901", "Vaga Sem CV", "https://jobs.e.example/1", {}, status="queued", target_type="job", target_id=job_no_cv["id"], lane="ats")
    a_yes = Auto.create_action("apply", "apply:902", "Vaga Com CV", "https://jobs.e.example/2", {}, status="queued", target_type="job", target_id=job_with_cv["id"], lane="ats")
    sql("UPDATE public.automation_actions SET status = 'needs_user', error_code = 'captcha' WHERE id IN (%s, %s)", (a_no["id"], a_yes["id"]))
    Auto.captcha_session_start(30)
    assert status_of(a_no["id"]) == "approved"
    assert status_of(a_yes["id"]) == "queued"
    Auto.captcha_session_stop()
    assert status_of(a_no["id"]) == "needs_user"


def test_a_live_item_stopping_at_the_captcha_goes_back_to_the_worker(db, sql):
    cap = Auto.create_action("apply", "apply:41", "Vaga", "https://jobs.c.example/1", {}, status="queued", target_type="job", target_id=41, lane="ats")
    sql("UPDATE public.automation_actions SET status = 'needs_user', error_code = 'captcha' WHERE id = %s", (cap["id"],))
    Auto.captcha_session_start(30)
    sql("UPDATE public.automation_actions SET status = 'escalated' WHERE id = %s", (cap["id"],))
    run = Auto.claude_claim("r")["action"]
    Auto.claude_result(cap["id"], run["run_id"], "needs_user", "Stopped at a Cloudflare Turnstile challenge")
    assert status_of(cap["id"]) == "queued"


def test_a_captcha_waiting_event_tells_you_on_whatsapp(db, sql):
    a = Auto.create_action("apply", "apply:51", "Vaga X · Acme", "https://jobs.d.example/1", {}, status="queued", target_type="job", target_id=51, lane="ats")
    Auto.add_event(a["id"], "worker", "captcha_waiting", {})
    rows = sql("SELECT kind, text FROM public.bot_notifications WHERE kind = 'captcha'")
    assert rows and "Vaga X · Acme" in rows[0]["text"]


def test_new_and_changed_portal_passwords_are_sent_to_you(db, sql):
    from app.services.ats_auth_service import AtsAuthService
    acc = AtsAuthService.get_or_create_account("https://career5.successfactors.eu/x")
    fresh = AtsAuthService.new_password("https://career5.successfactors.eu/x")
    assert fresh["password"] != acc["password"]
    texts = [r["text"] for r in sql("SELECT text FROM public.bot_notifications WHERE kind = 'site_password' ORDER BY id")]
    assert len(texts) == 2 and acc["password"] in texts[0] and fresh["password"] in texts[1]



def test_asking_again_gives_the_routine_a_new_attempt(db, sql):
    got = stuck()
    first = Auto.claude_claim("r")["action"]
    Auto.claude_result(got["id"], first["run_id"], "failed", "não deu")
    Auto.retry(got["id"])
    assert _one("SELECT claude_attempts FROM public.automation_actions WHERE id = %s", (got["id"],))["claude_attempts"] == 0


def test_hermes_keeps_working_company_forms_while_claude_is_paused(db, sql):
    """2026-11-16: the breaker guards Claude's quota; Lolo's Hermes is free, so it still takes company forms, and what it does
    not finish waits for Claude until the pause ends (deferred), without spending an attempt."""
    a = Auto.create_action("apply", "apply:31", "Vaga", "https://jobs.example/apply/31", {}, status="escalated", target_type="job", target_id=31, lane="ats")
    sql("UPDATE public.automation_state SET claude_paused_until = NOW() + interval '20 minutes' WHERE id = 1")
    assert Auto.claude_claim("r") == {"action": None, "reason": "breaker"}
    got = Auto.claude_claim("r", hermes=True)["action"]
    assert got["id"] == a["id"] and got["claude_paused"] is True
    Auto.claude_result(a["id"], got["run_id"], "deferred", "Hermes parou no passo 2")
    row = _one("""SELECT status, claude_attempts, scheduled_for > NOW() + interval '15 minutes' AS later
                    FROM public.automation_actions WHERE id = %s""", (a["id"],))
    assert row == {"status": "escalated", "claude_attempts": 0, "later": True}
    assert Auto.claude_claim("r", hermes=True) == {"action": None, "reason": "breaker"}   # not again during the same pause


def test_a_live_question_goes_to_whatsapp_and_the_answer_back_to_the_agent(db, sql, monkeypatch):
    """2026-11-16: the apply agent asks what nothing answers; Lolo asks you; the answer reaches the waiting agent and stays."""
    from app.services.bot_service import BotService
    monkeypatch.setattr(BotService, "quiet", staticmethod(lambda: False))
    a = Auto.create_action("apply", "apply:41", "Vaga X", "https://jobs.example/apply/41", {}, status="escalated", target_type="job", target_id=41, lane="ats")
    assert Auto.ask_live(a["id"], "German level?")["unavailable"] == "the action is not running"
    got = Auto.claude_claim("r", hermes=True)["action"]
    asked = Auto.ask_live(got["id"], "German level?", ["None", "A1", "B1"], "select")
    qid = asked["question_id"]
    assert asked["answer"] is None and Auto.ask_live(got["id"], "German level?")["question_id"] == qid   # asked once
    note = [n for n in BotService.pending() if n["kind"] == "question"]
    assert len(note) == 1 and "German level?" in note[0]["text"] and note[0]["data"] == {"reply": "live_question", "action_id": a["id"], "question_id": qid}
    assert Auto.live_answer(qid)["answer"] is None
    Auto.answer_live(qid, "None")
    assert Auto.live_answer(qid)["answer"] == "None"
    assert Auto.ask_live(got["id"], "German level?", [], "select") == {"answer": "None", "source": "saved"}   # for good
    assert Auto.answer_live(qid, "A1") is None                                                                 # answered once


def test_portal_passwords_and_captcha_notices_are_sent_not_just_counted(db):
    from app.services.bot_service import BotService
    BotService.notify("site_password", "🔐 Senha de portal", urgent=True, key="t-pwd")
    BotService.notify("captcha", "🧩 CAPTCHA", urgent=True, key="t-cap")
    assert {"site_password", "captcha"} <= {n["kind"] for n in BotService.pending()}


def test_an_out_of_quota_model_stops_the_job_reading_at_once(db, monkeypatch):
    """2026-11-16: AGY out of quota made each job reading take 165 s and the approved jobs never got their documents."""
    from app.services.job_search_service import JobSearchService as J
    calls = []

    async def out(job):
        calls.append(job["id"])
        raise RuntimeError("no triage answer: {'error': 'Error: Error code: 502 - agy: cota do modelo gemini-3.8-flash-low esgotada'}")
    monkeypatch.setattr(J, "_triage_one", staticmethod(out))
    monkeypatch.setattr(J, "_model_out_until", 0.0)
    monkeypatch.setattr(J, "_job_failed_until", {})
    monkeypatch.setattr("app.services.job_search_service._rows", lambda sql, params=(): [{"id": 1}, {"id": 2}, {"id": 3}])
    assert J.triage_pending() == 0 and calls == [1]          # stopped at the first failure
    assert J.triage_pending() == 0 and calls == [1]          # and the next ticks skip it for a while


def test_one_job_refused_by_hermes_steps_aside_without_pausing_the_rest(db, monkeypatch):
    """2026-12-08: Hermes answered 409 queue_full for one job's eligibility (wrapped in the shim's 502). That paused every
    reading for 20 min and the same job came first again each time: 208 jobs waited for a day."""
    from app.services.job_search_service import JobSearchService as J
    calls, seen_skip = [], []

    async def one(job):
        calls.append(job["id"])
        if job["id"] == 1:
            raise RuntimeError("no eligibility answer: {'error': 'Error: Error code: 502 - hermes: Hermes HTTP 409 queue_full'}")

    def rows(sql, params=()):
        if "triage_score IS NULL" not in sql:
            return []
        seen_skip.append(list(params[0]))
        return [{"id": i} for i in (1, 2, 3) if i not in params[0]]
    monkeypatch.setattr(J, "_triage_one", staticmethod(one))
    monkeypatch.setattr(J, "propose_ready", staticmethod(lambda: 0))
    monkeypatch.setattr(J, "_model_out_until", 0.0)
    monkeypatch.setattr(J, "_job_failed_until", {})
    monkeypatch.setattr("app.services.job_search_service._rows", rows)
    assert J.triage_pending() == 2 and calls == [1, 2, 3] and not J._model_out()   # the others were read, no pause
    assert J.triage_pending() == 2 and calls[3:] == [2, 3] and seen_skip[-1] == [1]  # and job 1 waits its turn


def test_the_ai_engine_is_chosen_per_kind_of_work(db, monkeypatch):
    from app.services import ai_service
    assert Auto.ai_engine(fresh=True) == {"agent": "hermes", "documents": "claude", "forms": "claude", "texts": "hermes"}
    assert isinstance(ai_service.AIService.get_provider("ai_model_chat"), ai_service.HermesProvider)
    assert Auto.set_ai_engine({"texts": "agy", "documents": "hermes", "agent": "nonsense"})["texts"] == "agy"
    assert Auto.ai_engine()["agent"] == "hermes"                                    # an invalid choice is ignored
    assert not isinstance(ai_service.AIService.get_provider("ai_model_chat", raw=True), ai_service.HermesProvider)
    assert isinstance(ai_service.AIService.get_document_provider("ai_model_resume"), ai_service.HermesProvider)


def test_one_runner_per_lane_and_the_panel(db):
    a = Auto.create_action("apply", "apply:51", "Vaga A", "https://jobs.example/apply/51", {}, status="escalated", target_type="job", target_id=51, lane="ats")
    assert Auto.claude_claim("r", lanes=["linkedin_write"])["action"] is None
    got = Auto.claude_claim("r", lanes=["ats"])["action"]
    assert got["id"] == a["id"] and got["agent_engine"] == "hermes"
    ops = Auto.ops()
    assert [r["id"] for r in ops["running"]] == [a["id"]] and ops["running"][0]["elapsed_s"] >= 0
    assert ops["queue"]["running_claude"] == 1 and "hourly" in ops["applies"] and ops["engine"]["agent"] == "hermes"


def test_documents_are_made_for_several_jobs_at_once(db, add_job, sql, monkeypatch):
    import threading
    import time as _time
    live, peak, lock = [0], [0], threading.Lock()

    async def slow_docs(job_id):
        with lock:
            live[0] += 1
            peak[0] = max(peak[0], live[0])
        _time.sleep(0.3)
        sql("UPDATE public.job_listings SET resume_markdown = 'CV gerado', cover_letter = 'Carta' WHERE id = %s", (job_id,))
        with lock:
            live[0] -= 1

    monkeypatch.setattr("app.services.job_pipeline_service.JobPipelineService.generate_docs", staticmethod(slow_docs))
    ids = []
    for n in range(3):
        a = Auto.propose_job(add_job(job_id=f"30{n}", resume=None, cover=None, company=f"Acme {n}"))
        Auto.approve(a["id"])
        ids.append(a["id"])
    assert Auto.prepare_documents() == 3 and peak[0] == 3
    assert all(status_of(i) == "queued" for i in ids)


def test_a_writer_that_answers_nothing_is_tried_again_before_it_comes_to_you(db, add_job, sql, monkeypatch):
    async def nothing(job_id):
        pass

    monkeypatch.setattr("app.services.job_pipeline_service.JobPipelineService.generate_docs", staticmethod(nothing))
    a = Auto.propose_job(add_job(resume=None, cover=None))
    Auto.approve(a["id"])
    Auto.prepare_documents()
    assert status_of(a["id"]) == "approved"                    # Sonnet out: it waits
    assert Auto.prepare_documents() == 0                       # not again within 10 minutes
    sql("UPDATE public.automation_events SET at = at - interval '11 minutes' WHERE action_id = %s", (a["id"],))
    Auto.prepare_documents()
    sql("UPDATE public.automation_events SET at = at - interval '11 minutes' WHERE action_id = %s", (a["id"],))
    Auto.prepare_documents()
    assert status_of(a["id"]) == "needs_user"                  # the third failure in a row comes to you


def test_inbox_partitions_by_kind_and_syncs_recent_and_edited_comments(db, sql):
    # Even with >200 proposed apply actions, comment/connect/follow are never starved out of inbox()
    for i in range(205):
        Auto.create_action("apply", f"apply:starve-{i}", f"Job {i}", f"https://www.linkedin.com/jobs/view/{5000 + i}/", {}, rank=0)
    Auto.create_action("comment", "comment:starve-1", "Autor", "https://www.linkedin.com/feed/update/urn:li:activity:901/", {"text": "Oi"}, rank=10)
    Auto.create_action("connect", "connect:starve-1", "Ana", "https://www.linkedin.com/in/ana-starve/", {}, rank=20)
    Auto.create_action("follow", "follow:starve-1", "Empresa", "https://www.linkedin.com/company/x-starve/", {}, rank=30)

    box = Auto.inbox()
    assert len(box["apply"]) == 200
    assert len(box["comment"]) == 1
    assert len(box["connect"]) == 1
    assert len(box["follow"]) == 1

    # Recent comments (<7d) enter sync_proposals even if old ones have higher relevance, and regenerated drafts refresh proposed payloads
    eid_new = _one(
        "INSERT INTO public.linkedin_engagement (post_url, post_text, comment_draft, relevance, status, created_at) "
        "VALUES ('https://www.linkedin.com/feed/update/urn:li:activity:902/', 'Post novo', 'Rascunho v1', 60, 'pending', NOW()) RETURNING id"
    )["id"]
    Auto.sync_proposals()
    action = _one("SELECT * FROM public.automation_actions WHERE idempotency_key = %s", (f"comment:{eid_new}",))
    assert action and action["payload"]["text"] == "Rascunho v1"
    sql("UPDATE public.linkedin_engagement SET comment_draft = 'Rascunho v2' WHERE id = %s", (eid_new,))
    Auto.sync_proposals()
    refreshed = _one("SELECT * FROM public.automation_actions WHERE id = %s", (action["id"],))
    assert refreshed["payload"]["text"] == "Rascunho v2" and Auto.approve(action["id"])["status"] == "queued"
