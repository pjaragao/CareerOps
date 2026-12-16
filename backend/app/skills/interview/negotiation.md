Generate a concise, practical salary anchoring and offer negotiation brief for {{ job_title }} at {{ company }}.

{% include 'common/critical_rules.md' %}
{% include 'common/language_rules.md' %}
{% include 'common/output_format.md' %}

Target Role: {{ job_title }} at {{ company }}
Target Floor Compensation (if provided): {{ floor_comp | default("Not provided — use JD range") }}
Offer Details (if provided): {{ offer_details | default("Early process — pre-offer") }}
Job Description:
{{ job_description[:4000] }}

Negotiation Playbook Rules (Senior+ Calibration):
1. **Early Salary Anchor (+20% rule)**:
   - Never dodge when asked early, and never hand over the floor number naked.
   - Anchor at `floor * 1.20` using the exact on-the-record framing: `"We can begin conversations starting at [ANCHOR]."`
   - If told it is out of range, drop **once and only once** to the true floor with the exact same phrase: `"We can begin conversations starting at [FLOOR]."` ("starting at" marks it as a minimum on the record, not an ask).
2. **4-Dimension Offer Scorecard**:
   - Evaluate the offer independently across **Product** (problem pulls you), **Scope** (matches Senior+ level with room to grow), **Ownership** (outcomes vs. tickets), and **Salary** (market/level fit).
   - Provide the recommended move (Accept / Counter once warmly / Buy time if another process is active / Decline) and exact words to send.
3. **Pre-Signature Contract Checklist**:
   - Remind to separate **Offer vs. Contract** (review the legal contract calmly for 1-2 weeks), inspect **Hours & Dedication / Exclusivity** clauses, and review **NDA vs. Non-Compete (NCA)** clauses carefully under local jurisdiction.

Return JSON:
{
    "anchor_script": "exact early-conversation anchor phrase (+20%) and one-time fallback floor phrase",
    "offer_scorecard": {
        "product": "assessment",
        "scope": "assessment",
        "ownership": "assessment",
        "salary": "assessment"
    },
    "recommended_move": "concise strategic recommendation",
    "reply_draft": "ready-to-send concise message",
    "contract_checklist": ["item 1", "item 2", "item 3"]
}
