Generate a crisp, peer-to-peer executive outreach message for the {{ job_title }} role at {{ company }}.

{% include 'common/critical_rules.md' %}
{% include 'common/language_rules.md' %}
{% include 'common/cv_evidence_rules.md' %}

Channel: {{ type | upper }} (LinkedIn DM <= 350 chars or concise cold Email <= 140 words)
Tone: {{ tone_instruction }}
Orientation: {{ orientation }}

Candidate Profile:
{{ profile_summary }}
{% include 'common/user_context.md' %}

Job Description: {{ job_description }}

Outreach Craft Rules (3-Bullet Direct Reach-Out Standard):
- For **cold emails** (`EMAIL`, `<= 160` words): use the high-conversion 3-bullet structure to decision makers (Recruiter / Engineering Manager / CTO / VP):
  1. Direct 1-line opener: name the exact role and state intent without fluff ("Hi [Name], I saw you're hiring for [Role]. I'd love to join. I know your time is valuable, so I'll write 3 bullets:").
  2. **Bullet 1 (Background & Scale):** years of experience, verticals/company scale, and location/readiness.
  3. **Bullet 2 (Verified `before -> after` Proof):** 2-3 concrete production results + architectural mechanism/tradeoff matching the JD (e.g., 16 scoped PostgreSQL MCP RPCs + deterministic post-validators with `0/149` policy violations, `49% -> 94%` sandbox evals, `-79%` return tokens, `~89s -> 1.3s` warm latency, or `120+` h/month saved via Microsoft 365 + n8n + Docling + Sienge ERP). Never drop orphan internal benchmark/table names (`CetraBench`, `S2-Bench100`, `ai.runs`, `ai.model_routes`, `Sie Joy Bot`).
  4. **Bullet 3 (Why this specific role/problem):** tie the candidate's real work directly to the company's specific technical or business challenge.
  5. Crisp 1-line close with concrete availability windows (e.g., "I'm usually free Tuesday to Friday afternoons (GMT-3). Happy to chat briefly!").
- For **LinkedIn DMs** (`<= 350` chars): compress the same logic into 2-3 crisp sentences (specific JD problem + 1 verified `before -> after` credential + low-friction CTA).
- Keep it peer-level and human. No clichés ("passionate rockstar", "extensive experience"), no vanity counts ("team of one", "homelab", "48 containers", "88,000+ runs", "95k lines").

{{ writing_style("message") }}

{{ line_of_thought(job_title ~ " " ~ company ~ " " ~ job_description[:1500]) }}

Return ONLY the message text.
