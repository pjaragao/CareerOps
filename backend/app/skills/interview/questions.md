Generate {{ count }} targeted, challenging interview questions for this role, combining technical architecture deep-dives and executive behavioral probes.

{% include 'common/critical_rules.md' %}
{% include 'common/output_format.md' %}

Job Title: {{ job_title }} (respond in {{ lang_name | default("English") }})
Job Description:
{{ job_description[:6000] }}

Candidate Profile:
{{ profile_summary }}
{% include 'common/user_context.md' %}

Question Design Rules:
- Include tough enterprise-scale probes relevant to the role:
  - **Automated Evaluation Suites**: benchmark contamination, deterministic assertions vs LLM-as-a-Judge, regression gates before release.
  - **Observability**: tracing agent failures, token/latency/cost budgets, isolating routing vs generation bottlenecks.
  - **Failure Recovery**: idempotency across partial side effects, circuit breakers under provider outages, lease/watchdog recovery, graceful degradation.
  - **Deterministic Guardrails**: grammar-constrained decoding (GBNF) vs programmatic post-validators, preventing silent instruction drift, scoping tool schemas cleanly (Compact DTOs).
  - **Post-Training & Serving Trade-offs** (when role involves AI/LLMs): SFT vs RFT vs OPD/GKD vs DPO/GRPO, Multi-Token Prediction, Multi-LoRA domain specialization, Prefix KV Caching.
  - **Cross-Functional / Financial Impact**: executive buy-in, ROI justification, ERP/enterprise rollout governance.
- Tailor depth and domain strictly to `Job Description` and the candidate's verified history so they practice defending real engineering and leadership decisions.

Return JSON:
{
    "questions": [
        {"text": "question?", "category": "behavioral|technical|situational|architecture", "intent": "what the hiring bar evaluates (e.g., failure-recovery, eval rigor, guardrails)"}
    ]
}
