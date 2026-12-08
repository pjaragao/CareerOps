"""Whether a write really happened, read from the page by the worker. Neither the extension nor the model saying so counts."""
import re
import unicodedata
from urllib.parse import unquote, urlparse
from typing import Optional, Tuple

from playwright.async_api import Error as PlaywrightError

APPLIED = re.compile(r"\bapplied\b.{0,24}(?:\d|ago|today|on\b)|application (?:submitted|sent)|you applied|"
                     r"candidatou-se|candidatura enviada|voc[eê] se candidatou|postulaci[oó]n enviada|bewerbung gesendet", re.I)
FOLLOWING = re.compile(r"^\s*(following|seguindo)\b", re.I)
PENDING = re.compile(r"^\s*(pending|pendente)\b", re.I)
EXTERNAL_SENT = re.compile(
    r"thank(?:s| you)[,!.\s]+(?:so much )?(?:for (?:applying|your application|your interest|submitting)|your application)|"
    r"application (?:has been |was |is |now )?(?:successfully |already |now )?(received|submitted|sent|completed|registered|under review)|"
    r"application (confirmation|submitted|complete|received)|"
    r"successfully (?:applied|submitted)|"
    r"submission (?:has been |was )?(?:successfully )?(received|completed|confirmed)|"
    r"you(?: have|'ve)? (?:successfully )?applied|"
    r"we(?:'ve| have| will|'ll)? (?:successfully )?(?:received|review)(?:d)? your application|"
    r"your application (?:has been |was )?submitted|"
    r"we will be in touch|confirmation email|"
    r"obrigad[oa] por se candidatar|candidatura (?:foi |conclu[ií]da|enviada(?: com sucesso)?)|"
    r"candidatura (?:foi )?(?:recebida|enviada)(?:\s+com sucesso)?|recebemos sua candidatura|"
    r"gracias por (?:tu )?(?:postulaci[oó]n|aplicar|postular)|(?:tu )?solicitud (?:ha sido |fue )?enviada|"
    r"candidature (?:bien )?(?:envoy[eé]e|re[çc]ue|enregistr[eé]e)|"
    r"(?:vielen )?dank f[üu]r ihre bewerbung|bewerbung (?:ist )?(?:erfolgreich )?eingegangen",
    re.I,
)


def normalize(text: str) -> str:
    plain = unicodedata.normalize("NFKC", text or "")
    return re.sub(r"\s+", " ", plain).strip().lower()


def applied_in(page_text: str) -> bool:
    return bool(APPLIED.search(page_text or ""))


def comment_in(page_text: str, comment: str) -> bool:
    target = normalize(comment)
    return bool(target) and target in normalize(page_text)


def external_sent_in(page_text: str) -> bool:
    return bool(EXTERNAL_SENT.search(page_text or ""))


async def _button_labels(page, scope: str = "main") -> list:
    """What the visible buttons/links/menu items say: their text AND their aria-label (LinkedIn puts the state in either one)."""
    return await page.evaluate(
        """(scope) => {
            const out = [];
            for (const b of document.querySelectorAll(`${scope} button, ${scope} [role="button"], ${scope} a, ${scope} [role="menuitem"]`)) {
                if (b.offsetParent === null || b.closest('.careerops-card')) continue;
                const text = (b.innerText || '').trim().split('\\n')[0];
                const aria = (b.getAttribute('aria-label') || '').trim();
                if (text) out.push(text);
                if (aria) out.push(aria);
            }
            return out.slice(0, 400);
        }""", scope)


async def _lines(page) -> list:
    """The profile's text, line by line: a lone "Pending" line is the state of the button even when it is no <button>."""
    text = await _main_text(page)
    return [ln.strip() for ln in text.split("\n") if ln.strip()][:400]


async def _main_text(page) -> str:
    return await page.evaluate("() => (document.querySelector('main') || document.body).innerText || ''")


async def _external_sent_url(target_page) -> Optional[str]:
    """Checks target_page main body and child frames for external application confirmation text."""
    try:
        if external_sent_in(await _main_text(target_page)):
            return getattr(target_page, "url", "")
    except Exception:
        pass
    for frame in getattr(target_page, "frames", ()):
        if frame == getattr(target_page, "main_frame", None):
            continue
        try:
            frame_text = await frame.evaluate("() => document.body ? document.body.innerText : ''")
            if external_sent_in(frame_text or ""):
                return getattr(frame, "url", "") or getattr(target_page, "url", "")
        except Exception:
            pass
    return None


def same_site(url_a: str, url_b: str) -> bool:
    """Same registrable-ish domain (last two host labels, last three for co.uk-like suffixes): a confirmation page on another
    company's site is not proof for this job (2026-11-15: another action's tab was taken as this one's page)."""
    def key(url: str) -> str:
        host = (urlparse(url or "").hostname or "").lower().split(".")
        keep = 3 if len(host) >= 3 and len(host[-1]) == 2 and host[-2] in ("co", "com", "org", "gov", "ac") else 2
        return ".".join(host[-keep:])
    a, b = key(url_a), key(url_b)
    return bool(a) and a == b


async def _linkedin_applied_check(page) -> bool:
    """Checks main text and applied badges/buttons across up to 2 hydration retries on LinkedIn SPA."""
    for attempt in range(2):
        text = await _main_text(page)
        if applied_in(text):
            return True
        labels = await _button_labels(page)
        if any(applied_in(lbl) for lbl in labels):
            return True
        try:
            badge_hit = await page.evaluate("""() => {
                const els = document.querySelectorAll('[data-test-id*="applied"], .artdeco-inline-feedback--success, .jobs-s-apply, .jobs-apply-button--top-card');
                return [...els].map(e => (e.innerText || '') + ' ' + (e.getAttribute('aria-label') || '')).join('\\n');
            }""")
            if applied_in(badge_hit):
                return True
        except Exception:
            pass
        if attempt == 0:
            await page.wait_for_timeout(4000)
    return False


async def prove(page, action: dict) -> Tuple[bool, dict]:
    """Opens the target again and looks. Returns (proof, evidence). The page is left there for a screenshot."""
    kind = action["kind"]
    url = action["target_url"]
    if action["lane"] == "ats":   # the form's own page, kept open: the address may have moved on after sending
        found_url = await _external_sent_url(page)
        if found_url is not None:
            return True, {"url": found_url}
        ctx = getattr(page, "context", None)
        if ctx is not None:
            for other in reversed(list(getattr(ctx, "pages", ()))):
                if other is page or (hasattr(other, "is_closed") and other.is_closed()):
                    continue
                if not same_site(getattr(other, "url", ""), url):   # another job's tab: never proof for this one
                    continue
                found_url = await _external_sent_url(other)
                if found_url is not None:
                    return True, {"url": found_url}
        # Fallback for isolated runner slots (slot >= 2): check confirmation proof captured right before context cleanup
        conf = (action.get("result") or {}).get("confirmation_proof")
        if isinstance(conf, dict) and external_sent_in(conf.get("snippet") or "") and (not conf.get("url") or same_site(conf["url"], url)):
            return True, {"url": conf.get("url") or url, "runner_confirmation": True}
        return False, {"url": page.url}
    await page.goto(url, wait_until="domcontentloaded", timeout=45000)
    await page.wait_for_timeout(3500)
    if kind == "apply":
        return await _linkedin_applied_check(page), {"url": page.url}
    if kind == "comment":
        text = action["payload"].get("text") or ""
        return comment_in(await page.evaluate("() => document.body.innerText || ''"), text), {"url": page.url}
    if kind == "follow":
        return await _prove_state(page, FOLLOWING, IN_MENU_FOLLOWING, NOTE_FOLLOWING, url)
    if kind in ("reply", "message"):   # the text is on the page (the post's comments, or the conversation)
        text = action["payload"].get("text") or ""
        if kind == "reply":
            await _open_comments(page)
        return comment_in(await page.evaluate("() => document.body.innerText || ''"), text), {"url": page.url}
    if kind == "like":
        await _open_comments(page)
        state = await _reply_reaction(page, action["payload"].get("reply_head") or "")
        return bool(state) and not NO_REACTION.search(state), {"url": page.url, "reaction": state}
    proof, evidence = await _prove_state(page, PENDING, IN_MENU_PENDING, NOTE_PENDING, url)
    if not proof:   # last layer: the list of invitations you sent names the person, whatever the profile page shows
        listed = await _in_sent_invitations(page, url)
        if listed:
            return True, {"url": page.url, "button": "sent invitations list"}
        await page.goto(url, wait_until="domcontentloaded", timeout=45000)   # leave the profile there for the screenshot
        await page.wait_for_timeout(2000)
    return proof, evidence


NO_REACTION = re.compile(r"^\s*(no reaction|sem rea[cç][aã]o|nenhuma rea[cç][aã]o|none)\b", re.I)


async def _open_comments(page) -> None:
    """A post page may show its comments only after a click on "Comment"/"N comments": one click, no typing."""
    try:
        await page.evaluate("""() => {
            if (document.querySelector('.comments-comment-list, .comments-comments-list, [class*="comments-list"]')) return;
            const b = [...document.querySelectorAll('main button')].find((x) => /^(\\d+\\s+)?(comments?|coment[aá]rios?)$/i.test((x.innerText || '').trim()));
            if (b) b.click();
        }""")
        await page.wait_for_timeout(2500)
    except PlaywrightError:
        pass


async def _reply_reaction(page, head: str) -> str:
    """The reaction state of the comment whose text starts like head: "" when the comment is not found."""
    return await page.evaluate("""(head) => {
        // the whole comment is searched (its author's name comes first); only the needle is cut
        const key = (t) => (t || '').normalize('NFKD').replace(/[\\u0300-\\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '');
        const want = key(head).slice(0, 30);
        if (!want) return '';
        const STATE = /(reaction button state|estado do bot[aã]o de rea[cç][aã]o|bot[aã]o de rea[cç][aã]o)\\s*:\\s*(.*)$/i;
        for (const el of document.querySelectorAll('article, .comments-comment-entity, .comments-comment-item, [class*="comment-item"]')) {
            if (!key(el.innerText).includes(want)) continue;
            for (const b of el.querySelectorAll('[aria-label]')) {
                if (b.closest('article, .comments-comment-entity, .comments-comment-item, [class*="comment-item"]') !== el) continue;
                const m = (b.getAttribute('aria-label') || '').match(STATE);
                if (m) return m[2].trim();
                if (b.getAttribute('aria-pressed') === 'true' && /like|gostei|curtir/i.test(b.getAttribute('aria-label'))) return 'Like';
            }
        }
        return '';
    }""", head)


# the state spelled out in an aria-label or a banner, in the languages LinkedIn answers in
NOTE_PENDING = re.compile(r"\b(pending|pendente|pendiente|en attente|ausstehend|in sospeso)\b|invitation sent|convite enviado|"
                          r"invitaci[oó]n enviada|withdraw (invitation|request)|retirar convite|cancelar convite", re.I)
NOTE_FOLLOWING = re.compile(r"^\s*(following|seguindo|siguiendo)\b|unfollow|deixar de seguir|dejar de seguir", re.I)


async def _prove_state(page, button, in_menu, note, url):
    """Layers, each only when the one before found nothing: the buttons' text or aria-label, a lone line of the top of the
    profile, the More menu; then the page is loaded again once (a cached or half-drawn page) and everything is looked at again."""
    for attempt in range(2):
        labels = await _button_labels(page)
        found = next((label for label in labels if button.search(label)), None)
        if not found:   # the state spelled out in an aria-label: only at the top of the page (the profile's own card), never the cards of others below
            found = next((label for label in labels[:40] if note.search(label) and len(label) < 120), None)
        if not found:
            found = next((ln for ln in (await _lines(page))[:60] if button.search(ln) and len(ln) < 40), None)
        if not found:   # 1st-degree profiles (and others): no Following/Pending on top, it sits in the "More" menu
            found = await _in_more_menu(page, in_menu)
        if found:
            return True, {"url": page.url, "button": found}
        if attempt == 0:
            await page.reload(wait_until="domcontentloaded", timeout=45000)
            await page.wait_for_timeout(4500)
    return False, {"url": page.url, "button": None}


SENT_LIST = "https://www.linkedin.com/mynetwork/invitation-manager/sent/"


async def _in_sent_invitations(page, url) -> bool:
    slug = urlparse(url).path.strip("/").split("/")[-1].lower()
    if not slug:
        return False
    try:
        await page.goto(SENT_LIST, wait_until="domcontentloaded", timeout=45000)
        await page.wait_for_timeout(4500)
        hrefs = await page.evaluate("() => [...document.querySelectorAll('a[href*=\"/in/\"]')].map((a) => a.getAttribute('href') || '')")
    except PlaywrightError:
        return False
    return any(unquote(urlparse(h).path).lower().strip("/").endswith("in/" + slug) for h in hrefs)


# what the "More" menu says once it happened: you can unfollow / the invitation can be withdrawn
IN_MENU_FOLLOWING = re.compile(r"^\s*(unfollow|deixar de seguir|following|seguindo)\b", re.I)
IN_MENU_PENDING = re.compile(r"^\s*(pending|pendente|pendiente|withdraw|retirar|retirer|cancelar convite)\b", re.I)
MORE = re.compile(r"^\s*(more|mais)(\s+(actions|a[cç][oõ]es))?\s*$", re.I)


async def _in_more_menu(page, pattern):
    """Opens the profile's "More" menu, reads its items and closes it (Escape): a look, never a click on an item."""
    more = page.locator("main").get_by_role("button", name=MORE).first
    if not await more.count():
        return None
    try:
        await more.click(timeout=5000)
        await page.wait_for_timeout(1200)
        items = page.get_by_role("menuitem")   # in the page or in LinkedIn's shadow-root layer: the locator reaches both
        texts = [t.strip().split("\n")[0] for t in await items.all_inner_texts()]
        for i in range(await items.count()):   # the state may be only in the item's aria-label ("Withdraw invitation to ...")
            texts.append(((await items.nth(i).get_attribute("aria-label")) or "").strip())
        return next((t for t in texts if t and pattern.search(t)), None)
    finally:
        await page.keyboard.press("Escape")
