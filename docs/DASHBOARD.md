# Painel de demonstração (Fase 06)

Painel Streamlit que mostra o modelo principal da Fase 05 em funcionamento:
**regressão logística v2, corte na semana 4, alvo = cancelamento do módulo**
(PR-AUC 0,304 [0,289–0,321] contra prevalência 0,181).

## Como rodar

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Abre em `http://localhost:8501`. O painel lê **apenas** `reports/dashboard/` (versionado) e não
precisa do OULAD nem dos modelos `.joblib`.

Para regenerar os artefatos (requer o dataset da semana 4 e a Fase 05 executados localmente):

```powershell
python -m src.dashboard.export
python -m pytest tests/test_phase06.py -q
```

## Publicar online (Streamlit Community Cloud, gratuito)

1. Fazer push da branch para o GitHub.
2. Em <https://share.streamlit.io>, clicar em **Create app** → escolher o repositório, a branch e
   o arquivo `streamlit_app.py` → **Deploy**. O `requirements.txt` é instalado automaticamente.
3. Repositório privado: autorizar o acesso do Streamlit ao repositório quando solicitado.

**Plano B no dia:** rodar localmente (comando acima). Vale abrir o painel uma vez antes da
apresentação para aquecer o cache.

## Páginas

| Página | Conteúdo |
|---|---|
| Visão geral | Problema, como funciona (6 etapas), números principais |
| Painel da turma | Filtros por módulo/oferta, distribuição do risco, taxa real por faixa, slider de capacidade da equipe, lista priorizada (clique abre a ficha) e exportação CSV |
| Ficha do estudante | Probabilidade, faixa, efeito de cada fator em p.p., ações sugeridas, indicadores detalhados, desfecho real (histórico) |
| Simulador "e se?" | Volume de acesso, semanas ativas, dias sem acesso e entrega da 1ª avaliação → risco recalculado ao vivo |
| Desempenho e ética | Métricas, PR-AUC por semana vs. regras simples, atributos sensíveis, subestimação para estudantes com deficiência, LGPD, limitações |

## Decisões técnicas

- **Modelo em JSON, sem pickle.** `src/dashboard/export.py` traduz o pipeline sklearn (mediana →
  padronização → one-hot → regressão logística) em números; `src/dashboard/model.py` refaz a
  previsão em numpy. O export falha se o resultado não for idêntico às previsões salvas da Fase 05,
  e os testes repetem essa checagem.
- **Explicação por fator conceitual.** Para cada estudante, contribuição = coeficiente × (valor
  padronizado − média do treino). Como os indicadores são muito correlacionados (ex.: "entregou a
  1ª avaliação" e "entregas no prazo"), um coeficiente isolado pode ter sinal pouco intuitivo.
  Por isso as contribuições são somadas em 7 fatores (`FACTORS` em `src/dashboard/labels.py`) e
  mostradas em pontos percentuais: a diferença entre a probabilidade do estudante e a que ele
  teria com esse fator no valor médio.
- **Simulador aproximado.** Cada controle ajusta de forma coerente o grupo de indicadores
  relacionado (ex.: o volume de cliques recalcula o percentil dentro da turma). Sem mexer nos
  controles, o simulador reproduz exatamente a previsão real (há teste para isso). O modelo mede
  **associação**, não causalidade, e o painel avisa isso.
- **Minimização.** A coorte exportada não contém sexo, deficiência nem IMD; a página de ética
  mostra apenas a auditoria agregada.

## Roteiro da demonstração (5 min)

1. **Visão geral (1 min):** "A evasão é percebida tarde. Usamos só o que existe até a semana 4."
   Mostrar os números: entre os 10% sinalizados, 39% cancelam, contra 18% na turma (2,2× o acaso).
2. **Painel da turma (1,5 min):** filtrar um módulo (ex.: DDD). Mostrar que a taxa real cresce de
   baixo para alto. Mover o slider de capacidade de 10% para 20% e comentar o trade-off entre
   precisão e alcance.
3. **Ficha do estudante (1 min):** clicar no primeiro da lista. Ler os 2–3 fatores que mais pesaram
   e as ações sugeridas.
4. **Simulador (1 min):** "E se esse estudante tivesse entregado a 1ª avaliação e acessado o curso
   todas as semanas?" Ligar a entrega, subir as semanas ativas para 4 e zerar os dias sem acesso.
   O risco cai de alto para moderado.
5. **Ética (30 s):** atributos sensíveis fora do modelo, subestimação para estudantes com
   deficiência (com mitigação), LGPD, validação brasileira pendente e trabalhos futuros.

Perguntas prováveis:
- *"Por que não um modelo mais complexo?"* O gradient boosting não superou a regressão logística
  (PR-AUC 0,285 contra 0,304), e o modelo linear é explicável por estudante.
- *"Funciona no Brasil?"* Ainda não foi validado: o protocolo e o contrato de dados estão prontos,
  mas falta a autorização da UFRN.
- *"Rotular estudantes não é perigoso?"* O painel prioriza o acompanhamento e não decide nada.
  No risco alto, cerca de 6 em cada 10 estudantes não cancelam.
