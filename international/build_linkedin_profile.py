"""Builds config/linkedin_profile.json — the field-by-field LinkedIn profile (English + Portuguese) that the
CareerOps extension fills into LinkedIn's edit forms. Edit the texts here and run:  python3 international/build_linkedin_profile.py
Fails if any text exceeds LinkedIn's field limits."""
import json
import pathlib

LIMITS = {"headline": 220, "about": 2600, "position_title": 100, "position_description": 2000,
          "project_title": 255, "project_description": 2000}

EN_ABOUT = """I turn complex operational and financial data into models executives make decisions with — and build the production AI systems that run on top of them.

15+ years across enterprise delivery, corporate finance (3 years as CFO of a 200+ employee consultancy), and hands-on AI & data engineering:

• Financial Modeling & Corporate Finance — Lead modeling on a US$100M+ infrastructure project for a Top-50 Brazilian corporate group by revenue (under NDA), built DCF feasibility and tariff models for water and wastewater concessions, priced ~90 tenders a year, and led budgeting, KPIs, BI, and a company-wide Sienge ERP rollout as CFO.
• Production AI & Agentic Systems — Architected CentralOps (an omnichannel retail ERP with WhatsApp/Instagram/Telegram agents acting solely via 16 scoped PostgreSQL MCP tools under signed JWTs) with deterministic post-validators yielding 0 policy violations across 149 held-out cases, an expanding multi-skill operational WhatsApp ERP assistant (UUID v5 idempotency with 0 duplicates across 850 messages on financial writes), and MPB's production Microsoft 365 + n8n + Docling accounts-payable pipeline.
• Custom Evaluation Suites & Cost Control — Replaced manual checks with custom domain-specific benchmarks covering accounting, support, and tool workflows inside live read-only PostgreSQL sandboxes (lifting strict accuracy from 49% to 94%), paired with compact tool payloads (-79% tokens), prefix caching, smart model routing, daily spend caps, and circuit breakers.
• Data Engineering & Statistical Forecasting — Python, SQL, PostgreSQL, Power BI; built a Bayesian hierarchical election-night projection calibrated across three past runoffs (0.28 pp mean error from 5% counted) and a Trading Copilot with TimesFM forecasting; coordinated the World Bank–financed Lagoas do Norte urban program (312,000 residents).

Open to roles across AI Engineering (Applied AI, Enterprise LLM Systems, Forward Deployed Engineer), Data & Analytics, Financial Modeling / FP&A, and Infrastructure Project Finance — remote or open to relocation (São Paulo, Europe, or the US).

Portuguese (native) · English (fluent, C1 — lived and worked in the US) · Spanish (intermediate, B1)"""

PT_ABOUT = """Engenheiro sanitarista e ambiental com quase 18 anos em projetos de infraestrutura e finanças corporativas — de estagiário a diretor financeiro (CFO) — unindo engenharia, modelagem técnico-financeira, dados e IA em produção.

• Engenharia, Saneamento & Infraestrutura — Coordenador geral e responsável técnico do Programa Lagoas do Norte (Banco Mundial, Teresina/PI: esgotamento para 312 mil habitantes, drenagem, biogás e BIM em 1.300 ha) e RT em 46 ARTs para companhias estaduais e rodovias (BR-470/DNIT; Arteris 357 km).
• Modelagem Técnico-Financeira & Finanças Corporativas — Modelagem de engenharia e econômico-financeira (CAPEX/OPEX, fluxo de caixa e viabilidade) de projeto de infraestrutura de US$ 100M+ para grupo Top 50 em faturamento no Brasil (sob NDA), estudos FCD e tarifas de concessões de água e esgoto, e liderança financeira (CFO, equipe de 5 pessoas, orçamento, BI, ERP Sienge e app Power Apps + SQL de apropriação de horas).
• IA Corporativa & Agentes Autônomos em Produção — Implementei o pipeline de contas a pagar com IA da MPB (Microsoft 365 API + n8n + Docling + revisão humana 100% + API Sienge) e desenvolvi o CentralOps (ERP omnichannel com 16 RPCs MCP sob JWT assinado e 0 violações de política em 149 casos) integrado a um assistente operacional multi-habilidades no WhatsApp com escritas financeiras idempotentes via UUID v5.
• Suítes Próprias de Avaliação, Dados & Previsão — Python, SQL, PostgreSQL e Power BI; benchmarks autorais baseados em casos reais de negócio em sandboxes somente-leitura no PostgreSQL (acurácia estrita de 49% para 94%), roteamento inteligente de modelos por custo e modelo bayesiano hierárquico eleitoral (erro médio de 0,28 pp com 5% apurado).

Aberto a oportunidades em Modelagem Técnico-Financeira, Engenharia e Saneamento, Dados & BI e Engenharia de IA Corporativa / FDE (Brasil, São Paulo, remoto ou exterior).

Português (nativo) · Inglês (fluente, C1 — morei e trabalhei nos EUA) · Espanhol (intermediário, B1)"""

POSITIONS = [
    {
        "id": "ai-engineer", "company": "Self-employed / Autônomo", "start": "2026-02", "end": None,
        "location": "Florianópolis, Santa Catarina, Brazil", "employment_type": "Self-employed", "workplace": "Remote",
        "en": {"title": "Applied AI & Data Systems Engineer", "description": """Design, evaluate, and operate production AI agents, data platforms, and statistical forecasting systems end to end on a Docker / Coolify / Traefik platform.

• Omnichannel Retail ERP & Customer Agent (CentralOps): Built a PostgreSQL/Supabase retail ERP (double-entry ledger, inventory, payroll, fiscal/NFC-e, 133 migrations, 2,000+ pgTAP tests, CI/CD) with a customer-facing WhatsApp, Instagram, and Telegram agent acting solely via 16 scoped PostgreSQL MCP RPCs under signed JWTs. Deterministic post-validators replaced rigid grammar decoding, achieving 0 policy violations across 149 held-out cases.
• Operational WhatsApp ERP Assistant: Built an expanding multi-skill operational WhatsApp assistant interacting directly with ERP RPCs across daily workflows, enforcing deterministic UUID v5 idempotency keys on financial writes such as partner reimbursements (0 duplicates across 850 messages).
• Custom Domain Evaluation Suites & Serving Optimization: Authored domain-specific benchmarks built from real accounting, support, and tool-calling cases over live read-only PostgreSQL sandboxes, lifting strict accuracy from 49% to 94% via LoRA/QLoRA/RFT ablations. Paired with compact tool payloads (-79% tokens), prefix caching, per-call token/cost telemetry, smart model routing with daily USD caps, and circuit breakers.
• Unattended Agents & Forecasting: Built a multi-tenant WhatsApp league agent (ordered fallback to deterministic text, 300+ tests), CareerOps (state-machine workflow automation), Trading Copilot (B3, MT5, TimesFM), and a calibrated Bayesian election-night model (0.28 pp error from 5% counted; 56 tests)."""},
        "pt": {"title": "Engenheiro de Dados e Sistemas de IA", "description": """Projeto, avalio e opero em produção sistemas de IA aplicada, agentes autônomos, plataformas de dados e modelagem estatística sobre infraestrutura Docker / Coolify / Traefik.

• ERP Corporativo & Agente de Atendimento (CentralOps): Desenvolvi ERP omnichannel em PostgreSQL/Supabase (partidas dobradas, estoque, folha, fiscal/NFC-e, 133 migrations, 2.000+ testes pgTAP, CI/CD) com agente no WhatsApp, Instagram e Telegram restrito a 16 RPCs MCP sob JWT assinado; validadores determinísticos zeraram violações em 149 casos held-out.
• Assistente Operacional Multi-Habilidades no WhatsApp: Integrei um assistente operacional ao vivo diretamente aos fluxos do ERP via RPC, aplicando chaves UUID v5 em escritas financeiras como reembolsos de sócios (0 duplicidades em 850 mensagens).
• Suítes Próprias de Avaliação & Eficiência de Serving: Criei benchmarks autorais sobre casos reais de contabilidade, suporte e ferramentas em sandboxes somente-leitura no PostgreSQL, elevando a acurácia estrita de 49% para 94% com payloads compactos (-79% tokens), cache de prefixo, telemetria de custo por chamada, roteamento inteligente e circuit breakers.
• Agentes Contínuos & Previsão Estatística: Agente WhatsApp multi-tenant para ligas (300+ testes), CareerOps (automação por máquina de estados), Copiloto de Trades (B3, MT5, TimesFM) e modelo bayesiano eleitoral calibrado (erro médio de 0,28 pp com 5% apurado; 56 testes)."""},
    },
    {
        "id": "consultant", "company": "Self-employed / Autônomo", "start": "2026-02", "end": None,
        "location": "Florianópolis, Santa Catarina, Brazil", "employment_type": "Freelance", "workplace": "Hybrid",
        "en": {"title": "Independent Consultant — Infrastructure Project Finance & Modeling", "description": """• Lead engineering and economic-financial modeling (CAPEX/OPEX, cash flow, and feasibility) for a US$100M+ infrastructure project for a Top-50 Brazilian corporate group by revenue (under NDA).
• General coordination of sanitation engineering projects for large Brazilian corporate groups (under NDA): scope, schedule, multidisciplinary team, and client deliverables."""},
        "pt": {"title": "Consultor Independente — Engenharia de Saneamento e Modelagem Técnico-Financeira", "description": """• Modelagem de engenharia e econômico-financeira (CAPEX/OPEX, fluxo de caixa e viabilidade) de projeto de infraestrutura de US$ 100M+ para grupo empresarial Top 50 em faturamento no Brasil (sob NDA).
• Coordenação geral de projetos de engenharia de saneamento para grandes grupos empresariais brasileiros (sob NDA): escopo, cronograma, equipe multidisciplinar e entregas ao cliente."""},
    },
    {
        "id": "mpb-cfo", "company": "MPB Engenharia", "start": "2023-02", "end": "2026-01",
        "location": "Florianópolis, Santa Catarina, Brazil", "employment_type": "Full-time", "workplace": "On-site",
        "en": {"title": "Finance Director (CFO)", "description": """• Led a 5-person finance team, introduced annual budgeting with monthly variance tracking, and defined operational KPIs and BI management reporting across a 200+ employee consultancy.
• Led the company-wide Sienge ERP rollout and built a Microsoft Teams Power Apps + SQL labor-cost allocation system merged with payroll, giving leadership its first accurate project-level labor margin visibility.
• Built a production AI accounts-payable pipeline: consolidated 3 intake channels via Microsoft 365 API into n8n + Docling (multimodal fallback), restricted LLM classification to active ERP cost centers and accounts, enforced 100% human queue review, posted via Sienge ERP API, and ran a monthly confirmed-example feedback loop."""},
        "pt": {"title": "Diretor Financeiro (CFO)", "description": """• Liderança da equipe financeira (5 pessoas), implantação do orçamento anual com acompanhamento mensal, KPIs operacionais e relatórios gerenciais em BI em consultoria com 200+ colaboradores.
• Condução da implantação do ERP Sienge na empresa inteira e criação de sistema de apontamento de horas em Power Apps (Teams) + SQL integrado à folha, entregando a primeira apuração real de custo de mão de obra por projeto.
• Pipeline de contas a pagar com IA em produção: consolidou 3 canais via API do Microsoft 365 em fluxo n8n + Docling (fallback multimodal), com LLM restrito aos centros de custo ativos do Sienge, fila com 100% de revisão humana, envio via API do ERP e retroalimentação mensal com exemplos confirmados."""},
    },
    {
        "id": "mpb-engineer", "company": "MPB Engenharia", "start": "2011-08", "end": "2023-01",
        "location": "Florianópolis, Santa Catarina, Brazil", "employment_type": "Full-time", "workplace": "On-site",
        "en": {"title": "Senior Engineer — Feasibility Modeling, Proposals & Projects", "description": """• Built DCF feasibility and tariff models for full municipal water and wastewater concessions, and ran the technical-economic analysis of concession processes for four municipalities.
• Prepared the financial proposals for the firm's ~90 tenders a year (QCBS and LCS) and designed a metrics-based pricing method (project type, size, risk) that significantly cut bid-preparation time.
• Managed 5–7 concurrent consulting contracts (~US$4M a year) supporting infrastructure investments of US$20–150M.
• General coordinator and engineer of record for the World Bank–financed Lagoas do Norte Program in Teresina (2014–2019): proposal and integrated design of sewerage for 312,000 residents, 28 km of drainage, water supply, roads, a 1 MW biogas plant and BIM-modeled urban design across ~1,300 ha.
• Engineer of record on 46 registered engagements, including the Mearim river-basin plan (99,000 km², 2.1M people), water systems for state utilities (up to 1,250 L/s), and environmental management of highway programs (BR-470/DNIT; Arteris concession, 357 km).
• Led the firm's 2017 ERP, SharePoint Online migration (in-house staff), Power Platform, ISO 9001, BIM adoption, and multi-office IT availability (200+ staff, Active Directory, 30+ TB file server, redundant links/servers)."""},
        "pt": {"title": "Engenheiro Sênior — Projetos de Saneamento, Modelagem e Propostas", "description": """• Coordenador geral e responsável técnico do Programa Lagoas do Norte em Teresina, financiado pelo Banco Mundial (2014–2019): proposta e projeto integrado de esgotamento sanitário para 312 mil habitantes, 28 km de drenagem, abastecimento, sistema viário, biogás de 1 MW e projeto urbanístico em BIM (~1.300 ha).
• Responsável técnico em 46 ARTs, incluindo o Plano da Bacia do Rio Mearim (99 mil km²) e sistemas de água para companhias estaduais (até 1.250 L/s; Criciúma; litoral do Paraná), além da gestão ambiental rodoviária (BR-470/DNIT; Arteris 357 km).
• Gestão de 5 a 7 contratos simultâneos (~R$ 20 milhões/ano) para empreendimentos de R$ 100 a 800 milhões; análise econômico-financeira (FCD) e modelagem tarifária de concessões em quatro municípios; propostas financeiras das ~90 licitações/ano.
• Condução do ERP (2017), migração para SharePoint Online (equipe interna), ISO 9001, BIM e infraestrutura de TI multiescritório (200+ usuários, Active Directory, 30+ TB, servidores redundantes e 3 links de failover)."""},
    },
    {
        "id": "mpb-intern", "company": "MPB Engenharia", "start": "2008-05", "end": "2011-08",
        "location": "Florianópolis, Santa Catarina, Brazil", "employment_type": "Internship", "workplace": "On-site",
        "en": {"title": "Engineering Intern", "description": "Financial proposals, sewage and wastewater-treatment design, alternatives analysis, cost estimates and technical reports."},
        "pt": {"title": "Estagiário de Engenharia", "description": "Propostas financeiras, projetos de esgoto e de tratamento de esgoto, análise de alternativas, orçamentos e relatórios técnicos."},
    },
    {
        "id": "pf-changs", "company": "P.F. Chang's", "start": "2007-12", "end": "2008-03", "optional": True,
        "location": "Fort Lauderdale, Florida, United States", "employment_type": "Seasonal", "workplace": "On-site",
        "en": {"title": "Back Waiter (J-1 Work & Travel)", "description": "Busser and food runner during a J-1 work-and-travel program in college; found the job on my own and built fluent English."},
        "pt": {"title": "Back Waiter (intercâmbio J-1 Work & Travel)", "description": "Busser e food runner durante intercâmbio de trabalho nas férias da faculdade; consegui o emprego por conta própria e desenvolvi inglês fluente."},
    },
]

PROJECTS = [
    {"id": "centralops", "start": "2026-09", "end": None,
     "en": {"title": "CentralOps — AI-native retail ERP, omnichannel agents & WhatsApp ERP assistant", "description": "Omnichannel retail ERP (WhatsApp, Instagram, Telegram) built in Next.js/TypeScript, async Python, and PostgreSQL/Supabase (133 migrations, 2,000+ pgTAP tests, CI/CD). Customer agents act solely via 16 MCP RPCs under signed JWTs with deterministic post-validators achieving 0 policy violations across 149 held-out cases, paired with an expanding multi-skill operational WhatsApp ERP assistant using UUID v5 idempotency (0 duplicates across 850 messages), per-call token/cost telemetry, and daily USD-capped routing."},
     "pt": {"title": "CentralOps — ERP nativo em IA, agentes omnichannel e assistente operacional no WhatsApp", "description": "ERP omnichannel de varejo (WhatsApp, Instagram, Telegram) em Next.js/TypeScript, Python assíncrono e PostgreSQL/Supabase (133 migrations, 2.000+ testes pgTAP, CI/CD). Agentes operam apenas via 16 RPCs MCP sob JWT assinado com validadores determinísticos zerando violações em 149 casos held-out, integrado a um assistente operacional multi-habilidades no WhatsApp com idempotência UUID v5 (0 duplicidades em 850 mensagens), telemetria de custo por chamada e roteamento com tetos em USD."}},
    {"id": "llm-eval-posttraining", "start": "2026-11", "end": None,
     "en": {"title": "Enterprise LLM Evaluation Suites & Multi-LoRA Serving", "description": "Authored custom domain-specific evaluation benchmarks covering real accounting, customer support, and multi-turn tool-calling cases executed inside live read-only PostgreSQL sandboxes across 16 operational/safety categories with McNemar statistical gating and regression loops. Controlled LoRA/QLoRA/RFT/GKD/DPO/GRPO ablations lifted strict accuracy 49% -> 94%, paired with compact tool payloads (-79% tokens) and prefix KV caching."},
     "pt": {"title": "Suítes Próprias de Avaliação de LLMs & Serving Corporativo", "description": "Benchmarks autorais construídos sobre casos reais de contabilidade, suporte e uso de ferramentas em sandboxes somente-leitura no PostgreSQL em 16 categorias de segurança, com testes de McNemar e ciclos contínuos de regressão. Ablações LoRA/QLoRA/RFT/GKD/DPO/GRPO elevaram acurácia estrita de 49% -> 94%, com payloads compactos (-79% tokens) e cache de prefixo."}},
    {"id": "trading-copilot", "start": "2026-10", "end": None,
     "en": {"title": "Trading Copilot", "description": "Personal trading assistant for the Brazilian market (B3): analyst-signal monitoring, MetaTrader 5 execution with confirmation, auditable broker-note reconciliation (slippage & fees), capital-gains tax, backtesting and TimesFM forecasting."},
     "pt": {"title": "Copiloto de Trades", "description": "Assistente de operações na B3: monitoramento de sinais, envio de ordens ao MetaTrader 5 com confirmação, conciliação auditável de notas de corretagem, cálculo de IR, backtest e previsão com TimesFM."}},
    {"id": "multi-tenant-whatsapp-agent", "start": "2026-09", "end": None,
     "en": {"title": "Multi-Tenant WhatsApp Sports League AI Agent", "description": "Production multi-tenant league agent on WhatsApp (41,000+ scheduled runs): isolated persona, data, secrets and schedule per tenant; 40-query tool, ordered LLM fallback chain ending in deterministic text, cron-driven reports, charts and live alerts; 300+ unit and E2E tests."},
     "pt": {"title": "Agente de IA Multi-Tenant no WhatsApp para Ligas Esportivas", "description": "Agente multi-tenant no WhatsApp (41.000+ execuções agendadas): persona, dados, segredos e agenda isolados por cliente; ferramenta com 40 consultas, cadeia de fallback até resposta determinística, relatórios, gráficos e alertas; mais de 300 testes."}},
    {"id": "election-model", "start": "2026-09", "end": "2026-10",
     "en": {"title": "Election-Night Projection Model (Brazil 2026)", "description": "Real-time projection of Brazil's 2026 presidential runoff from official TSE signed feeds: Bayesian hierarchical model of municipal deviations (national -> regional -> state shrinkage), uncertainty calibrated by replaying 2014, 2018 and 2022 runoffs (0.28 pp mean error from 5% counted; 84% coverage); 56 tests."},
     "pt": {"title": "Modelo de Projeção da Apuração (Eleições 2026)", "description": "Projeção em tempo real do 2º turno presidencial a partir dos feeds assinados do TSE: modelo bayesiano hierárquico calibrado nos pleitos 2014, 2018 e 2022 (erro médio de 0,28 pp com 5% apurado; cobertura de 84%); 56 testes."}},
    {"id": "jaobolao", "start": "2026-06", "end": None,
     "en": {"title": "JãoBolão — sports-pool SaaS", "description": "Web and mobile app (Next.js, React Native/Expo, Supabase, Stripe, RevenueCat) with real-time rankings, subscriptions and a WhatsApp AI bot."},
     "pt": {"title": "JãoBolão — SaaS de bolões esportivos", "description": "App web e mobile (Next.js, React Native/Expo, Supabase, Stripe, RevenueCat) com ranking em tempo real, assinaturas e bot de IA no WhatsApp."}},
    {"id": "careerops", "start": "2026-02", "end": None,
     "en": {"title": "CareerOps — AI career-automation & workflow platform", "description": "FastAPI + React/TypeScript + Chrome extension (MV3). Explicit state-machine automation with crash-safe recovery, 23 ATS portal adapters, Jinja2 prompt skills with multi-provider smart model routing, NDA content guard, WeasyPrint PDFs, and human-in-the-loop gates."},
     "pt": {"title": "CareerOps — plataforma de automação de carreira com IA", "description": "FastAPI + React/TypeScript + extensão Chrome (MV3). Máquina de estados explícita com recuperação segura, 23 adaptadores ATS, skills Jinja2 com roteamento multi-provedor, guarda de NDA, PDFs WeasyPrint e aprovação humana."}},
    {"id": "tender-radar", "start": "2026-02", "end": "2026-03",
     "en": {"title": "Public Tender Radar", "description": "Searches the Brazilian national procurement API (PNCP) across states and classifies tenders against a company profile with Gemini."},
     "pt": {"title": "Radar de Licitações", "description": "Busca na API do Portal Nacional de Contratações Públicas (PNCP) em vários estados e classifica os editais conforme o perfil da empresa com Gemini."}},
]

EDUCATION = [
    {"id": "ufsc", "school": "Universidade Federal de Santa Catarina (UFSC)", "start": "2005", "end": "2011",
     "en": {"degree": "Bachelor of Engineering (B.Eng.)", "field": "Sanitary and Environmental Engineering",
            "description": "Hydraulics, hydrology and water resources; water supply and treatment; urban and industrial wastewater treatment; water-pollution control; environmental impact assessment and management; geoprocessing."},
     "pt": {"degree": "Bacharelado em Engenharia", "field": "Engenharia Sanitária e Ambiental",
            "description": "Hidráulica, hidrologia e recursos hídricos; abastecimento e tratamento de água; tratamento de efluentes urbanos e industriais; controle da poluição hídrica; avaliação de impactos e gestão ambiental; geoprocessamento."}},
    {"id": "fgv", "school": "Fundação Getulio Vargas (FGV)", "start": "2013", "end": "2015",
     "en": {"degree": "MBA (executive postgraduate program)", "field": "Business Management",
            "description": "Strategic management and value creation, finance and decision-making, leadership; business-simulation capstone."},
     "pt": {"degree": "MBA (pós-graduação lato sensu)", "field": "Gestão Empresarial",
            "description": "Gestão estratégica e criação de valor, finanças e tomada de decisão, liderança; jogo de negócios como trabalho final."}},
    {"id": "unip", "school": "Universidade Paulista (UNIP)", "start": "2019", "end": "2021",
     "en": {"degree": "MBA (postgraduate program)", "field": "Building Information Modeling (BIM)",
            "description": "BIM for engineering design: 3D modeling, 4D planning and 5D cost estimating; leading BIM adoption in engineering firms."},
     "pt": {"degree": "MBA (pós-graduação lato sensu)", "field": "Modelagem da Informação da Construção (BIM)",
            "description": "BIM no projeto de engenharia: modelagem 3D, planejamento 4D e orçamento 5D; condução da implantação do BIM em empresas de engenharia."}},
]

LICENSES = [
    {"id": "crea", "issuer": "CREA-SC — Conselho Regional de Engenharia e Agronomia de Santa Catarina", "credential_id": "SC 108928-7",
     "en": {"name": "Registered Engineer — Sanitary and Environmental Engineering (Brazil)"},
     "pt": {"name": "Engenheiro Sanitarista e Ambiental — registro profissional"}},
]

LANGUAGES = [
    {"en": "Portuguese — Native or bilingual proficiency", "pt": "Português — Nível nativo ou bilíngue"},
    {"en": "English — Full professional proficiency (C1; lived and worked in the US)", "pt": "Inglês — Fluência profissional (C1; morei e trabalhei nos EUA)"},
    {"en": "Spanish — Limited working proficiency (B1)", "pt": "Espanhol — Proficiência profissional limitada (B1)"},
]

PROFILE = {
    "en": {
        "headline": "Enterprise AI, Data & Financial Modeling | Production LLM Systems, Forecasting & FP&A | Python · SQL · PostgreSQL | Former CFO · 15+ yrs Infrastructure Finance",
        "about": EN_ABOUT,
    },
    "pt": {
        "headline": "Engenheiro Sanitarista e Ambiental | Modelagem Técnico-Financeira, Dados e IA Corporativa | Infraestrutura, Concessões & ERP | ex-Diretor Financeiro (CFO)",
        "about": PT_ABOUT,
    },
    "positions": POSITIONS,
    "projects": PROJECTS,
    "education": EDUCATION,
    "licenses": LICENSES,
    "languages": LANGUAGES,
    "skills_top": ["Financial Modeling", "Artificial Intelligence (AI)", "Python", "Data Analysis", "PostgreSQL"],
    "skills": [
        "AI Agents", "Autonomous Agents", "LLM Evaluation", "AI Guardrails", "Observability",
        "Enterprise Architecture", "Solutions Architecture", "FP&A", "Fine-Tuning (LoRA / QLoRA)",
        "Data Science", "Forecasting", "Financial Analysis", "Water & Wastewater",
        "Model Context Protocol (MCP)", "Prompt Engineering", "Generative AI", "LLMOps",
        "Human-in-the-loop", "TypeScript", "Next.js", "React", "FastAPI", "Supabase",
        "Docker", "CI/CD", "GitHub Actions", "REST APIs", "Linux", "n8n",
        "Time-Series Forecasting", "Bayesian Statistics", "Discounted Cash Flow (DCF)",
        "Feasibility Studies", "Budgeting", "Power BI", "SQL", "Project Management",
        "Public Procurement", "ERP Implementation", "BIM", "Sanitation Engineering",
    ],
    "remove": [
        {"en": "Delete the old “International Business Operations (J-1 Program)” entry (replaced by the P.F. Chang's entry, or drop both).",
         "pt": "Apague a experiência antiga “International Business Operations (J-1 Program)” (substituída pela do P.F. Chang's, ou apague as duas)."},
        {"en": "Delete the “CTI — Engenheiro” position (MPB work already covered).",
         "pt": "Apague a experiência “CTI — Engenheiro” (o trabalho já está na MPB)."},
        {"en": "Remove “Managing Partner” and any unverified percentages or self-diminishing terms like 'homelab' / 'self-hosted' from the old About and positions.",
         "pt": "Tire “Managing Partner”, percentuais não comprovados e termos como 'homelab' / 'self-hosted' do Sobre e das experiências antigas."},
    ],
}


def check() -> None:
    errors = []
    for lang in ("en", "pt"):
        if len(PROFILE[lang]["headline"]) > LIMITS["headline"]:
            errors.append(f"{lang} headline: {len(PROFILE[lang]['headline'])}")
        if len(PROFILE[lang]["about"]) > LIMITS["about"]:
            errors.append(f"{lang} about: {len(PROFILE[lang]['about'])}")
        for p in POSITIONS:
            if len(p[lang]["title"]) > LIMITS["position_title"]:
                errors.append(f"{lang} {p['id']} title: {len(p[lang]['title'])}")
            if len(p[lang]["description"]) > LIMITS["position_description"]:
                errors.append(f"{lang} {p['id']} description: {len(p[lang]['description'])}")
        for p in PROJECTS:
            if len(p[lang]["description"]) > LIMITS["project_description"]:
                errors.append(f"{lang} {p['id']} project description: {len(p[lang]['description'])}")
    all_skills = PROFILE["skills_top"] + PROFILE["skills"]
    if len(all_skills) != len(set(all_skills)):
        dupes = [s for s in all_skills if all_skills.count(s) > 1]
        errors.append(f"duplicate skills: {sorted(set(dupes))}")
    if errors:
        raise SystemExit("Validation failed:\n  " + "\n  ".join(errors))


if __name__ == "__main__":
    check()
    out = pathlib.Path(__file__).resolve().parent.parent / "config" / "linkedin_profile.json"
    out.write_text(json.dumps(PROFILE, ensure_ascii=False, indent=2), encoding="utf-8")
    for lang in ("en", "pt"):
        print(f"{lang}: headline {len(PROFILE[lang]['headline'])}/220 · about {len(PROFILE[lang]['about'])}/2600 · "
              + " · ".join(f"{p['id']} {len(p[lang]['description'])}" for p in POSITIONS))
    print("wrote", out)
