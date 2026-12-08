# PAULO JOSE ARAGAO JR.

**Enterprise AI & LLM Systems Engineer | Financial Modeling & Data | Former CFO**

Florianopolis, Brazil (UTC-3) | Remote & International Relocation
pjaragaojr@gmail.com | +55 00 00000-0000 | [linkedin.com/in/paulojrarj](https://www.linkedin.com/in/paulojrarj) | [github.com/pjaragao](https://github.com/pjaragao)

---

## PROFESSIONAL SUMMARY

Engineer and former CFO with 15+ years delivering enterprise technology, financial modeling, and production systems. Operates end-to-end LLM platforms featuring automated evaluation suites, observability, failure-recovery mechanisms, deterministic guardrails, and Multi-LoRA post-training (lifting domain strict accuracy from 49% -> 94% on frozen benchmarks and achieving 0% policy violations on multi-turn tool calling). Combines deep enterprise execution -- company-wide ERP rollouts, Microsoft 365 AI accounts-payable automation, and World Bank-financed infrastructure programs -- with hands-on Python, SQL, PostgreSQL, and C++ inference engineering.

---

## TECHNICAL SKILLS

- **AI & LLM Systems:** LLM Post-Training (16-bit LoRA, QLoRA, Verifier-Gated RFT, GKD/OPD, DPO, GRPO/RLVR), Dataset Curation & 8-gram Decontamination, Frozen Eval Harnesses & Statistical Gating (McNemar), Multi-LoRA Domain Serving, Prefix KV Caching, Speculative Decoding (MTP, n-gram), Quantization (Q4_0, Q8_0, QAT, imatrix), Layer-Looping R&D (`llama.cpp`), Deterministic Guardrails & Post-Validators, Prompt-Injection Defense, Model Context Protocol (MCP), RAG, Multi-Provider Routing, TimesFM, n8n
- **Data, Modeling & Engineering:** Python (FastAPI, Flask, Pandas, NumPy), SQL, PostgreSQL (PL/pgSQL, pgTAP, RLS, PGMQ), TypeScript (Next.js, React), Redis, Playwright, Bayesian Hierarchical Modeling & Backtesting, DCF Feasibility & Tariff Modeling, FP&A, Power BI, Excel
- **Platform & Enterprise Delivery:** Docker, Docker Compose, GitHub Actions CI/CD, GitOps (Coolify, Nginx TLS 1.3), Tailscale, Circuit Breakers & Watchdogs, Sienge ERP, Microsoft 365 API, Power Apps, Active Directory, High Availability

---

## PROFESSIONAL EXPERIENCE

### Applied AI & LLM Systems Engineer - Independent Practice
**Florianopolis, Brazil (Remote)** | Feb 2026 - Present

- **LLM Post-Training & Statistical Eval Pipeline:** Ran controlled ablations across QLoRA, 16-bit LoRA (`r=8/16/32`), SFT, DPO, GKD, RFT (`26B-A4B MoE` + `31B` teachers), and custom fp16 RLVR/GRPO on frozen decontaminated suites (`S2-Bench100`, `S2-Dev220`, `CetraBench` over live `BEGIN READ ONLY` PostgreSQL transactions), raising strict accuracy from 49% -> 90% (4-bit) and 57% -> 94% (8-bit/FP16) with 100/100 schema validity (`p = 7e-8`), outperforming the 26B-A4B teacher (82/100).
- **Multi-LoRA Serving, Prefix Caching & MTP Gating:** Operated 5 domain LoRA adapters with fixed slot KV affinity (`--no-kv-unified`), pre-warmed Prefix KV Caching (warm turn latency ~89s -> 1.3s; 25k-token follow-ups 47s -> 0.6-1.3s), and Compact DTO schemas (-79% tool tokens; halving multi-turn p50 latency 56.3s -> 29.0s); gated MTP speculative decoding via CI/CD A/B benchmarks (92.6% acceptance on JSON vs 52-59% on short tool calls).
- **Deterministic Guardrails & Failure Recovery:** Proved strict GBNF/JSON-schema decoding dropped domain accuracy by 21-40 pts; replaced it with `json_object` + `tool_choice: required` + post-generation validators (`UNGROUNDED_PRICE`, `STOCK_CONTRADICTION`, PII redaction) achieving 0 policy violations across 149 held-out tool-calling cases (`61/61` dev, `88/88` test), backed by concurrency semaphores, circuit breakers, and C++/OpenCL kernel fixes (`llama.cpp` layer-looping & GPU op patches).
- **CentralOps Enterprise ERP & MCP Agents:** Built PostgreSQL/Supabase omnichannel ERP (double-entry ledger, inventory, payroll, fiscal/NFC-e, 133 migrations, 2,000+ pgTAP tests, CI/CD) where LLM agents act solely via 16 MCP database RPCs under signed short-lived JWTs, per-call token/cost observability (`ai.runs`), and human takeover gates.
- **Bayesian Forecasting & Production AI Automation:** Built a hierarchical Bayesian election-night projection model calibrated across 2014/2018/2022 runoffs (0.28 pp mean error from 5% counted; 84% interval coverage; 0 false >=95% calls; 56 tests), plus production multi-agent workflows (CareerOps, Trading Copilot, multi-tenant WhatsApp orchestration with 300+ tests).

### Independent Consultant - Infrastructure Project Finance & Modeling
**Florianopolis, Brazil** | Feb 2026 - Present

- Advise large Brazilian corporate groups (under NDA) on infrastructure engineering coordination and CAPEX/OPEX/cash-flow financial feasibility modeling (held concurrently with AI engineering practice).

### MPB Engineering - Florianopolis, Brazil
**Infrastructure engineering consultancy (200+ employees; municipalities, utilities, federal agencies)** | May 2008 - Jan 2026

**Finance Director (CFO)** | Feb 2023 - Jan 2026
- **Enterprise AI Accounts-Payable Pipeline:** Consolidated 3 intake channels via Microsoft 365 API into an n8n + Docling pipeline (multimodal fallback) where an LLM classifies strictly against active ERP cost centers and accounts, with 100% human queue review, Sienge ERP API posting, and monthly confirmed-example prompt feedback.
- **Company-Wide ERP, SQL Timesheet & FP&A:** Led a 5-person finance team, annual budgeting with variance tracking, BI management reporting, company-wide Sienge ERP rollout, and a Teams Power Apps + SQL labor-costing system delivering the firm's first project-level labor margin visibility.

**Senior Engineer - Feasibility Modeling, Proposals & Projects** | Aug 2011 - Jan 2023
- Coordinated the World Bank-financed Lagoas do Norte Program (Feb 2014 - Jul 2019; 312,000 residents, 28 km drainage, 1 MW biogas, BIM across 1,300 ha) and served as engineer of record on 46 engagements while managing 5-7 concurrent contracts (~US$4M/yr supporting US$20-150M investments).
- Built DCF feasibility and tariff models for water/wastewater concessions, designed metrics-based pricing for ~90 tenders/yr (QCBS/LCS), and led the 2017 ERP, ISO 9001, and BIM implementations.

**IT Infrastructure Lead** | Jan 2016 - Jan 2026
- Owned multi-office IT operations (200+ staff): Active Directory, 30+ TB file server, Microsoft 365 administration, SharePoint Online migration (2018), VPN, redundant parallel servers, UPS, and triple-link internet failover.

**Engineering Intern** | May 2008 - Aug 2011

---

## EDUCATION

- **MBA in Building Information Modeling (BIM)** - Universidade Paulista (UNIP) | Jan 2019 - Dec 2021
- **MBA in Business Management** - Fundacao Getulio Vargas (FGV) | Jan 2013 - Nov 2015
- **B.Eng., Sanitary and Environmental Engineering** - Federal University of Santa Catarina (UFSC) | Jan 2005 - Aug 2011

## LANGUAGES

Portuguese (native) | English (fluent, C1 - lived and worked in the US) | Spanish (intermediate, B1)
