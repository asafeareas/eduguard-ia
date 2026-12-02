# Plano de finalização — Fase 06: Painel de demonstração

> **Status: implementado** (branch `feat/dashboard`). Ver [DASHBOARD.md](DASHBOARD.md).

Objetivo: entregar **algo visível e demonstrável** para a apresentação na faculdade,
reaproveitando o que as Fases 01–05 já produziram. Sem novo treinamento, sem API, sem banco.

## Decisão: painel em Streamlit

| Opção | Por que sim / não |
|---|---|
| **Streamlit** ✅ | 100% Python (mesma stack), interativo (filtros, sliders), roda com 1 comando, deploy gratuito no Streamlit Community Cloud. |
| HTML estático | Sem interatividade real (simulador fica difícil). |
| FastAPI + front (React/Flutter) | Overengineering para o prazo; a API fica como "trabalho futuro". |

Modelo exibido: **v2, semana 4, regressão logística, alvo `target_withdrawn`**
(PR-AUC 0,304 vs. prevalência 0,181; ROC-AUC 0,665; ECE 0,02). É o modelo principal
documentado na Fase 05 e, por ser linear, permite explicar **por aluno** quais fatores pesaram.

## O que o painel mostra (4 páginas)

1. **Visão geral** — problema (evasão), dados (OULAD, 32 mil matrículas), pipeline
   (dados → features por semana → modelo → alerta), KPIs principais e diagrama simples.
2. **Painel da turma** — coorte de teste 2014 (14.185 matrículas, IDs pseudônimos do OULAD):
   - filtro por módulo/apresentação;
   - distribuição baixo / moderado / alto (limites 0,174 e 0,348 do `RISK_CLASSIFICATION.md`);
   - slider de **capacidade da equipe** (5/10/20/30%) → quantos alunos acompanhar, precisão e
     recall esperados (dados de `reports/phase05/threshold_methodology.json`);
   - tabela de alunos ordenada por risco, com os 3 principais fatores.
3. **Ficha do aluno** — probabilidade, faixa, fatores que aumentam/diminuem o risco
   (coeficiente × valor padronizado) em linguagem simples, e o aviso
   "apoio à decisão, não decisão automática".
4. **Simulador "e se?"** — sliders das features mais influentes (cliques, dias ativos,
   semanas inativas, taxa de entrega) → probabilidade recalculada ao vivo. É o momento "uau" da demo.
5. *(seção ou página)* **Desempenho e ética** — PR-AUC por semana vs. baselines, calibração,
   auditoria de equidade (deficiência −4,9 p.p.; remoção do IMD), limitações (UFRN pendente,
   prevê cancelamento de módulo). Reaproveita os PNG já gerados em `reports/`.

## Etapas (ordem de execução)

| # | Etapa | Entregável | Esforço |
|---|---|---|---|
| 0 | Fechar a Fase 05: PR `feat/brazilian-validation` → `main` | Merge | 15 min |
| 1 | Branch `feat/dashboard`; adicionar `streamlit` (e `plotly` se necessário) ao `requirements.txt` | — | 10 min |
| 2 | `src/dashboard/export.py`: carrega o `models.joblib` v2 S4 + parquet da semana 4, gera `reports/dashboard/cohort.parquet` (coorte pontuada com fatores) e `reports/dashboard/model.json` (regressão logística em JSON, sem pickle) | Artefatos **versionados** (poucos MB) → o painel roda num clone limpo, sem baixar o OULAD | 2–3 h |
| 3 | `streamlit_app.py` + `app/views/*.py` (4 páginas acima), lendo só `reports/` | Painel local | 4–6 h |
| 4 | Testes mínimos: export (colunas, faixas, soma de contribuições ≈ logit) + smoke test com `streamlit.testing.v1.AppTest` | `tests/test_phase06.py` | 1 h |
| 5 | Deploy no Streamlit Community Cloud (link público) + plano B local | URL | 30 min |
| 6 | README (Fase 06, como rodar) + roteiro de demo de 5 min + prints para os slides | Docs | 1 h |

Total estimado: **~1,5 a 2 dias de trabalho**.

## Roteiro de demo (5 min)

1. Visão geral: "o problema e por que as primeiras 4 semanas importam" (1 min).
2. Painel da turma: escolher um módulo, mostrar faixas, mexer na capacidade (1,5 min).
3. Ficha de um aluno de risco alto: "por que o modelo alertou" (1 min).
4. Simulador: aumentar engajamento e ver o risco cair (1 min).
5. Ética e limitações: equidade, LGPD, validação brasileira pendente (30 s).

## Fora do escopo (de propósito)

API FastAPI, integração com o app Flutter, login/autenticação, banco de dados, Docker,
retreinamento ou novos modelos, dados da UFRN. Todos entram em "trabalhos futuros" na apresentação.

## Riscos

- `models.joblib` não é versionado e referencia funções de `src/` → resolvido pela etapa 2
  (exportar só a regressão logística e versionar o artefato pequeno).
- Deploy online falhar no dia → rodar local: `streamlit run streamlit_app.py`.
- Interpretar "alto risco" como certeza → aviso fixo no painel (6 em cada 10 alunos da faixa alta não cancelam).
