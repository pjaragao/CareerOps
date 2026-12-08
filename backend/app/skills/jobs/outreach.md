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

Outreach Craft Rules:
- Lead with relevance, not flattery ("I saw your posting..."). Name a specific technical or business challenge from `Job Description` and anchor it with ONE concrete production credential from the candidate's real history (e.g., building `CetraBench`/`S2-Bench100` eval gates, deterministic policy guardrails + failure-recovery loops in production AI agents, Enterprise Microsoft 365 + Sienge ERP automation, or World Bank infrastructure modeling).
- Keep it respectful, low-friction, and peer-level with a single clear CTA. No clichés ("passionate rockstar", "extensive experience"), no vanity metrics ("team of one", "homelab", "95k lines").

{{ writing_style("message") }}

{{ line_of_thought(job_title ~ " " ~ company ~ " " ~ job_description[:1500]) }}

Return ONLY the message text.
