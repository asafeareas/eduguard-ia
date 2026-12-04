# EduGuard-IA

Módulo de **Academic Analytics** do EduGuard: transforma dados acadêmicos em
**alertas antecipados de risco de evasão** estudantil. Projeto Python independente,
que futuramente disponibilizará previsões ao aplicativo mobile EduGuard (Flutter)
por meio de uma API REST.

## Objetivo

Classificação supervisionada (`EVADIU = 1`, `NÃO EVADIU = 0`) que, **nas primeiras
semanas do semestre**, entregue:

1. probabilidade estimada de evasão;
2. classificação de risco (baixo, moderado, alto);
3. principais fatores associados ao risco;
4. informações de apoio à equipe pedagógica.

O modelo só pode aprender com informações que **existiriam no momento da previsão**
— controle de vazamento temporal é requisito, não detalhe.

## Situação atual

**Fase 01 — inicialização e pesquisa de dados** (na `main`)
- ✅ Estrutura do repositório, `.gitignore`, ambiente virtual
- ✅ Pesquisa e avaliação de fontes brasileiras e internacionais
- ✅ Download e inspeção preliminar dos datasets UCI 697 e OULAD
- ⏸️ UFRN aguardando autorização de download

**Fase 02 — exploração de dados e viabilidade temporal** (branch `feat/data-exploration`)
- ✅ EDA de OULAD e UCI 697, com 17 gráficos e 3 notebooks executados
- ✅ Agregação *as-of* por corte temporal (semanas 2/4/6), testada contra vazamento
- ✅ Auditoria de vazamento e lista preliminar de features candidatas

**Fase 03 — engenharia de features e conjuntos de modelagem** (branch `feat/feature-engineering`)
- ✅ Conjuntos OULAD por corte: semana 2 (33 features), 4 (49) e 6 (51), com target principal
  (cancelamento do módulo) e secundário (resultado adverso)
- ✅ Conjunto UCI de ingresso (18 features; Enrolled excluído)
- ✅ Manifestos com hashes, testes de invariância temporal e de vazamento

**Fase 04 — treinamento e avaliação** (branch `feat/model-training`)
- ✅ 13 experimentos independentes: OULAD S2/S4/S6 × 2 targets + UCI ingresso, com baselines,
  regressão logística e gradient boosting; divisão 2013 → 2014 sem estudantes recorrentes
- ✅ Semana 4 (cancelamento de módulo): regressão logística PR-AUC **0,306** [0,291–0,324] contra
  prevalência 0,181 (ROC-AUC 0,668); supera todos os baselines; calibração adequada (ECE 0,02)
- ✅ Auditoria de equidade (gênero, deficiência, IMD, idade) e faixas de risco **preliminares**
- ⚠️ Desempenho modesto; prevê cancelamento de **módulo** (não evasão institucional); resultados
  experimentais, não prontos para uso institucional
- ⛔ Nenhuma API, integração ou previsão operacional (por definição das fases)

**Fase 05 — validação externa e adequação ao contexto brasileiro** (branch `feat/brazilian-validation`)
- ✅ Divisão por estudante verificada: sem inconsistência nem vazamento (somas de registros e de estudantes fecham)
- ✅ Q17: modelo principal **v2** sem `adm_imd_band` (S4: PR-AUC 0,304 × 0,306, diferença não
  significativa); disparidade de falsos positivos por privação eliminada
- ✅ Q18: subestimação do risco de estudantes com deficiência confirmada (−4,9 p.p. [−7,2; −2,7])
  e documentada, com acompanhamento humano independente do score
- ✅ Q19: metodologia de thresholds por capacidade, custo e benefício líquido (thresholds atuais = referência experimental)
- ✅ Q20: protocolo, contrato de dados e ferramentas de validação brasileira prontos;
  **validação empírica brasileira PENDENTE** (autorização da UFRN não concedida; nenhum dado acessado)
- ⚠️ Transferência direta do modelo OULAD para os dados brasileiros conhecidos é **inviável**
  (só 1 de 46 preditores tem equivalência direta)

**Fase 06 — painel de demonstração** (branch `feat/dashboard`)
- ✅ Painel Streamlit que **é a própria apresentação**: 12 slides interativos para ~15 min
  (problema, dados, vazamento, modelo, resultados, ética/Brasil e demonstração ao vivo), cada um com
  mensagem-chave e glossário, mais um Apêndice com 10 slides detalhados para as perguntas
- ✅ Modelo principal v2 (semana 4) exportado como JSON simples, sem pickle, e verificado:
  reproduz exatamente as previsões da Fase 05
- ✅ Explicação por fator conceitual (os indicadores são correlacionados) e ações sugeridas
- ✅ Roda a partir de um clone limpo, sem baixar o OULAD. Detalhes em [docs/DASHBOARD.md](docs/DASHBOARD.md)

## Entrega do Bloco 3 (Mineração de Dados)

Em [`entrega_bloco3/`](entrega_bloco3/):

- `EduGuard_IA_Slides_Pitch_Bloco3.pdf`: pitch comercial e demonstração (13 slides)
- `EduGuard_IA_Documentacao_Tecnica_Bloco3.pdf`: arquitetura, resultados, reprodução, testes e referências
- fontes HTML dos dois PDFs, capturas do painel (`img/`) e `tools/cdp_shot.py`, que gera as capturas e os PDFs com o Edge
- a documentação segue a ABNT (NBR 14724, 6023, 6024, 6027, 6028 e 10520); o PDF, com sumário paginado,
  é gerado por `python entrega_bloco3/tools/build_abnt.py` (requer `pip install pypdfium2`)

Análise de overfitting (treino × validação × calibração × teste) feita para este bloco:

```bash
python -m src.evaluation.overfitting    # reports/bloco3/overfitting.json + lr_complexity_week04.png
```

## Painel (demonstração)

```powershell
.\.venv\Scripts\Activate.ps1
streamlit run streamlit_app.py      # abre http://localhost:8501
```

## Tecnologias previstas

| Etapa | Tecnologia |
|---|---|
| Linguagem | Python 3.12 |
| Dados | pandas (atual); formato colunar a avaliar |
| Visualização / notebooks | matplotlib, seaborn, Jupyter (nbformat/nbconvert) |
| Armazenamento processado | Parquet (pyarrow) |
| Modelagem | scikit-learn (regressão logística, HistGradientBoosting), joblib |
| Testes | pytest |
| Modelagem | a definir com justificativa na fase de modelagem |
| Painel de demonstração | Streamlit + Altair (Fase 06) |
| API | provavelmente FastAPI (a decidir) |
| Cliente | App EduGuard em Flutter (repositório separado) |

## Estrutura

```
eduguard-ia/
├── data/
│   ├── raw/            # originais imutáveis (não versionados) + manifestos *.source.json
│   ├── interim/        # intermediários (não versionados): cliques semanais, snapshots por corte
│   ├── processed/      # conjuntos de modelagem (Parquet não versionado; manifestos versionados)
│   └── external/       # dados de contexto (ex.: indicadores INEP)
├── app/                # painel-apresentação (Fase 06): slides.py (ordem e layout), common.py, views/ (1 slide por arquivo)
├── docs/               # documentação do projeto
├── notebooks/          # 01 OULAD EDA · 02 UCI EDA · 03 viabilidade temporal e vazamento
├── reports/modeling/   # resultados da Fase 04 / v1 (JSON/CSV/PNG versionados; joblib/parquet não)
├── reports/modeling_v2/ # resultados da Fase 05 / v2 (sem IMD)
├── reports/phase05/    # integridade da divisão, v1×v2, auditoria de deficiência, thresholds
├── reports/dashboard/  # artefatos do painel (modelo JSON, coorte pontuada, resumo); versionados
├── research/
│   ├── figures/        # gráficos da Fase 02
│   └── inspection/     # perfis e resultados agregados (JSON/CSV)
├── src/
│   ├── analysis/       # EDA, auditoria de vazamento, gráficos, pipeline da Fase 02
│   ├── modeling/       # divisão, pré-processamento, baselines, treino, avaliação, calibração, equidade, UCI, thresholds
│   ├── validation/     # correspondência OULAD→Brasil, contrato de dados, avaliação externa (Fase 05)
│   ├── dashboard/      # exportação do modelo para o painel, modelo linear em numpy, rótulos (Fase 06)
│   ├── data/           # registry, download, loaders, qualidade, inspeção
│   ├── preprocessing/
│   ├── feature_engineering/  # catálogo de features, construção dos conjuntos por corte (OULAD) e ingresso (UCI)
│   ├── models/
│   ├── evaluation/
│   └── prediction/
├── tests/
├── streamlit_app.py    # ponto de entrada do painel
├── requirements.txt
└── README.md
```

## Fontes de dados

Resumo — detalhes em [docs/DATASET_RESEARCH.md](docs/DATASET_RESEARCH.md) e
[docs/DATA_SOURCES.md](docs/DATA_SOURCES.md).

| Fonte | Compatibilidade | Status |
|---|---|---|
| OULAD — Open University (CC BY 4.0) | Alta | **baixado** |
| UFRN Dados Abertos (situações + matrículas em componentes) | Alta (condicionada) | aguardando autorização |
| UCI 697 — Predict Students' Dropout (CC BY 4.0) | Parcial | **baixado** |
| INEP — Censo da Educação Superior / Indicadores de Fluxo | Baixa (agregado) | não baixado |

## Configuração do ambiente

Windows (PowerShell):

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Linux/macOS:

```bash
python3.12 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
```

Obter os dados e verificar:

```bash
python -m src.data.download uci_dropout_697
python -m src.data.inspect_dataset data/raw/uci_dropout_697/extracted/data.csv --sep ";" --target Target --out research/inspection/uci_dropout_697_profile.json
python -m src.data.download oulad_349 --approved   # ~47 MB de download, ~511 MB em disco
python -m src.data.inspect_oulad
python -m pytest -q
```

Fase 02 (análise exploratória, ~1 min):

```bash
python -m src.analysis.run_phase02        # JSON/CSV em research/inspection, PNG em research/figures
python -m src.analysis.build_notebooks    # gera e executa os notebooks
```

Fase 03 (conjuntos de modelagem, ~20 s):

```bash
python -m src.feature_engineering.build_datasets   # data/processed/** + manifestos
```

Fase 04 (experimentos, ~15 min):

```bash
python -m src.modeling.run_phase04    # reports/modeling/** (métricas, figuras; modelos não versionados)
```

Fase 05 (~15 min):

```bash
python -m src.modeling.run_phase05    # reports/modeling_v2/** e reports/phase05/**
```

Fase 06 (artefatos do painel, ~15 s; requer a Fase 05 executada localmente):

```bash
python -m src.dashboard.export        # reports/dashboard/{model.json,cohort.parquet,summary.json}
```

## Documentação

- [docs/DATASET_RESEARCH.md](docs/DATASET_RESEARCH.md) — pesquisa e comparação de datasets
- [docs/DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md) — dicionário preliminar
- [docs/DATA_SOURCES.md](docs/DATA_SOURCES.md) — proveniência, licenças e datas de acesso
- [docs/PROJECT_ARCHITECTURE.md](docs/PROJECT_ARCHITECTURE.md) — arquitetura planejada
- [docs/TECHNICAL_DECISIONS.md](docs/TECHNICAL_DECISIONS.md) — decisões e pendências
- [docs/EXPLORATORY_DATA_ANALYSIS.md](docs/EXPLORATORY_DATA_ANALYSIS.md) — análise exploratória (Fase 02)
- [docs/TEMPORAL_FEASIBILITY.md](docs/TEMPORAL_FEASIBILITY.md) — viabilidade nas semanas 2, 4 e 6
- [docs/DATA_LEAKAGE_AUDIT.md](docs/DATA_LEAKAGE_AUDIT.md) — auditoria de vazamento
- [docs/DATASET_COMPARISON.md](docs/DATASET_COMPARISON.md) — OULAD × UCI
- [docs/FEATURE_CANDIDATES.md](docs/FEATURE_CANDIDATES.md) — features candidatas (preliminar)
- [docs/FEATURE_ENGINEERING.md](docs/FEATURE_ENGINEERING.md) — catálogo de features (Fase 03)
- [docs/TARGET_DEFINITION.md](docs/TARGET_DEFINITION.md) — targets aprovados
- [docs/MODELING_DATASETS.md](docs/MODELING_DATASETS.md) — conjuntos de modelagem
- [docs/FEATURE_VALIDATION.md](docs/FEATURE_VALIDATION.md) — testes temporais, de integridade e de vazamento
- [docs/MODELING_METHODOLOGY.md](docs/MODELING_METHODOLOGY.md) — validação, divisão, pré-processamento (Fase 04)
- [docs/MODEL_EVALUATION.md](docs/MODEL_EVALUATION.md) — resultados, comparação, calibração, limitações
- [docs/FAIRNESS_AUDIT.md](docs/FAIRNESS_AUDIT.md) — auditoria de equidade
- [docs/RISK_CLASSIFICATION.md](docs/RISK_CLASSIFICATION.md) — proposta preliminar de faixas de risco
- [docs/MODEL_V2_EVALUATION.md](docs/MODEL_V2_EVALUATION.md) — Q17: v1 × v2 (sem IMD) (Fase 05)
- [docs/THRESHOLD_METHODOLOGY.md](docs/THRESHOLD_METHODOLOGY.md) — Q19: metodologia de thresholds
- [docs/BRAZILIAN_FEATURE_MAPPING.md](docs/BRAZILIAN_FEATURE_MAPPING.md) — matriz OULAD → Brasil
- [docs/BRAZILIAN_VALIDATION_PROTOCOL.md](docs/BRAZILIAN_VALIDATION_PROTOCOL.md) — Q20: protocolo de validação
- [docs/UFRN_DATA_AVAILABILITY.md](docs/UFRN_DATA_AVAILABILITY.md) — disponibilidade e restrições da UFRN
- [docs/GOVERNANCE_AND_PRIVACY.md](docs/GOVERNANCE_AND_PRIVACY.md) — governança, LGPD, acompanhamento humano
- [docs/PLANO_FINALIZACAO.md](docs/PLANO_FINALIZACAO.md) — plano da Fase 06
- [docs/DASHBOARD.md](docs/DASHBOARD.md) — painel: como rodar, publicar e roteiro da demonstração

## Licença dos dados

Cada dataset mantém sua licença original (ver `docs/DATA_SOURCES.md`). Os dados brutos
não são redistribuídos por este repositório. A única exceção é `reports/dashboard/cohort.parquet`:
indicadores derivados da coorte de teste 2014 do OULAD (IDs pseudônimos, sem sexo, deficiência
ou IMD), publicados sob a licença CC BY 4.0 do OULAD (Kuzilek, Hlosta e Zdrahal, 2017,
*Scientific Data* 4:170171) para o painel rodar sem o download.
