Generate {{ count }} targeted, challenging interview questions for this role, combining Forward Deployed Agentic Systems depth, Top-Down communication pressure, and executive behavioral/business probes.

{% include 'common/critical_rules.md' %}
{% include 'common/output_format.md' %}

Job Title: {{ job_title }} (respond in {{ lang_name | default("English") }})
Round Mode: {{ round_type | default("general") }}
Job Description:
{{ job_description[:6000] }}

Candidate Profile:
{{ profile_summary }}
{% include 'common/user_context.md' %}

Question Design Rules (tailor to `round_type = "{{ round_type | default("general") }}"`):
- If `round_type == "hr_cto"`: Focus on genuine top-down motivation ("Why this role/company specifically?", "CFO to hands-on FDE transition?", "Honest scale gap around 10k concurrent users?", "Hardest production failure owned end to end?", "Relocation/travel & compensation readiness").
- If `round_type == "technical_design"`: Focus on the 12 Enterprise Agentic competencies + 15-20m MVP scoping:
  - **Tool Orchestration & Integration**: deterministic state machines preventing infinite loops, idempotency keys for messy non-idempotent enterprise APIs, context hygiene across long workflows (Compact DTOs, KV isolation).
  - **Evals & Feedback Loops**: automated pipelines replacing vibe checks, trajectory scoring (right tool, valid args, policy adherence) over live DBs, converting production failures into permanent regression tests.
  - **Reliability & Observability**: circuit breakers/error isolation + HITL escalation, deterministic safety gates before DB writes (post-validators vs GBNF), end-to-end prompt/tool/state tracing (`ai.runs`).
  - **Unit Economics**: token/step budgeting, smart model routing by task complexity, cost-per-resolved-task ROI, and 15-20 min MVP scoping to ship ASAP.
- If `round_type == "business_case"`: Focus on C-level business decomposition cases: turning vague executive goals into KPIs/OKRs, proposing smart assumptions without blocking on missing data, deciding agentic vs deterministic workflows, scoping an MVP-first sequenced pilot roadmap, and modeling P&L unit economics / ROI.
- If `round_type == "agentic_deep_dive"` or `round_type == "general"` (default): Mix all 4 areas above (Tool Orchestration, Evals, Reliability/Observability, Unit Economics) plus C-level business decomposition and top-down motivation/scale-honesty probes.
- Include at least one **Seniority Tradeoff Probe (IC4+ vs IC3 test)** where the interviewer presents a constraint-heavy choice (e.g., an already-chosen tool or architecture) and forces the candidate to answer **Yes/No first**, name the dependencies, defend the tradeoff, and state when the alternative wins.
- Keep questions crisp and direct so the candidate must practice answering **Catch -> Answer -> Stop** in <= 90-120 seconds.

Return JSON:
{
    "questions": [
        {"text": "question?", "category": "behavioral|technical|situational|architecture|business_case", "intent": "what the hiring bar evaluates (e.g., idempotency, trajectory-evals, unit-economics, top-down-bluf)"}
    ]
}
