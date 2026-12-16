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

Letter Strategy (Top-Down Precision):
- Open sentence 1 with the direct answer (state exact role fit + primary production thesis immediately—context comes second, never start with fluffy intro/storytelling).
- Structure the body as 3 tight, high-signal proof points (prefer concise scannable bullets with `before -> after` metrics and explicit architectural/business tradeoffs) matching the company's operating model (**Tech-Core** vs. **Traditional**):
  - For FDE/Agentic/AI/LLM/Platform roles: open with plain business/product outcomes before citing mechanisms and 1-2 verified metrics—omnichannel customer agent (`CentralOps` retail ERP) using scoped MCP RPCs + deterministic safety validators replacing brittle grammar constraints (`0` policy violations across `149` held-out cases), expanding multi-skill operational WhatsApp ERP assistant with `UUID v5` idempotent financial writes (`0` duplicates across `850` messages), custom domain-specific evaluation suites over live read-only PostgreSQL sandboxes (`49% -> 94%` strict accuracy), Enterprise RAG + latency/cost optimization (`-79%` tool tokens, prefix caching `~89s -> 1.3s`, smart model routing & daily USD caps), circuit breakers, and C-level delivery (`MPB` Microsoft 365 + n8n + Docling + Sienge ERP AP pipeline saving `120+` h/month, CFO leadership, US$100M+ infrastructure modeling). Never drop orphan internal benchmark/table names (`CetraBench`, `S2-Bench100`, `ai.runs`, `ai.model_routes`, `Sie Joy Bot`).
  - For Finance/Infrastructure roles: 10+ years CFO & Financial Advisory across 200+ staff, US$100M+ infrastructure engineering & economic-financial modeling for a Top-50 Brazilian corporate group (under NDA), World Bank/IDB concession & tariff modeling, Sienge ERP implementation, SQL BI & AI AP governance.
- Concise, executive top-down tone (~180-260 words; state facts, never vague adjectives). Close with a direct, low-friction availability line and sign off with `{{ candidate_name }}`.
- Never claim unverified skills/tools/years or unverified concurrency scale, never use "(estimate)", and never include self-diminishing labels ("team of one", "homelab", "self-hosted") or vanity line/container counts.

{{ orientation }}

{{ writing_style("application") }}

Return ONLY the cover letter text in markdown format. No explanations.
