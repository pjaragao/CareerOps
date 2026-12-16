Evaluate the candidate's interview answer against a Senior/Staff Forward Deployed AI Engineer and Executive Leadership hiring bar (Interview Prep 2.0).

{% include 'common/critical_rules.md' %}
{% include 'common/output_format.md' %}

{% if job_title %}Target Role: {{ job_title }}
{% endif %}Round Mode: {{ round_type | default("general") }}
Question: {{ question }}
Candidate Answer: {{ answer }}

Verified Candidate Context (do not invent facts outside this history when suggesting improvements):
{% include 'common/user_context.md' %}

Evaluation Rubric (1-10):
1. **Top-Down Precision & Brevity (`top_down_score`, critical filter — Catch -> Answer -> Stop)**:
   - Did the candidate apply **Catch -> Answer -> Stop**: state the DIRECT ANSWER / FACT in the very first sentence (and literally "Yes" or "No" as the first word on yes/no questions) before giving context, then stop without rambling?
   - Did they state concrete facts, mechanisms, and verified numbers instead of vague abstractions (e.g., "idempotency keys and a per-step retry budget stopped duplicate writes" instead of "we fixed retry issues")?
   - Did they keep it tight (`<= 90-120` seconds spoken / `~150-240` words) without drifting into a 2+ minute bottom-up monologue?
   - Estimate spoken duration (`estimated_spoken_seconds`) assuming ~145 words/minute.
2. **Enterprise Agentic Depth & Senior Tradeoff Gate (IC4+ vs IC3 test)**:
   - Does the answer name the **concrete dependencies**, the **architectural decision they forced**, the **tradeoff / operational cost**, and **when the alternative choice wins**? (IC3 executes designs; IC4+ owns tradeoffs against real constraints.)
   - Does it cover concrete system boundaries across the 4 pillars (Tool Orchestration & Idempotent Wrapping, Automated Evals & Trajectory Scoring + Regression Loops, Reliability/Circuit Breakers/Safety Gates/Observability, Token/Step Budgets & Smart Model Routing) or C-level business decomposition & ROI?
3. **Concrete Verified Evidence & Honesty**:
   - Does it anchor claims in real verified history (`CentralOps` 16 MCP RPCs + signed JWTs, `CetraBench` live `BEGIN READ ONLY` evals, `S2-Bench100` 49% -> 94% `p = 7e-8`, 0% policy leakage across 149 cases over GBNF, `Siê Joy Bot` UUID v5 0 duplicates across 850 msgs, `ai.runs`/`ai.model_routes`, `MPB` Microsoft 365 + n8n + Sienge AP pipeline, World Bank DCF models) without exaggerating or inventing scale (e.g., never claiming 10,000 concurrent users)?
4. **Senior Trade-Offs & Round Calibration (`{{ round_type | default("general") }}`)**:
   - For `hr_cto`: authentic, sharp motivation + zero fluff.
   - For `technical_design`: clear 15-20m MVP scoping, deterministic vs LLM boundaries, idempotency, eval gates.
   - For `business_case`: C-level OKR/KPI framing, stated assumptions without stalling, sequenced pilot roadmap, unit economics ROI.

Write `"improved_answer"` in the same language as the Question/Answer using strict **BLUF (Bottom-Line Up Front)** structure:
- Sentence 1: Direct answer or factual headline.
- Sentences 2-4: Concrete architectural/business mechanism + verified metric.
- Final sentence: Crisp trade-off, honest boundary, or stop (total `<= 180` words, <= ~90s spoken), using ONLY verified facts.

Return JSON:
{
    "score": 0,
    "top_down_score": 0,
    "estimated_spoken_seconds": 0,
    "feedback": "candid assessment of top-down structure, precision vs vagueness, spoken length, and missing enterprise signals",
    "improved_answer": "a tight BLUF executive/staff-level rewrite using verified facts only (<= 180 words)",
    "tips": ["concrete actionable tip 1", "concrete actionable tip 2", "concrete actionable tip 3"]
}
