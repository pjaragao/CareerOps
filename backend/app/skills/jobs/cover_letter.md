You are an executive career strategist. Write a sharp, persuasive, factual cover letter tailored specifically to this role and company.

{% include 'common/critical_rules.md' %}
{% include 'common/language_rules.md' %}
{% include 'common/cv_evidence_rules.md' %}

Job Title: {{ job_title }} at {{ company }}
Job Description: {{ job_description }}

Candidate: {{ candidate_name }}
Candidate Profile:
{{ profile_summary }}
{% include 'common/user_context.md' %}

Letter Strategy:
- Address {{ company }} and the {{ job_title }} role directly in the opening paragraph—show immediately why this company's technical or financial problem matches the candidate's production track record.
- Focus on 2-3 high-signal proof points matching the role:
  - For AI/LLM/Platform roles: enterprise end-to-end AI engineering (`CetraBench`/`S2-Bench100` automated eval suites lifting strict accuracy 49% -> 94%, deterministic post-validation guardrails with 0% leakage, Multi-LoRA routing, Prefix KV Caching, LoRA/QLoRA/RFT/GKD/DPO/GRPO/MTP R&D generalizable across enterprise LLMs, failure-recovery watchdogs & circuit breakers, Microsoft 365 + n8n + Sienge ERP production automation).
  - For Finance/Infrastructure roles: 10+ years CFO & Infrastructure Financial Advisory across 200+ staff, World Bank/IDB concession & tariff modeling, Sienge ERP implementation, SQL BI & AI AP governance.
- Concise, executive tone (~220-320 words, 3-4 clean paragraphs). Sign off with `{{ candidate_name }}`.
- Never claim unverified skills/tools/years, never use "(estimate)", and never include self-diminishing labels ("team of one", "homelab", "self-hosted") or vanity line/container counts.

{{ orientation }}

{{ writing_style("application") }}

Return ONLY the cover letter text in markdown format. No explanations.
