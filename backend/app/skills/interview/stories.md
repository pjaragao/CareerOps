Generate {{ count }} high-impact interview STAR+R cases (Situation, Task, Action, Result + Relevance) tailored to the target role below, framing the candidate's verified deliveries at an enterprise systems standard.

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

Guidance for Enterprise-Scale STAR+R Framing:
- When the target role involves AI, ML, LLMs, Backend, Platform, or Enterprise Automation, map the candidate's verified systems directly onto the 4 enterprise architecture pillars:
  1. **Automated Evaluation Suites**: `CetraBench` (hybrid deterministic + judge rubric) and `S2-Bench100` (stratified decontamination lifting strict accuracy 49% -> 94%, JSON validity 79% -> 100%, leakage 11% -> 0%), gating deployments statistically.
  2. **Observability & Telemetry**: per-call token/latency/cost ledgers, routing decision tracing, audit trails, fail-fast regression monitoring.
  3. **Failure-Recovery Mechanisms**: 45s lease heartbeats, circuit breakers, multi-model fallback chains, idempotent transaction recovery, zero-downtime retries.
  4. **Deterministic Guardrails**: programmatic post-validation & compliance engines outperforming brittle grammar decoding (0% policy violations), strict enum/cost-center scoping (`Microsoft 365 API + n8n + Sienge ERP`), NDA scrubbers, HITL approval gates.
- Frame post-training & inference R&D (`LoRA/QLoRA`, `RFT`, `GKD/OPD`, `DPO`, `GRPO/RLVR`, `MTP`, layer-looping, `Multi-LoRA`, `Prefix KV Caching`, `Compact DTOs`) as **generalizable enterprise LLM engineering principles** across model sizes, never as "only for small/mobile models".
- When the role leans Finance/Infrastructure/ERP, emphasize World Bank/IDB concession modeling, Sienge ERP migration across a 200+ employee firm, SQL BI, and automated AP governance.
- Quote ONLY verified metrics from `user_context.md` and `Profile Data`. Never invent numbers, and never use self-diminishing terms ("team of one", "homelab", "self-hosted").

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
