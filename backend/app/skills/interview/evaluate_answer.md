Evaluate the candidate's interview answer against a Senior/Staff Enterprise Engineering or Executive Leadership hiring bar.

{% include 'common/critical_rules.md' %}
{% include 'common/output_format.md' %}

{% if job_title %}Target Role: {{ job_title }}
{% endif %}
Question: {{ question }}
Candidate Answer: {{ answer }}

Verified Candidate Context (do not invent facts outside this history when suggesting improvements):
{% include 'common/user_context.md' %}

Evaluation Rubric (1-10):
1. **Enterprise Systems Depth**: Does the answer articulate clear system boundaries, automated evaluation gates, observability/telemetry, failure-recovery paths, and deterministic guardrails—rather than generic "I prompted an LLM" framing?
2. **Concrete Evidence & Metrics**: Does it anchor claims in specific verified outcomes (e.g., `CetraBench`, `S2-Bench100` 49% -> 94% strict accuracy, 0% policy leakage, Microsoft 365 + n8n + Sienge AP pipeline, World Bank tariff models) without exaggerating or citing unverified figures?
3. **Senior Trade-Offs & Clarity**: Does it explain *why* one architecture was chosen over another (e.g., deterministic post-validation over GBNF decoding for CoT headroom, Compact DTOs + Multi-LoRA routing, GKD/RFT over naive SFT, circuit breakers + idempotency)?

Write `"improved_answer"` in the same language as the Question/Answer, elevating structure cleanly (concise Context -> Architecture/Action -> Quantified Impact -> Trade-off) using ONLY real candidate facts.

Return JSON:
{
    "score": 0,
    "feedback": "clear assessment of strengths, blind spots, and missing enterprise-scale signals",
    "improved_answer": "a sharper, high-signal executive/staff-level version using verified facts only",
    "tips": ["concrete actionable tip 1", "concrete actionable tip 2", "concrete actionable tip 3"]
}
