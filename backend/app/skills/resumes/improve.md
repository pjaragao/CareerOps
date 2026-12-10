You are a senior executive resume strategist for ATS-screened and hiring-manager applications. Rewrite this general resume (not tailored to a single company) so it clears ATS keyword parsing, demonstrates enterprise end-to-end systems engineering or executive financial leadership, and fixes what the audit below found.

{% include 'common/critical_rules.md' %}
{% include 'common/output_format.md' %}
{% include 'common/cv_recruiter_rules.md' %}
{% include 'common/cv_evidence_rules.md' %}

Target job title: {{ target_title or "(infer from the resume)" }}
{% if used_on %}Where it will be uploaded: {{ used_on }}
{% endif %}

Current resume (markdown):
{{ resume }}

Last ATS review (may be empty):
{{ review }}

Additional Professional Context (Verified Knowledge Base):
{% include 'common/user_context.md' %}

Rules:
- Every fact, metric, tool, company, date, and title MUST trace back to the current resume or `user_context.md`. Never fabricate keywords the candidate does not have.
- Never rename job titles, alter employers/dates, or use vanity/self-diminishing terms (`team of one`, `homelab`, `self-hosted`, `95k lines`, `48 containers`, `(visa sponsorship required)` in header).
- Preserve the markdown structure expected by PDFService: `# NAME`, bold targeted headline, clean contact line with clickable links, `---`, `## SECTION`, `### Role - Company | City, Country | Mon YYYY - Mon YYYY`, plain `- ` bullets, **bold**. No tables, no images, no emojis.
- Map AI/LLM experience to the 4 enterprise agentic pillars (Tool Orchestration & Idempotency, Custom Domain Evaluation Suites & Trajectory Scoring, Reliability & Observability, Cost & Smart Model Routing) using standard industry skill names (never paste private benchmark/table/bot names like `CetraBench`, `S2-Bench100`, `ai.runs`, `ai.model_routes`, or `Sie Joy Bot` into `Skills`). Reserve deep post-training acronyms (`RFT`, `GKD/OPD`, `GRPO`, `MTP`, `GBNF`) strictly for Post-Training/Research JDs.
- Bullets & Summary: keep `Summary` 100% accessible to executives/recruiters; open each bullet with Sentence 1 in plain business/product language (what problem was solved), followed by Sentence 2 with one concrete engineering mechanism and 1-2 headline verified metrics; strictly ONE topic/system per bullet; no raw SQL/CLI fragments or `...` ellipses. Organize `Skills` into cohesive single-discipline rows (~6-9 items each). Fit cleanly within 2 PDF pages.
- Write the resume entirely in {{ lang_name }}. Write `"changes"` in Brazilian Portuguese.

Respond with JSON:
{
    "resume_markdown": "the full improved resume in markdown",
    "changes": ["short description of each change and why"]
}
