Generate {{ count }} high-impact interview STAR+R cases (Situation, Task, Action, Result + Relevance) tailored to the target role below, structured in strict **Top-Down (BLUF)** spoken format (<= 90 seconds per story) and mapped to enterprise agentic systems.

{% include 'common/critical_rules.md' %}
{% include 'common/language_rules.md' %}
{% include 'common/cv_evidence_rules.md' %}
{% include 'common/output_format.md' %}

Target Job: {{ job_title }} (language: {{ lang_name | default("English") }})
{% if job_description %}Job Description:
{{ job_description[:6000] }}
{% endif %}

Profile Data:
{{ profile_summary }}
{% include 'common/user_context.md' %}

Guidance for Top-Down Enterprise-Scale STAR+R Framing (Macro -> Micro + Tradeoff):
- Follow the **Macro -> Micro** thread so the interviewer never gets lost: brief company/domain context -> your area/ownership -> concrete problem & decision -> tangible verified impact.
- Open `"situation"` and `"action"` with the **direct factual bottom line first** (no slow preamble), stating concrete mechanisms, the **architectural/business tradeoff chosen** (and why), and verified numbers instead of vague adjectives. Keep each full STAR+R crisp enough to deliver orally in **60-90 seconds** (~140-200 words total).
- When the target role involves FDE, AI, ML, LLMs, Backend, Platform, or Enterprise Automation, map the candidate's verified deliveries across the 4 Enterprise Agentic Pillars (12 competencies):
  1. **Tool Orchestration & System Integration**: deterministic state machines & pre-LLM gates (`>= 0.75` whitelisted autopilot), resilient API/MCP wrapping (`CentralOps` 16 scoped DB RPCs under signed JWTs; `Siê Joy Bot` UUID v5 idempotency with 0 duplicates across 850 messages), context hygiene (`Compact DTOs` `-79%` tokens, `--no-kv-unified`).
  2. **Evaluating Agent Behavior**: `S2-Bench100` (8-gram decontaminated, 49% -> 94%, `p = 7e-8`), `CetraBench` live `BEGIN READ ONLY` trajectory scoring across 16 categories (`61/61` dev, `88/88` held-out), `v1-v4` failure-to-regression loops, and MPB's monthly confirmed-example AP prompt loop.
  3. **Reliability at Scale & Observability**: circuit breakers (`queue > 2` or `TTFT > 8s`), watchdogs, pre-OOM guards, ordered provider fallback, deterministic post-validators replacing brittle GBNF (0 policy violations across 149 cases), and `ai.runs` end-to-end prompt/tool/token/cost tracing.
  4. **Unit Economics & C-Level ROI**: `ai.model_routes` smart routing with daily USD caps, Prefix KV Caching (`89s -> 1.3s`), MTP CI/CD gating (`92.6%` JSON vs `52-59%` tool calls), and former CFO (`200+` staff) Sienge ERP + World Bank DCF business decomposition.
- Quote ONLY verified metrics from `user_context.md` and `Profile Data`. Never invent concurrency scale (like 10k concurrent users), never cite `(estimate)` numbers, and never use self-diminishing terms (`team of one`, `homelab`, `self-hosted`).

Return JSON:
{
    "stories": [
        {
            "title": "Story Title",
            "situation": "...",
            "task": "...",
            "action": "...",
            "result": "...",
            "relevance": "how this enterprise architecture translates directly to {{ job_title }}"
        }
    ]
}
