# PAULO JOSE ARAGAO JUNIOR

**Engenheiro Sanitarista e Ambiental | Modelagem Tecnico-Financeira, Dados e IA Corporativa | ex-CFO**

Florianopolis/SC | pjaragaojr@gmail.com | (00) 00000-0000 | [linkedin.com/in/paulojrarj](https://www.linkedin.com/in/paulojrarj) | [github.com/pjaragao](https://github.com/pjaragao)
CREA-SC 108928-7

---

## RESUMO PROFISSIONAL

Engenheiro sanitarista e ambiental com quase 18 anos em saneamento, infraestrutura e financas corporativas (de estagiario a diretor financeiro) e especialista em sistemas corporativos de Dados e IA em producao. Coordenador geral do Programa Lagoas do Norte (Banco Mundial) e responsavel tecnico em 46 ARTs de agua, esgoto, drenagem e gestao ambiental, aliando modelagem de concessoes (FCD/tarifas) a engenharia de software e pos-treinamento de LLMs com suites de avaliacao automatizadas, observabilidade, recuperacao de falhas e guardrails deterministicos (acuracia estrita de 49% -> 94% e 0% de violacoes de politica em agentes).

---

## COMPETENCIAS

- **Engenharia & Infraestrutura:** abastecimento de agua, esgotamento sanitario, drenagem urbana, planos de saneamento, licenciamento ambiental, BIM, coordenacao multidisciplinar, licitacoes (tecnica e preco), ISO 9001
- **Modelagem & Financas:** viabilidade economico-financeira (FCD), modelagem tarifaria, concessoes e PPPs, CAPEX/OPEX, orcamento, KPIs, contabilidade de custos, precificacao de propostas, Power BI, Excel
- **IA Corporativa & LLMs:** pos-treinamento (LoRA 16-bit, QLoRA, RFT com verificador, GKD/OPD, DPO, GRPO/RLVR), curadoria e descontaminacao de datasets (8-gram), avaliacoes congeladas e testes estatisticos (McNemar), Multi-LoRA, Prefix KV Caching, MTP/especulacao, guardrails deterministicos, servidores MCP, RAG, roteamento multi-provedor, n8n
- **Dados, Software & TI:** Python (FastAPI, Flask, Pandas, NumPy), SQL, PostgreSQL (PL/pgSQL, pgTAP, RLS, PGMQ), TypeScript (Next.js, React), Docker, CI/CD, previsao bayesiana e TimesFM, Sienge ERP, Microsoft 365 API, Power Apps, Active Directory, alta disponibilidade

---

## EXPERIENCIA PROFISSIONAL

### Engenheiro de Sistemas de IA, LLMs e Dados - Pratica Independente
**Florianopolis/SC (Remoto)** | fev 2026 - atual

- **Pos-Treinamento de LLMs & Suites de Avaliacao (CentralOps / Plataforma IA):** Conduziu experimentos controlados com QLoRA, LoRA 16-bit (`r=8/16/32`), SFT, DPO, GKD, RFT (professores `26B-A4B MoE` e `31B`) e RLVR/GRPO sobre benchmarks congelados e descontaminados (`S2-Bench100`, `S2-Dev220`, `CetraBench` contra transacoes reais `BEGIN READ ONLY` no PostgreSQL), elevando a acuracia estrita de 49% -> 90% (4-bit) e 57% -> 94% (8-bit/FP16) com 100/100 em schema (`p = 7e-8`), superando o professor 26B-A4B (82/100).
- **Serving Multi-LoRA, Prefix Caching & MTP:** Operou 5 adaptadores LoRA por dominio com afinidade fixa de slot KV (`--no-kv-unified`), Prefix KV Caching pre-aquecido (latencia quente ~89s -> 1,3s; historico 25k tokens 47s -> 0,6-1,3s) e DTOs compactos (-79% tokens; latencia p50 reduzida pela metade 56,3s -> 29,0s); validou MTP especulativo em CI/CD (92,6% de aceitacao em JSON vs 52-59% em tool calls curtos).
- **Guardrails Deterministicos & Recuperacao de Falhas:** Demonstrou que decodificacao GBNF estrita derrubou a acuracia em 21-40 pts; substituiu por `json_object` + `tool_choice: required` + validadores pos-geracao (0 violacoes em 149 casos `CetraBench`), circuit breakers, observabilidade por chamada (`ai.runs`), patches em C++/OpenCL (`llama.cpp`) e pesquisa empirica em loop de camadas.
- **CentralOps ERP & Modelo Bayesiano:** Desenvolveu ERP omnichannel em PostgreSQL/Supabase (partidas dobradas, estoque, folha, fiscal/NFC-e, 133 migrations, 2.000+ testes pgTAP, CI/CD) com agente via 16 RPCs MCP sob JWT assinado, alem de modelo bayesiano hierarquico de apuracao eleitoral calibrado em 3 pleitos (erro medio 0,28 pp a partir de 5% apurado; 56 testes).

### Consultor Independente - Engenharia de Saneamento e Modelagem Tecnico-Financeira
**Florianopolis/SC** | fev 2026 - atual

- Consultoria a grandes grupos empresariais (sob NDA) em coordenacao de projetos de saneamento e modelagem tecnico-financeira de infraestrutura (CAPEX/OPEX, fluxo de caixa e viabilidade), em paralelo a pratica de dados e IA.

### MPB Engenharia - Florianopolis/SC
**Consultoria de engenharia em saneamento, drenagem e infraestrutura (200+ colaboradores)** | mai 2008 - jan 2026

**Diretor Financeiro (CFO)** | fev 2023 - jan 2026
- **Contas a Pagar com IA em Producao:** Centralizou 3 canais de entrada via API do Microsoft 365 em fluxo n8n + Docling (fallback multimodal), com LLM restrito aos centros de custo e contas ativos do ERP, fila com 100% de revisao humana, integracao via API Sienge e retroalimentacao mensal de exemplos confirmados.
- **ERP Sienge, Apontamento SQL & Controladoria:** Liderou equipe financeira de 5 pessoas, implantacao do orcamento anual com acompanhamento mensal, KPIs e BI, migracao do ERP Sienge na empresa inteira e app de horas em Power Apps + SQL para apuracao de custo real de mao de obra por projeto.

**Engenheiro Senior - Projetos de Saneamento, Modelagem e Propostas** | ago 2011 - jan 2023
- Coordenador geral e responsavel tecnico do Programa Lagoas do Norte em Teresina/PI, financiado pelo Banco Mundial (fev 2014 - jul 2019): esgotamento para 312 mil habitantes, 28 km de drenagem, usina de biogas de 1 MW e BIM em 1.300 ha; responsavel tecnico em 46 ARTs (Bacia do Mearim 99 mil km2, CASAN 1.252 L/s, Sanepar, BR-470/DNIT, Arteris 357 km).
- Gerenciou 5-7 contratos simultaneos (~R$ 20M/ano) para empreendimentos de R$ 100-800M, conduziu estudos de viabilidade (FCD) e modelagem tarifaria de concessoes, criou metodologia de precificacao para ~90 licitacoes/ano e liderou ERP (2017), ISO 9001 e BIM.

**Lideranca da Infraestrutura de TI** | jan 2016 - jan 2026
- Respondeu pela infraestrutura multiescritorio (200+ usuarios): Active Directory, file server +30 TB, Microsoft 365, migracao SharePoint Online (2018), VPN, servidores redundantes, nobreak e 3 links de internet com failover.

**Estagiario de Engenharia** | mai 2008 - ago 2011

---

## FORMACAO

- **MBA em Modelagem da Informacao da Construcao (BIM)** - Universidade Paulista (UNIP) | jan 2019 - dez 2021
- **MBA em Gestao Empresarial** - Fundacao Getulio Vargas (FGV) | jan 2013 - nov 2015
- **Engenharia Sanitaria e Ambiental** - Universidade Federal de Santa Catarina (UFSC) | jan 2005 - ago 2011

## IDIOMAS

Portugues (nativo) | Ingles (fluente, C1 - morou e trabalhou nos EUA) | Espanhol (intermediario, B1)
