# Interview Prep 2.0 — WizHire · Forward Deployed Engineer (São Paulo)

**Role:** Forward Deployed Engineer (5 openings, São Paulo — Hybrid, 2–3 days/week regional travel)
**Company:** Stealth Series C hypergrowth enterprise AI agent platform (coordinates agents, workflows, and applications inside large regulated organizations)
**Compensation & Terms:** FTE indefinite local labor contract (CLT), ~9–13.5k USD/month gross paid in BRL + stock options (1-year cliff, 4-year monthly vesting); no relocation support
**Target Contact:** `paulo@wizhirellc.com` · **CareerOps Job ID:** `#5474`

> **How to use this playbook:** **Part 1 — English** · **Part 2 — Português** (espelho completo). Keep this open on a second screen during every round. **Golden Rule:** State the answer FIRST in 1 sentence, back it with concrete mechanisms and verified metrics in 2–4 sentences, and STOP under 90 seconds.

---

# PART 1 — ENGLISH

## 1. Company, Role & Benchmark DNA

### 1.1 Company & Role Reality Check
- **Company Archetype:** Post-Series C, beyond-unicorn enterprise agent platform (same market tier as **Sierra**, **Decagon**, or **Palantir AIP** deployments) deploying production AI agents inside large regulated enterprises (banks, insurers, telecoms, large retail/utilities) across phone, chat, email, and messaging apps—executing real back-office actions (returns, exchanges, T0/T1/T2 troubleshooting E2E).
- **What an FDE Actually Does Here:** 40% production agent/tool/eval engineering + 35% embedding with messy client systems & wrapping legacy APIs + 25% client-facing problem decomposition & cost/ROI optimization.
- **Brazil 5-Step Process:**
  1. **HR (20 min):** Genuine top-down motivation + logistics/profile check.
  2. **Technical Interview (1 h):** Software & Agentic Systems Design AND/OR live 15–20 min MVP scoping + immediate build.
  3. **Business Decomposition (30–60 min):** C-level discovery case leading to a reasoned, KPI-tied pilot roadmap.
  4. **Product Review (30 min — Not an interview):** Open exploration of architecture, product roadmap, and fit.
  5. **Global CTO Cultural Interview (15 min):** Ultra-concise motivation, ownership bar, and final culture check.

### 1.2 Benchmark Profile Breakdown (WizHire's 8 Ideal Links)
Public search records confirm the pattern across the verifiable benchmark profiles (while `matthewichan` and `fsmv` are private/unindexed):

| Handle | Publicly Verified Background | Signal WizHire Looks For |
|---|---|---|
| `nickarndt` | **Nick Arndt** — Agent Strategist at **Sierra** | Guides enterprise AI agents from pilot into full-scale production; owns deployment outcomes and client trust. |
| `mikepena1` | **Mike Peña** — AI Tech Lead & former **Palantir FDE** | Embedded customer execution + LLM/AIP architectures inside complex enterprises. |
| `stefanostamato` | **Stefano Stamato** — Brazilian CS grad (TRU Medal), Head of Product at Vivacity (AI civic automation), SWE at **Clio** & Learned Hand | Zero-to-one product + full-stack engineering + applied AI workflow automation. |
| `lurueda` | **Luis Rueda** — Tech Lead at **Cisco** (Colombia) | Hands-on Python, FastAPI, LangChain/LangGraph, on-prem enterprise platform delivery. |
| `dorta` | **Ricardo Dorta** — Enterprise Architect & **Microsoft MVP** (Sorocaba, SP) | Deep enterprise system integration, architecture rigor, and client-facing technical authority in SP. |
| `moisesdiazm` | **Moises Diaz** — ML developer active on Hugging Face | Hands-on transformer/LLM fine-tuning and evaluation fundamentals. |

**The 5 Non-Negotiable FDE Traits + Your Differentiator:**
1. **Top-down precision:** No meandering context; facts first.
2. **Solo 0-to-1 builder speed:** Can scope an MVP in 15 minutes and ship working code with tests the same afternoon.
3. **Enterprise integration & safety instincts:** Wraps messy APIs with strict schemas, idempotency, guardrails, and observability.
4. **Eval & unit-economics discipline:** Replaces vibe checks with automated regression suites and smart model routing.
5. **Your Rare Edge:** Most FDEs have never sat in the client C-suite. You spent **3 years as CFO** of a 200+ employee consultancy (Sienge ERP rollout, annual budgets, BI, AI accounts payable), currently model **US$100M+ infrastructure feasibility for a Top-50 Brazilian corporate group (under NDA)**, and spent **12 years leading World Bank / utility programs**. You speak P&L natively with C-levels *and* write the Python/PostgreSQL/MCP/eval code yourself.

### 1.3 Ready-to-Send Top-Down Email (`paulo@wizhirellc.com`)

```text
Subject: Forward Deployed Engineer (Sao Paulo) - Paulo Jose Aragao Jr.

Paulo,

I am applying for the Forward Deployed Engineer role in Sao Paulo. I bring native Portuguese, fluent C1 English, readiness to relocate to Sao Paulo without relocation support and travel 2-3 days/week, and hands-on experience architecting, evaluating, and deploying production autonomous AI agents paired with 15+ years of enterprise ERP and CFO execution.

Four verified facts match your technical bar:

1. Tool Orchestration & Idempotency: In CentralOps (an omnichannel retail ERP), customer agents act solely through 16 scoped PostgreSQL MCP RPCs under signed 10-minute JWTs. Paired with an expanding multi-skill operational WhatsApp ERP assistant using deterministic UUID v5 idempotency keys on financial writes such as partner reimbursements (0 duplicates across 850 messages).
2. Custom Domain Evals & Trajectory Scoring: I built custom domain-specific evaluation suites over real accounting, customer support, and tool-calling workflows inside live read-only PostgreSQL sandboxes with McNemar statistical gating, lifting strict accuracy from 49% to 94% and converting production failures into permanent regression tests.
3. Reliability & Guardrails: Replacing brittle grammar constraints (-21 to -40 pts drop) with pre-LLM gates and deterministic post-validators achieved 0 policy violations across 149 held-out cases, backed by concurrency semaphores, circuit breakers, and per-call token/cost telemetry.
4. Cost Control & C-Level Delivery: Compact tool payloads cut return tokens by 79% and prefix caching cut warm turn latency from ~89s to 1.3s under task-based smart model routing with daily USD caps. Alongside advising a Top-50 Brazilian corporate group on US$100M+ infrastructure modeling (under NDA), I served as CFO at MPB Engineering (200+ staff, 2008-2026), rolled out the Sienge ERP, and shipped a production Microsoft 365 + n8n + Docling accounts-payable pipeline with a monthly human feedback loop.

Transparency on the 10,000-concurrent-user requirement: my solo-built production agents have served multi-tenant SMB, league, and internal enterprise workflows rather than 10k concurrent live sessions, though the runtime already enforces stateless scoped RPCs, idempotency keys, circuit breakers, and per-call cost caps designed for horizontal scaling.

My tailored resume is attached. Available for an initial 20-minute conversation this week.

Paulo Jose Aragao Jr.
pjaragaojr@gmail.com | +55 (48) [YOUR PHONE] | https://www.linkedin.com/in/paulojrarj | https://github.com/pjaragao
```

---

## 2. Top-Down Communication Protocol (Pass/Fail Filter)

**The 4-Sentence Formula (Target: 35–75 seconds; Hard Cap: 90 seconds):**
1. **Direct Answer (Sentence 1):** State the conclusion, Yes/No, number, or architectural choice immediately.
2. **Exact Mechanism (Sentence 2):** Name the specific code/DB/protocol rule (not an abstraction).
3. **Verified Metric / Outcome (Sentence 3):** Give the measured before/after or pass/fail count.
4. **Trade-Off & Offer to Drill Down (Sentence 4):** One boundary or trade-off, then stop: *"Happy to walk through the failure modes or code."*

### 8 Before-vs-After Top-Down Rewrites

| Topic | AVOID (Bottom-Up / Vague) | USE THIS (Top-Down / Factual) |
|---|---|---|
| **1. Guardrails** | "When we built CentralOps we noticed structured output grammars hurt reasoning, so we changed our architecture to improve reliability." | "Strict GBNF grammar decoding dropped domain accuracy by 21 to 40 points. I replaced it with `json_object`, `tool_choice: required`, and deterministic post-generation validators checking prices and stock against tool outputs—yielding 0 policy violations across 149 held-out cases." |
| **2. Idempotency** | "WhatsApp bots often get duplicate webhooks or confused chats when users talk about payments." | "In our multi-skill operational WhatsApp ERP assistant (`Siê Joy Bot`), group brainstorming stays in a pending list while actual ERP writes use scoped RPCs and deterministic `UUID v5` idempotency keys on financial confirmations—producing 11 partner reimbursement bookings from 850 messages with 0 duplicates possible." |
| **3. Context & Latency** | "Multi-turn tool loops were slow and expensive because of context bloat." | "Verbose tool payloads inflated prefill cost and multi-turn p50 latency to 56.3s. Compact DTO schemas cut return tokens by 79% (1,995 to 414 on catalog search), halving multi-turn p50 latency to 29.0s, while pre-warmed Prefix KV Caching cut warm turns from ~89s to 1.3s." |
| **4. Evals** | "We built an evaluation pipeline to make sure fine-tuning actually helped our models." | "S2-Bench100 (8-gram decontaminated) and CetraBench (executing live `BEGIN READ ONLY` PostgreSQL transactions across 16 trajectory categories) gated every model change via paired McNemar tests (`p = 7e-8`). Verifier-gated RFT and diverse SFT lifted strict accuracy from 49% to 94% with 100/100 schema validity." |
| **5. Enterprise AI Workflow** | "At MPB, finance used to receive invoices everywhere and type everything manually, so I helped automate it." | "At MPB, AP invoices arrived across 3 channels with manual ERP entry. I consolidated intake via the Microsoft 365 API into n8n + Docling, restricted the LLM to active Sienge ERP cost centers, enforced a 100% human review queue, and fed confirmed entries back monthly." |
| **6. C-Level Change** | "Directors complained they lacked visibility on project profitability so we reviewed processes." | "Leadership lacked project margins because labor—our largest cost—was unallocated. I diagnosed a missing process, shipped a Teams Power Apps + SQL timesheet with director approval merged into payroll and redesigned Sienge cost centers, giving the firm its first true project labor cost." |
| **7. Relocation & Travel** | "I currently live in Florianópolis where my family is, and I've been thinking about opportunities in São Paulo..." | "Yes—I am ready to relocate to São Paulo without relocation support and travel regionally 2 to 3 days a week. I can start within a 3-week transition window and arrange my local move immediately upon offer." |
| **8. 10k Concurrency Gap** | "I built several complex enterprise agents that can easily handle very large scale." | "My solo-built production agents have served SMB, multi-tenant league, and internal enterprise workflows rather than 10,000 concurrent users. However, the core safety primitives—stateless JWT-scoped RPCs, `UUID v5` idempotency, circuit breakers, and per-call cost caps—are production-tested, and I know exactly which queue/pooling layers scale to 10k." |

---

## 3. Handling the Honest Scale Gap ("10,000 Concurrent Users")

**35-Second Spoken Script (Memorize the Logic):**
> "To be transparent upfront: my solo production agents served SMB omnichannel retail, multi-tenant group leagues (`41,000+` scheduled runs), and internal corporate finance—not 10,000 concurrent live users. What I *have* proven end to end is the hardest correctness layer: stateless 16-tool MCP RPCs under signed short-lived JWTs, `UUID v5` idempotency keys (`0` duplicates), deterministic post-validators (`0/149` policy leaks), live-DB trajectory evals (`CetraBench`), and circuit breakers with per-call USD caps (`ai.runs`). Moving from my workloads to 10k concurrent sessions is an infrastructure scaling pattern: stateless horizontal workers behind async queue backpressure (`PGMQ`/SQS/Kafka), `PgBouncer` transaction pooling, multi-provider LLM RPM/TPM token-bucket pools with prefix/semantic caching, Redis/DB webhook dedup, and OpenTelemetry tracing across p99 tail latencies."

**Scaling Delta Table (If Technical Round Probes 10k Architecture):**

| Bottleneck at 10k Concurrent Users | What Breaks First in Naive Agents | Production Architecture Fix |
|---|---|---|
| **DB Connections & Locks** | 10k workers opening direct Postgres connections exhaust `max_connections` & lock hot rows | `PgBouncer` transaction-mode pooling; append-only outbox/event tables; short read transactions (`BEGIN READ ONLY` for tools) |
| **LLM Rate Limits (RPM/TPM)** | Single-provider 429 cascade stalls user turns and triggers retry storms | Multi-provider weighted pools + token-bucket admission control + circuit breaker (`queue > 2` / `TTFT > 8s`) + compact DTOs & prompt caching |
| **Duplicate Side Effects** | Webhook/timeout retries execute refund/order twice | Mandatory `Idempotency-Key` (`UUID v5` from `(tenant, conversation, turn_id, tool_name, canonical_args)`) checked atomically in DB unique constraint |
| **State Contention** | Concurrent messages from same user corrupt agent state | Partitioned queue per `conversation_id` / advisory lock / optimistic state-machine version CAS (`WHERE state_version = v`) |
| **Noisy Multi-Tenant Failures** | One broken client ERP endpoint starves worker pool | Per-tenant bulkhead semaphores + per-tool timeout (`3–5s`) + per-tenant circuit breaker -> graceful HITL ticket |

---

## 4. Round-by-Round Playbook (All 5 Brazil Rounds)

### Round 1 — HR Screening (20 min)

**Core Question: "What very specifically is driving you to this role and company?" (45-second BLUF):**
> "Two things specifically. First, I want to work full-time at enterprise agent scale—where reliability, automated evals, and deterministic guardrails decide whether an agent safely executes real customer actions across messy systems. Second, the FDE model matches my exact career intersection: I spent 15 years running enterprise transformation and serving as CFO of a 200-person consultancy, and in 2026 I built autonomous MCP agents, live-DB eval suites (`CetraBench`, lifting strict accuracy from 49% to 94%), and deterministic guardrails solo. Most engineers dislike messy C-level discovery; most consultants can't ship production tool wrappers and evals. I want to do both in São Paulo."

**HR Quick-Check Matrix:**
- **São Paulo Hybrid + No Relocation Support:** *"Confirmed. Ready to relocate to São Paulo at my own expense and travel regionally 2–3 days/week."*
- **Compensation (`~9–13.5k USD/mo` gross in BRL + options):** *"Aligned with the published `9–13.5k USD/month` gross band plus equity, targeting the upper half given 15+ years enterprise/CFO leadership plus hands-on production agent systems."*
- **Availability & Current Consulting:** *"3-week notice to wind down NDA infrastructure modeling cleanly; zero conflict with full-time exclusivity."*
- **Languages:** *"Native Portuguese, C1 English (lived and worked in the US), B1 Spanish."*

---

### Round 2 — Technical Interview (1 h: Agentic Design + 15–20m MVP Scoping & Build)

#### A. Complete 12-for-12 Technical Matrix

| Area | Requirement | Your Verified Proof | Trade-Off / Failure Mode |
|---|---|---|---|
| **1. Orchestration** | **Deterministic Control** | `CentralOps`: pre-LLM intent/opt-out rules, whitelisted autopilot `>= 0.75`, 1-retry cap -> HITL; `CareerOps`: explicit state machine (`proposed->approved->queued->verifying->done` + `unknown_outcome`). | Never let the LLM decide control flow on irreversible writes or handle `unknown_outcome` with blind retries. |
| **1. Orchestration** | **Resilient Tool Wrapping** | `CentralOps`: 16 MCP tools -> 1 DB gateway `agent.call_tool` (no-table role, signed 10-min JWT, server-discarded model IDs); `Siê Joy`: `UUID v5` idempotency (`0` dupes/850 msgs); `MPB`: Sienge closed enum. | Strict Pydantic input validation + canonical error taxonomy (`RETRYABLE_TIMEOUT` vs `VALIDATION_FATAL` vs `AUTH_EXPIRED`) + idempotency key. |
| **1. Orchestration** | **Context Hygiene** | Compact DTOs (`-79%` tool tokens: `1,995 -> 414`, p50 `56.3s -> 29.0s`); `--no-kv-unified` slot isolation; `128k -> 64k` auto context downshift; isolated Jinja2 subtask skills. | Passing raw ERP JSON dumps bloats prefill latency and causes lost-in-the-middle arg errors; project only needed DTO fields and summarize completed steps. |
| **2. Evals** | **Automated Pipelines** | `S2-Bench100` (8-gram zero-overlap), `S2-Dev220`, `v2-hold`, `CetraBench` running live `BEGIN READ ONLY ... ROLLBACK` Postgres transactions; exact McNemar gating (`p = 7e-8`). | Any checkpoint/prompt change must pass pre-registered dev/held-out gates; never ship on vibe checks. |
| **2. Evals** | **Trajectory Scoring** | `CetraBench`: 16 operational & safety categories asserting tool name, argument validity, DB preconditions, and policy compliance (`61/61` dev, `88/88` held-out). | Final-answer evals hide "right answer by luck" (e.g., skipped confirmation or queried wrong tenant). Score every intermediate tool call. |
| **2. Evals** | **Production Feedback Loops** | `v1–v4` failure-family dataset versioning (`1,941` trajectories fixing null-price hallucination, injection, over-refusal); `MPB` monthly confirmed-example AP prompt loop. | Every prod incident or human override becomes a permanent anonymized test case before closing the post-mortem. |
| **3. Reliability** | **Error Isolation** | Concurrency semaphores, circuit breakers (`queue > 2` or `TTFT > 8s`), `/health` watchdogs, pre-OOM guards, ordered provider fallback (`Mr Irrelevant` -> deterministic text). | Fail fast to fallback or HITL rather than hanging threads across cascading retries. |
| **3. Reliability** | **Safety Gates** | Post-generation validators (`UNGROUNDED_PRICE`, `STOCK_CONTRADICTION`, `DISCOUNT_NOT_ALLOWED`, 2-layer PII redaction) replacing brittle GBNF (`-21` to `-40` pts) -> `0/149` violations; 100% human AP queue; confirmation cards. | Rigid token-level grammars break CoT reasoning; validate semantically *after* generation against tool receipts before side effects/sending. |
| **3. Reliability** | **Deep Observability** | `ai.runs` table logging every prompt, model route, tool call, tokens, USD cost, latency, failure stage; `automation_events` timeline + error screenshots. | Without prompt-to-tool-to-DB trace IDs, multi-turn silent drift takes hours to debug instead of minutes. |
| **4. Economics** | **Token & Step Budgeting** | Hard `max_tokens`, retry cap (`1`), step budgets, per-route daily USD caps (`ai.model_routes`), `CareerOps` `1.5M` token cap/action, MTP gating (`92.6%` JSON vs `52-59%` tool calls). | Uncapped agent loops burn budgets on stuck schemas; enforce hard step + USD ceilings in code. |
| **4. Economics** | **Smart Model Routing** | DB-driven `ai.model_routes` UI-switchable per task (`posts`, `writing`, `default`/triage); Multi-LoRA specialists lifting strict accuracy to `94%` vs `26B-A4B MoE` teacher (`82%`). | Use low-cost fast models (or tuned specialists) for extraction/classification/triage and reserve frontier reasoning for complex ambiguity. |
| **4. Economics** | **ROI Alignment** | `ai.runs` cost-per-resolved-task tracking + 3 yrs CFO P&L ownership + World Bank DCF/CAPEX/OPEX modeling. | Never measure vanity deflections; track `cost_per_resolved_task` against baseline human handle cost and CSAT/error rate. |

#### B. The 15–20 Min MVP Scoping + 40 Min Ship-It Protocol
If given a live prompt (*"Build an autonomous refund/troubleshooting agent for X in 1 hour"*):
1. **Min 0–5 (Clarify Top-Down):** Ask only 3 sharp questions: (a) What exact outcome moves the business needle? (b) Which writes are irreversible/regulated (require idempotency + safety gate + HITL)? (c) What are the 2 nastiest upstream API failure modes (timeouts, stale state, ambiguous IDs)?
2. **Min 5–15 (MVP Architecture Lock):** Draw a 4-state deterministic machine (`INTAKE -> FETCH_CONTEXT -> VALIDATE_POLICY -> EXECUTE_OR_ESCALATE`). Name **1 happy path + 2 critical safety gates** you will ship in code right now, and explicitly defer everything else to Phase 2.
3. **Min 15–50 (Code Cleanly):**
   - Typed Pydantic DTOs (input/output schemas—no raw dict blobs).
   - Idempotent tool wrapper (`UUID v5` key + bounded retry only on transient `5xx`/timeout, never on `4xx` or `unknown_outcome`).
   - Deterministic post-validator (checks amounts/IDs against tool receipts before returning or committing).
   - Structured trace dict (`trace_id`, `step`, `tool`, `latency_ms`, `tokens`, `usd_cost`, `gate_status`).
4. **Min 50–60 (Ship Automated Eval/Tests):** Run **3–5 pytest assertions** (1 happy path, 1 retry/idempotency test proving 0 duplicates, 1 adversarial/policy-violation test blocked by deterministic safety gate). State next production hardening step cleanly.

#### C. Worked Technical Drill 1 — Regulated Bank T0–T2 Dispute/Support Agent (10k Concurrency)
- **State Machine:** `AUTH_JWT -> FETCH_ACCOUNT_DTO -> CLASSIFY_INTENT (rules/fast model) -> TOOL_EXECUTION (read-only first) -> POLICY_GATE (deterministic code: dispute limit, fraud flag, LGPD PII) -> WRITE_OR_HITL (idempotent commit or ticket escalation)`.
- **Key Guardrails:** Model never supplies `customer_id` (injected from signed short-lived JWT); post-validator verifies every monetary value against DB tool response; hard limit of 5 agent steps + 1 repair retry; fallback to human queue with full `trace_id` summary if circuit breaker opens.

#### D. Worked Technical Drill 2 — Flaky Legacy ERP Return/Exchange API
- **Problem:** Legacy ERP POST endpoint times out after 4s even when it actually committed the return.
- **Fix:** (1) Wrap POST with deterministic `Idempotency-Key = uuid5(tenant, order_id, action, canonical_items)` in a local `outbox` table *before* calling ERP; (2) on timeout, enter `UNKNOWN_OUTCOME` state and call read-only `GET /returns?idempotency_key=...` instead of blindly retrying POST; (3) enforce `max_retries=2` with jitter + circuit breaker after 5 consecutive failures -> route to HITL ops queue.

#### E. Live-Coding MVP Python Blueprint (Keep Mental Pattern Ready)
```python
import uuid, time
from enum import Enum
from pydantic import BaseModel, Field

class State(str, Enum):
    VALIDATE = "validate"; FETCH = "fetch"; GATE = "gate"; COMMIT = "commit"; ESCALATE = "escalate"

class ToolReceipt(BaseModel):
    order_id: str; max_refund_cents: int; eligible: bool; source_ts: float

def idempotency_key(tenant_id: str, order_id: str, action: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"{tenant_id}:{order_id}:{action}"))

def safety_gate(proposed_reply_cents: int, receipt: ToolReceipt, auto_cap_cents: int = 50000) -> tuple[bool, str]:
    if not receipt.eligible:
        return False, "POLICY_INELIGIBLE"
    if proposed_reply_cents > receipt.max_refund_cents:
        return False, "UNGROUNDED_AMOUNT"
    if proposed_reply_cents > auto_cap_cents:
        return False, "HITL_THRESHOLD_EXCEEDED"
    return True, "APPROVED"
```

---

### Round 3 — Business Decomposition (30–60 min C-Level Case)

**The 6-Step C-Level Playbook (Speak CFO + Systems):**
1. **Frame the Ask into 1 P&L Metric (Min 0–5):** *"When you say 'deploy AI in support/sales', are we optimizing cost-per-resolved-ticket, gross margin recovery, or net revenue retention over the next 2 quarters?"*
2. **State Assumptions Instead of Stalling (Min 5–12):** If C-level gives sparse data, state clean operational assumptions (*"Assuming 200k monthly contacts, R$ 18 blended human T1/T2 handle cost, and 60% repetitive order/billing queries—correct me where off"*).
3. **Draw the Agentic vs. Deterministic Line (Min 12–22):** Explicitly say **NO** to agents where simple API webhooks, SQL rules, or single extraction calls win cheaper and safer; reserve agents for multi-turn ambiguity + multi-system tool coordination.
4. **Propose a Sequenced Pilot Roadmap (Min 22–35):**
   - *Phase 1 (Weeks 1–3, Lowest Blast Radius):* Read-only triage + draft-assist (HITL 100%) on highest-volume T0/T1 workflow + build trajectory eval suite from historical logs.
   - *Phase 2 (Weeks 4–8, Bounded Autonomy):* Safe deterministic writes (low-ticket refunds/address/status updates) with `UUID v5` idempotency, safety gates, and smart low-cost/frontier routing.
   - *Phase 3 (Months 3+, Scale & T2):* Expand to complex T2 workflows + continuous regression loop + cost optimization.
5. **Model Unit Economics on the Fly (Min 35–45):** Show token/call budget, smart routing split (80% fast model / 20% frontier), and `cost_per_resolved_task` vs human baseline.
6. **Executive Close (Min 45–50):** Confirm 90-day success KPI, rollback trigger, and client integration owner.

#### Worked Case A — Brazilian Bank / Insurer: Cut T0–T2 Support Cost 40% Under BACEN/LGPD Compliance
- **BLUF Recommendation:** *"Start with a 3-week shadow/assist pilot on Card/Policy Status & T1 Disputes (~55% of volume), then enable gated autonomous resolution on bounded low-risk actions (<= R$ 300) to reach ~35–45% containment in 90 days."*
- **Illustrative Unit Economics (State as Assumptions):**
  - Baseline: `200,000` tickets/mo × `R$ 16.00` blended human cost = `R$ 3.20M/mo`.
  - Target after Phase 2 (`40%` clean E2E containment = `80,000` resolved tickets): routed AI + infra cost `~R$ 0.85/resolved ticket` (`80%` fast/tuned extraction & routing, `20%` frontier reasoning + Compact DTOs) = `R$ 68k/mo` variable AI spend.
  - Gross operational savings: `(80,000 × R$ 16.00) - R$ 68k = R$ 1.21M/mo` (~`38%` net cost reduction on total support pool), while PII redaction + deterministic BACEN compliance gates hold policy violations at zero.

#### Worked Case B — Enterprise Retail / Telecom VP: WhatsApp Returns & Cross-Sell Without Brand Liability
- **BLUF Recommendation:** *"Automate exchanges/returns first because deterministic stock + pricing validation drives immediate margin recovery and trust; layer cross-sell only as a whitelisted post-resolution step backed by catalog RPCs."*
- **Why This Wins with C-Levels:** Directly matches `CentralOps` production lesson—an LLM must *never* invent discounts, stock, or delivery dates. Deterministic DB RPCs compute price/stock; post-validators block forbidden promises before Meta WhatsApp dispatch.

---

### Round 4 — Product Review (30 min — Not an Interview)
Treat as peer-to-peer architecture curiosity. High-signal questions to ask:
1. *"Where does the deterministic state machine sit in your stack—code-defined workflows around model steps, or declarative graphs inside the platform?"*
2. *"How does your eval harness score intermediate tool trajectories and run against customer sandbox APIs without mutating prod data?"*
3. *"When wrapping a client's legacy ERP with flaky webhooks or non-idempotent POSTs, what SDK primitives exist today vs what does the FDE build per customer?"*
4. *"How do you implement prompt/PII redaction and deterministic safety gates for regulated Brazilian clients (LGPD, BACEN)?"*
5. *"How is smart model routing configured—static per step, confidence-escalated, or per-customer margin targets?"*
6. *"What does the feedback loop look like when an FDE discovers a recurring edge case in São Paulo—how fast does a fix become a core platform primitive?"*

---

### Round 5 — Global CTO Cultural Interview (15 min)

Keep every answer **25–45 seconds max**:
1. **Why this role & company specifically?** -> *"I want to build production autonomous agents at enterprise scale with strict evals and safety gates. I bring the rare hybrid of 3 years as a CFO + 15 years leading complex client transformations, combined with solo hands-on engineering of MCP tool gateways, live-DB eval suites (`CetraBench`, 49% -> 94%), and deterministic guardrails."*
2. **Hardest production AI failure you fixed?** -> *"Strict GBNF grammar decoding collapsed our domain accuracy by 21–40 points, and under unconstrained JSON an agent could echo ungrounded prices or leak values on null fields. I replaced GBNF with `json_object` + `tool_choice: required` + deterministic post-validators against tool outputs and adversarial regression suites—reaching 0 policy violations across 149 held-out cases."*
3. **When do you say NO to an agent?** -> *"Whenever deterministic rules, SQL, or a single structured call solve it cheaper and safer. At MPB, I used an LLM only to classify invoices against a closed ERP cost-center enum, backed by 100% human queue review and direct API posting—never letting an agent invent accounting logic."*
4. **Why leave the CFO chair to build hands-on?** -> *"Enterprise transformations stall when C-level business diagnosis and production engineering sit in separate rooms. As CFO I built the n8n + SQL automations myself because prototypes changed minds faster than slide decks. FDE makes that exact bridge my full-time job."*
5. **Questions for the Global CTO:**
   - *"What separates your top 10% FDEs globally in their first 90 days from solid engineers who struggle?"*
   - *"Where is the biggest technical gap right now between customer production reality and your core agent platform?"*
   - *"For the São Paulo expansion, how closely do local FDEs collaborate with core engineering in HQ?"*

---

## 5. Six Top-Down STAR+R Cards (<= 90s Each, Verified Facts Only)

1. **Deterministic Guardrails & MCP Gateway (`CentralOps`)** — *Use for: safety gates, prompt injection, architecture*
   - **BLUF:** Built a customer-facing omnichannel agent that cannot leak cross-tenant data or invent prices because every write passes through scoped DB RPCs and deterministic post-validators (`0` violations across `149` held-out cases).
   - **Action:** 16 MCP tools bound to `agent.call_tool` (no-table DB role, 10-min signed JWTs discarding model-supplied IDs); pre-LLM intent/opt-out gates; `json_object` + `tool_choice: required` + post-validators checking every number against tool receipts (`UNGROUNDED_PRICE`, `STOCK_CONTRADICTION`).
   - **Result:** Replaced brittle GBNF (`-21` to `-40` pts drop), hitting `0/149` violations and safe model-provider swaps.
2. **Automated Evals, Trajectory Scoring & Regression Loops (`S2-Bench100` / `CetraBench`)** — *Use for: evals, testing, model tuning*
   - **BLUF:** Eliminated vibe-check deployments by gating every checkpoint on decontaminated frozen benchmarks and live read-only PostgreSQL trajectory suites (`49% -> 94%` strict accuracy, `p = 7e-8`).
   - **Action:** Built `S2-Bench100` (8-gram decontaminated) and `CetraBench` (`BEGIN READ ONLY ... ROLLBACK` across 16 tool/safety categories); turned failure families (`v1-v4`, `1,941` trajectories) into regression tests; ran QLoRA/16-bit LoRA/RFT/GKD/DPO/GRPO ablations.
   - **Result:** `100/100` schema validity, `61/61` dev and `88/88` held-out compliance, beating the `26B-A4B MoE` teacher (`82/100`).
3. **Context Hygiene, Smart Routing & Unit Economics (`CetraOps` Serving)** — *Use for: latency, token cost, unit economics*
   - **BLUF:** Cut tool return tokens by `79%`, halved multi-turn p50 latency (`56.3s -> 29.0s`), and cut warm turn latency from `~89s` to `1.3s` while enforcing per-route daily USD caps.
   - **Action:** Compact DTO tool schemas (`1,995 -> 414` tokens), 5-domain Multi-LoRA with `--no-kv-unified` slot affinity, pre-warmed Prefix KV Caching, DB-driven `ai.model_routes`, `ai.runs` per-call ledger, and CI/CD-gated MTP (`92.6%` JSON vs disabling on short tool calls).
4. **Resilient Tool Wrapping & Operational ERP Integration (`Siê Joy Bot` + `MPB` AI AP)** — *Use for: messy enterprise APIs, idempotency, retries*
   - **BLUF:** Built an expanding multi-skill operational WhatsApp ERP assistant acting across company workflows without duplicate writes (`0` duplicates across `850` messages on partner reimbursements) and replaced 3 manual AP channels with an automated Microsoft 365 + n8n + Sienge ERP pipeline.
   - **Action:** Progressive operational RPC skills on CentralOps with deterministic `UUID v5` idempotency keys on confirmed financial writes + pending list separation (`Siê Joy Bot`); Docling extraction + active cost-center scoping + 100% human queue + monthly confirmed-example prompt loop (`MPB`).
5. **Error Isolation & Unattended Reliability (`Mr Irrelevant` + `CareerOps`)** — *Use for: observability, circuit breakers, recovery*
   - **BLUF:** Kept unattended agents running across `41,000+` scheduled runs without silent failures using circuit breakers, ordered fallbacks, and explicit crash-recovery states.
   - **Action:** Concurrency semaphores, circuit breakers (`queue > 2` / `TTFT > 8s`), pre-OOM guards, ordered LLM fallback ending in deterministic text (`Mr Irrelevant`), and `unknown_outcome` verify-before-retry state machine (`CareerOps`).
6. **C-Level Business Decomposition & Process Before Tech (`MPB` CFO + World Bank)** — *Use for: executive buy-in, ROI, program delivery*
   - **BLUF:** Diagnosed missing project labor margins as a process gap—not a reporting gap—and shipped a Teams Power Apps + SQL allocation system integrated with payroll and a company-wide Sienge ERP rollout (`200+` staff), backed by coordinating a `312,000`-resident World Bank urban program.

---

## 6. Day-to-Day Rhythm & 10-Minute Pre-Call Checklist

- **Morning (Audit):** `ai.runs` traces, failure families (`v1-v4`), circuit-breaker triggers, token/USD budget burn.
- **Midday (Embed):** Process mapping with client ops/finance, wrapping flaky APIs with DTOs/idempotency/JWT scoping, adding safety gates.
- **Afternoon (Ship):** Turn new failure traces into `CetraBench` regression tests, adjust `ai.model_routes` & prompts, gate release on eval suite before evening traffic.

**10-Minute Pre-Call Checklist:**
- [ ] Open `docs/interview_prep_wizhire_FDE.md` + tailored CV (`docs/cv_wizhire_FDE_sao_paulo.md`).
- [ ] Speak the 45-second motivation BLUF + 35-second honest 10k-scale answer aloud once.
- [ ] Keep 90-second timer in sight: **Sentence 1 = Answer -> Sentences 2–4 = Mechanism + Metric -> Stop.**

---

# PARTE 2 — PORTUGUÊS

## 1. DNA da Empresa, da Vaga e dos Perfis de Referência

### 1.1 Leitura Prática da Empresa e da Vaga
- **Arquétipo da Empresa:** Plataforma corporativa de agentes autônomos de IA em hipercrescimento (pós-Série C, status bem acima de unicórnio — mesmo segmento de **Sierra**, **Decagon** e **Palantir AIP**), operando dentro de grandes empresas reguladas (bancos, seguradoras, telecoms, grande varejo/utilities) em voz, chat, e-mail e mensageria, executando ações reais nos sistemas internos (trocas/devoluções, troubleshooting T0/T1/T2 de ponta a ponta).
- **O que o FDE Faz na Prática:** 40% engenharia de agentes/ferramentas/evals + 35% imersão nos times do cliente para mapear fluxos desorganizados e encapsular APIs legadas + 25% decomposição de negócio e otimização de custo/ROI.
- **Processo no Brasil (5 Etapas):**
  1. **RH (20 min):** Motivação genuína top-down + checagem objetiva de perfil/logística.
  2. **Entrevista Técnica (1 h):** Engenharia de Software e Arquitetura Agêntica E/OU implementação prática (15–20 min definindo o MVP e colocando de pé rápido).
  3. **Decomposição de Negócio (30–60 min):** Case executivo C-level até chegar a um roadmap lógico de pilotos com ROI claro.
  4. **Product Review (30 min — Não é entrevista):** Conversa aberta para conhecer o produto, o que fazem, como e por quê.
  5. **Entrevista Cultural com o Global CTO (15 min):** Motivação autêntica, precisão factual e barra de ownership.

### 1.2 Análise dos Perfis de Referência (8 Links da WizHire)
Pesquisas públicas confirmam o padrão dos 6 perfis verificáveis (`matthewichan` e `fsmv` estão privados/não indexados):

| Perfil | Histórico Público Verificado | Sinal que a Empresa Busca |
|---|---|---|
| `nickarndt` | **Nick Arndt** — Agent Strategist na **Sierra** | Leva agentes corporativos de piloto para produção em escala; dono da adoção e do resultado no cliente. |
| `mikepena1` | **Mike Peña** — Tech Lead de IA e ex-**FDE da Palantir** | Execução técnica embarcada no cliente + arquiteturas LLM/AIP em grandes corporações. |
| `stefanostamato` | **Stefano Stamato** — Brasileiro formado em Ciência da Computação no Canadá (Medalha TRU), Head of Product na Vivacity (automação com IA), SWE na **Clio** e Learned Hand | Produto 0-a-1 + engenharia full-stack + automação aplicada com IA. |
| `lurueda` | **Luis Rueda** — Tech Lead na **Cisco** (Colômbia) | Python, FastAPI, LangChain/LangGraph e entrega de plataformas corporativas complexas. |
| `dorta` | **Ricardo Dorta** — Arquiteto Corporativo e **Microsoft MVP** (Sorocaba/SP) | Integração corporativa pesada, arquitetura sólida e presença técnica sênior em SP. |
| `moisesdiazm` | **Moises Diaz** — Desenvolvedor ativo em fine-tuning no Hugging Face | Base prática em treinamento e avaliação de modelos/transformers. |

**Seu Diferencial Único:** A maioria dos FDEs nunca sentou na cadeira de diretoria do cliente. Você une **3 anos como CFO** em consultoria de 200+ pessoas (implantação de ERP Sienge, orçamento, BI, contas a pagar com IA), **modelagem de engenharia e econômico-financeira de projeto de infraestrutura de US$ 100M+ para grupo Top 50 em faturamento no Brasil (sob NDA)** e **12 anos coordenando programas do Banco Mundial**, **com** entrega prática solo de agentes MCP, suítes de avaliação em banco real (`CetraBench`) e guardrails determinísticos.

### 1.3 E-mail Top-Down Pronto para Enviar (`paulo@wizhirellc.com`)

*(Veja o texto pronto em inglês na Seção 1.3 acima — o processo exige inglês avançado e o recrutador `paulo@wizhirellc.com` avalia o estilo top-down já no e-mail de candidatura.)*

---

## 2. Protocolo de Comunicação Top-Down (Filtro Eliminatório)

**Fórmula em 4 Frases (Alvo: 35–75s; Teto: 90s):**
1. **Resposta Direta (Frase 1):** Dê a resposta, o número, o Sim/Não ou a decisão arquitetural logo na primeira frase.
2. **Mecanismo Exato (Frase 2):** Cite a regra específica de código/banco/protocolo (nunca abstrações vagas).
3. **Métrica Verificada (Frase 3):** Traga o número real de antes/depois ou taxa de aprovação.
4. **Trade-off e Parada (Frase 4):** Um limite honesto ou trade-off e pare: *"Se fizer sentido, posso detalhar o código ou os modos de falha."*

### 8 Reescritas Antes vs. Depois (Do Vago para o Factual)

1. **Guardrails:** *"Decodificação estrita por gramática GBNF derrubou a acurácia em 21 a 40 pontos. Substituí por `json_object`, `tool_choice: required` e validadores determinísticos pós-geração conferindo preços e estoque contra as ferramentas — chegando a 0 violações de política em 149 casos held-out."*
2. **Idempotência:** *"No nosso assistente operacional multi-habilidades no WhatsApp (`Siê Joy Bot`), ideias do grupo ficam numa lista pendente e escritas financeiras reais no ERP exigem confirmação inequívoca com chave determinística `UUID v5` — gerando 11 reembolsos em 850 mensagens com 0 duplicidades possíveis."*
3. **Contexto e Latência:** *"Payloads verbosos inchavam o prefill e levavam o p50 multi-turno a 56,3s. Schemas em DTO compacto cortaram 79% dos tokens de retorno (1.995 para 414 na busca de catálogo), reduzindo o p50 pela metade (29,0s), e Prefix KV Caching pré-aquecido baixou turnos quentes de ~89s para 1,3s."*
4. **Evals:** *"S2-Bench100 (descontaminado 8-gram) e CetraBench (executando transações reais `BEGIN READ ONLY` no PostgreSQL em 16 categorias de trajetória) aprovam cada modelo por teste exato de McNemar (`p = 7e-8`). RFT com verificador + SFT diverso elevaram a acurácia estrita de 49% para 94% com 100/100 de schema válido."*
5. **IA Corporativa na MPB:** *"Na MPB, notas de contas a pagar chegavam por 3 canais com digitação manual. Centralizei via API do Microsoft 365 em fluxo n8n + Docling, restringi o LLM aos centros de custo ativos do Sienge, impus fila com 100% de revisão humana e retroalimentação mensal de exemplos confirmados."*
6. **Diagnóstico C-Level:** *"A diretoria não tinha margem real por projeto porque a mão de obra — o maior custo — não era rateada. Diagnostiquei falta de processo, não de relatório: entreguei um app em Power Apps no Teams + SQL com aprovação de diretores integrado à folha e aos centros de custo do Sienge."*
7. **Mudança para SP e Viagens:** *"Sim — tenho disponibilidade para mudança para São Paulo sem auxílio-mudança e viagens regionais de 2 a 3 dias por semana, com janela de transição de 3 semanas."*
8. **Lacuna de 10 mil usuários simultâneos:** *"Meus agentes em produção atenderam operações de varejo PME, ligas multi-tenant e finanças corporativas internas — não 10 mil sessões simultâneas ao vivo. Porém, as primitivas críticas de escala segura (RPCs sem estado sob JWT curto, idempotência `UUID v5`, circuit breakers e tetos de custo por chamada) já rodam em produção, e domino exatamente a camada de filas/pooling necessária para 10k."*

---

## 3. Como Responder com Honestidade à Lacuna de 10.000 Usuários Simultâneos

**Script Falado de 35 Segundos:**
> "Sendo totalmente transparente: meus agentes construídos sozinho rodaram em produção para varejo PME, bot multi-tenant com `41.000+` execuções agendadas e fluxo corporativo interno — não em picos de 10.000 usuários simultâneos. O que já comprovei ponta a ponta em produção é a camada mais difícil de corretude: RPCs MCP sem estado sob JWT assinado de 10 minutos, chaves de idempotência `UUID v5` (`0` duplicidades), validadores determinísticos pós-geração (`0/149` violações), evals em banco real (`CetraBench`) e circuit breakers com ledger de custo (`ai.runs`). Escalar desse padrão para 10k sessões simultâneas é engenharia de infraestrutura: workers horizontais atrás de filas com backpressure (`PGMQ`/SQS/Kafka), pooling transacional (`PgBouncer`), pools multi-provedor com token bucket de RPM/TPM + prefix caching, dedup centralizado em Redis/DB e tracing distribuído OpenTelemetry."

---

## 4. Guia das 5 Etapas no Brasil

### Etapa 1 — RH (20 min)
- **Pitch Top-Down de 45s:** *"Dois motivos concretos: quero atuar em escala corporativa onde evals automatizados, idempotência e guardrails determinísticos decidem se o agente executa ações reais com segurança; e a vaga de FDE une exatamente meus dois mundos — 15 anos de transformação e 3 anos como CFO em consultoria de 200+ pessoas, somados à construção prática em 2026 de agentes MCP, suítes de eval em PostgreSQL real (`49% -> 94%`) e guardrails determinísticos."*
- **Checagens rápidas:** mudança SP sem custo à empresa (OK), viagens 2–3 dias/semana (OK), faixa `9–13,5k USD/mês` CLT + options 4 anos/1 ano cliff (alinhado na metade superior pelo perfil híbrido CFO + sistemas de IA), transição de 3 semanas encerrando consultorias independentes sem conflito, inglês C1 / português nativo.

### Etapa 2 — Entrevista Técnica (1 h: Arquitetura Agêntica + MVP em 15–20 min e Código)
- **Protocolo dos 60 minutos:**
  1. **Min 0–5:** 3 perguntas cirúrgicas (KPI de negócio, ações irreversíveis/reguladas, falhas da API legada).
  2. **Min 5–15:** Desenhe máquina de estados determinística em 4 passos (`INTAKE -> FETCH_CONTEXT -> POLICY_GATE -> COMMIT_OR_ESCALATE`) e isole o **menor corte vertical** (1 fluxo feliz + 2 travas determinísticas; o resto vai para Fase 2).
  3. **Min 15–50:** Escreva DTOs tipados (Pydantic), wrapper idempotente (`UUID v5` + `UNKNOWN_OUTCOME` read-before-retry), validador determinístico pós-geração e log estruturado (`trace_id`, latência, tokens, custo).
  4. **Min 50–60:** Rode 3–5 testes automatizados (fluxo feliz, retry sem duplicar, bloqueio determinístico de violação).

### Etapa 3 — Decomposição de Negócio (30–60 min Case C-Level)
- **Roteiro em 6 Passos:** (1) Traduzir pedido vago em 1 KPI de DRE/P&L; (2) Declarar premissas numéricas explícitas sem travar pedindo dados; (3) Separar o que exige agente do que é regra/SQL determinístico; (4) Propor roadmap sequenciado (Semana 1–3 shadow/assist -> Semana 4–8 escritas seguras limitadas -> Mês 3+ T2); (5) Calcular economia unitária (`custo_por_tarefa_resolvida` com roteamento 80% modelo rápido / 20% frontier vs custo humano); (6) Fechar critério de sucesso de 90 dias e gatilho de rollback.

### Etapa 4 — Product Review (30 min — Não é entrevista)
- Pergunte sobre: máquina de estados no runtime vs plataforma declarativa; evals de trajetória sem sujar banco de cliente; SDK de idempotência para ERPs legados instáveis; isolamento LGPD/BACEN; roteamento dinâmico por margem; e velocidade com que aprendizados de FDE viram produto core.

### Etapa 5 — Entrevista Cultural com Global CTO (15 min)
- Respostas de 30s para: motivação real, pior falha em produção corrigida (`GBNF -21 a -40 pts` -> validadores pós-geração `0/149`), quando dizer NÃO a um agente (`MPB` enum fechado + fila humana vs lógica contábil livre), por que sair de CFO para FDE hands-on, e 3 perguntas diretas ao CTO sobre a régua dos top 10% FDEs nos primeiros 90 dias e a expansão em São Paulo.

---

## 5. Seis Casos STAR+R Top-Down (<= 90s Cada, Fatos Verificados)

1. **Guardrails Determinísticos & Gateway MCP (`CentralOps`):** Agente omnichannel preso a 16 RPCs MCP sob JWT de 10 min e papel sem acesso a tabelas + validadores pós-geração no lugar de GBNF (`0` violações em `149` casos).
2. **Evals Automatizados, Trajectory Scoring & Regressão (`S2-Bench100` / `CetraBench`):** Benchmarks congelados descontaminados (8-gram) + transações `BEGIN READ ONLY` no PostgreSQL com teste McNemar (`p = 7e-8`) e regressão `v1-v4` (`49% -> 94%` acurácia estrita).
3. **Higiene de Contexto, Roteamento & Economia Unitária (`CetraOps`):** DTOs compactos (`-79%` tokens, p50 `56,3s -> 29,0s`), Multi-LoRA com `--no-kv-unified`, Prefix KV Caching (`~89s -> 1,3s`), `ai.model_routes` com tetos em USD e ledger `ai.runs`.
4. **Integração Operacional ao ERP & Idempotência (`Siê Joy Bot` + `MPB` Contas a Pagar):** Assistente operacional multi-habilidades no WhatsApp interagindo via RPCs com o CentralOps usando chaves `UUID v5` em escritas financeiras (`0` duplicidades em `850` mensagens) + pipeline Microsoft 365 API + n8n + Docling + Sienge ERP com fila 100% humana e ciclo mensal de retorno.
5. **Isolamento de Falhas & Operação Contínua (`Mr Irrelevant` + `CareerOps`):** Circuit breakers (`queue > 2` / `TTFT > 8s`), cadeia de fallback até texto determinístico (`41.000+` execuções) e recuperação por estado `unknown_outcome`.
6. **Decomposição Executiva & Mudança Corporativa (`MPB` CFO + Banco Mundial):** App Power Apps no Teams + SQL para custo real de mão de obra por projeto + ERP Sienge (`200+` pessoas) + coordenação do Programa Lagoas do Norte (`312 mil` habitantes, Banco Mundial).

---

## 6. Ritmo Diário & Checklist de 10 Minutos Antes

- **Manhã (Auditoria):** Traces `ai.runs`, regressões `v1-v4`, circuit breakers e gasto por rota.
- **Meio do dia (Imersão):** Mapear fluxos no cliente, encapsular APIs com DTOs/idempotência/JWT e implantar travas determinísticas.
- **Tarde (Entrega):** Transformar casos de borda do dia em testes permanentes no `CetraBench`, ajustar roteamento/custo e publicar antes do fechamento.

**Checklist 10 min antes:**
- [ ] Abrir este guia e o CV `docs/cv_wizhire_FDE_sao_paulo.md`.
- [ ] Treinar em voz alta 1x o pitch de 45s e a resposta de 35s sobre 10k usuários simultâneos.
- [ ] Timer visível: **Frase 1 = Resposta -> Frases 2–4 = Mecanismo + Métrica -> Parar em < 90s.**
