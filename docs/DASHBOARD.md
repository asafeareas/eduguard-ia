# Painel-apresentação (Fase 06)

O painel **é a própria apresentação**: 12 slides curtos para cerca de 15 minutos, do problema à
demonstração ao vivo, mais um **Apêndice** com 10 slides detalhados para as perguntas. Cada slide tem uma mensagem-chave, um glossário dos termos técnicos e botões
◀ anterior / próximo ▶. O modelo mostrado é o principal da Fase 05:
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

## Slides

**Apresentação principal (~15 min)**: navegação com o botão **próximo ▶**.

| # | Slide | Tempo | Interação |
|---|---|---|---|
| 1 | EduGuard IA (capa) | 0:45 | — |
| 2 | Problema e proposta | 1:15 | — |
| 3 | Os dados | 1:15 | — |
| 4 | O que os dados revelam | 1:15 | escolher grupos no gráfico de cliques |
| 5 | Regra de ouro: não olhar o futuro | 1:30 | mover o dia da previsão |
| 6 | Como construímos o modelo | 1:30 | ver os indicadores de cada fator |
| 7 | Resultados | 1:30 | trocar a semana da previsão |
| 8 | Ética e o caminho para o Brasil | 1:30 | — |
| 9 | Painel da turma | 1:30 | capacidade da equipe; clicar num estudante |
| 10 | Ficha do estudante | 1:00 | — |
| 11 | Simulador "e se?" | 1:15 | controles de comportamento |
| 12 | Conclusão | 0:45 | — |

**Apêndice (para perguntas)**: no menu superior. Inclui fontes de dados avaliadas, tabelas do
OULAD, validação dos dados, os 46 indicadores, a divisão treino/teste, os modelos e a curva
logística, as métricas e o limite de alerta (matriz de confusão ao vivo), os resultados em
detalhe (calibração e bootstrap), a equidade e a validação brasileira.

Nomes da equipe e da disciplina na capa: preencher `PRESENTERS` e `COURSE` em `app/slides.py`
(vazios ficam ocultos). A ordem dos slides também é definida lá (`PAGES`).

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

## Roteiro da apresentação (~15 min)

O balão azul de cada slide é a frase principal a dizer; o quadro amarelo explica os termos técnicos.
Na demonstração (slides 9–11): mover a capacidade para 20%, clicar no primeiro estudante da lista,
ler os fatores e, no simulador, ligar a entrega da 1ª avaliação, subir as semanas ativas para 4 e
zerar os dias sem acesso (o risco cai de alto para moderado).

Perguntas prováveis:
- *"Por que não um modelo mais complexo?"* O gradient boosting não superou a regressão logística
  (PR-AUC 0,285 contra 0,304; detalhes no Apêndice), e o modelo linear é explicável por estudante.
- *"Funciona no Brasil?"* Ainda não foi validado: o protocolo e o contrato de dados estão prontos,
  mas falta a autorização da UFRN.
- *"Rotular estudantes não é perigoso?"* O painel prioriza o acompanhamento e não decide nada.
  No risco alto, cerca de 6 em cada 10 estudantes não cancelam.
