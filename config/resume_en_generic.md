# PAULO JOSE ARAGAO JR.

**Enterprise AI & LLM Systems Engineer | Financial Modeling & Data | Former CFO**

Florianopolis, Brazil (UTC-3) | Remote & International Relocation
pjaragaojr@gmail.com | +55 00 00000-0000 | [linkedin.com/in/paulojrarj](https://www.linkedin.com/in/paulojrarj) | [github.com/pjaragao](https://github.com/pjaragao)

---

## PROFESSIONAL SUMMARY

Engineer and former CFO with 15+ years delivering enterprise technology, financial modeling, and production systems. Designs and operates end-to-end LLM architectures featuring automated evaluation suites, observability, failure-recovery mechanisms, deterministic guardrails, and Multi-LoRA post-training (raising domain strict accuracy from 49% -> 94% on frozen held-out benchmarks with 0% policy violations). Combines enterprise change management -- company-wide ERP rollouts, Microsoft 365 AI accounts-payable automation, and World Bank-financed infrastructure programs -- with hands-on Python, SQL, PostgreSQL, and C++ inference systems.

---

## TECHNICAL SKILLS

- **AI & LLM Systems:** LLM Post-Training (16-bit LoRA, QLoRA, Verifier-Gated RFT, GKD/OPD, DPO, GRPO/RLVR), Dataset Curation & 8-gram Decontamination, Frozen Eval Suites & McNemar Statistical Gating, Multi-LoRA Serving, Prefix KV Caching, Speculative Decoding (MTP), Layer-Looping (`llama.cpp`), Deterministic Guardrails & Post-Validators, MCP Servers, RAG, Multi-Provider Routing, TimesFM, n8n
- **Data, Modeling & Engineering:** Python (FastAPI, Flask, Pandas, NumPy), SQL, PostgreSQL (PL/pgSQL, pgTAP, RLS, PGMQ), TypeScript (Next.js, React), Docker, CI/CD, Bayesian Hierarchical Modeling & Backtesting, DCF Feasibility & Tariff Modeling, FP&A, Power BI, Excel
- **Leadership & Enterprise:** Finance Team Leadership, Sienge ERP, Microsoft 365 API, Power Apps, High-Availability IT Infrastructure, Project & Contract Management (US$20-150M investments)

---

## PROFESSIONAL EXPERIENCE

### Applied AI & LLM Systems Engineer - Independent Practice
**Florianopolis, Brazil (Remote)** | Feb 2026 - Present

- **LLM Post-Training & Statistical Eval Pipeline:** Benchmarked QLoRA, 16-bit LoRA, SFT, DPO, GKD, verifier-gated RFT (`26B-A4B MoE` + `31B` teachers), and custom RLVR/GRPO on decontaminated frozen benchmarks (`S2-Bench100`, `S2-Dev220`, `CetraBench` on live `BEGIN READ ONLY` PostgreSQL transactions), improving strict accuracy from 49% -> 90% (4-bit) and 57% -> 94% (8-bit/FP16) with 100/100 schema validity (`p = 7e-8`).
- **Multi-LoRA Serving, Prefix Caching & Deterministic Guardrails:** Served 5 domain LoRA adapters with fixed slot affinity (`--no-kv-unified`), Prefix KV Caching (~89s -> 1.3s warm latency), Compact DTOs (-79% tokens; p50 latency 56.3s -> 29.0s), CI/CD-gated MTP speculative decoding (92.6% acceptance on JSON), and post-generation deterministic validators replacing brittle GBNF (0 policy violations across 149 held-out tool-calling cases), protected by circuit breakers and watchdogs.
- **CentralOps ERP & Bayesian Forecasting:** Built an omnichannel PostgreSQL/Supabase ERP (double-entry ledger, fiscal/NFC-e, 2,000+ pgTAP tests, CI/CD) where agents act exclusively via 16 MCP RPCs under signed short-lived JWTs and `ai.runs` cost/latency telemetry; shipped a calibrated Bayesian election-night model (0.28 pp error from 5% counted; 84% interval coverage; 56 tests).

### Independent Consultant - Infrastructure Project Finance & Modeling
**Florianopolis, Brazil** | Feb 2026 - Present

- Advise large Brazilian corporate groups (under NDA) on infrastructure engineering coordination and CAPEX/OPEX financial feasibility modeling (concurrent with AI engineering practice).

### MPB Engineering - Florianopolis, Brazil
**Infrastructure engineering consultancy (200+ employees)** | May 2008 - Jan 2026

**Finance Director (CFO)** | Feb 2023 - Jan 2026
- Built a production AI accounts-payable pipeline (Microsoft 365 API intake -> n8n + Docling with multimodal fallback -> LLM constrained to active ERP cost centers -> 100% human queue review -> Sienge ERP API posting + monthly confirmed-example feedback).
- Led a 5-person finance team, annual budgeting, BI reporting, company-wide Sienge ERP rollout, and a Teams Power Apps + SQL timesheet allocation system.

**Senior Engineer - Feasibility Modeling, Proposals & Projects** | Aug 2011 - Jan 2023
- Coordinated the World Bank-financed Lagoas do Norte Program (Feb 2014 - Jul 2019; 312,000 residents, 28 km drainage, 1 MW biogas, BIM across 1,300 ha) and managed 5-7 concurrent contracts (~US$4M/yr supporting US$20-150M investments).
- Built DCF feasibility and tariff models for water/wastewater concessions, priced ~90 tenders/yr (QCBS/LCS), and led the 2017 ERP, ISO 9001, BIM, and multi-office HA IT infrastructure operations.

**Engineering Intern** | May 2008 - Aug 2011

---

## EDUCATION

- **MBA in Building Information Modeling (BIM)** - Universidade Paulista (UNIP) | Jan 2019 - Dec 2021
- **MBA in Business Management** - Fundacao Getulio Vargas (FGV) | Jan 2013 - Nov 2015
- **B.Eng., Sanitary and Environmental Engineering** - Federal University of Santa Catarina (UFSC) | Jan 2005 - Aug 2011

## LANGUAGES

Portuguese (native) | English (fluent, C1 - lived and worked in the US) | Spanish (intermediate, B1)
