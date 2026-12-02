# Painel-apresentação (Fase 06)

O painel **é a própria apresentação**: 19 "slides" interativos que contam o projeto do problema à
demonstração ao vivo. Cada slide tem uma mensagem-chave, um glossário dos termos técnicos e botões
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

| # | Parte | Slide | Interação |
|---|---|---|---|
| 1 | Introdução | EduGuard IA (capa e roteiro) | — |
| 2 | Introdução | O problema | escolher a semana e ver quantos cancelamentos ainda estão no futuro |
| 3 | Introdução | Nossa proposta | — |
| 4 | Os dados | Onde buscamos dados (9 fontes) | filtrar por compatibilidade |
| 5 | Os dados | O dataset OULAD | escolher tabela; gráfico de resultados |
| 6 | Os dados | Validação dos dados | abas por tipo de verificação |
| 7 | Os dados | O que os dados revelam (EDA) | escolher grupos e semanas no gráfico de cliques |
| 8 | Como construímos | Vazamento de dados | mover o dia da previsão na linha do tempo |
| 9 | Como construímos | Indicadores (features) | explorar os 7 fatores e a força de cada sinal por semana |
| 10 | Como construímos | Treino e teste | passar o mouse nas partes da divisão |
| 11 | Como construímos | Modelos comparados | slider da curva logística (pontos → probabilidade) |
| 12 | Resultados | Como medimos | mover o limite de alerta: matriz de confusão e curva precisão × recall ao vivo |
| 13 | Resultados | Resultados | escolher modelos; calibração com tooltip |
| 14 | Resultados | Equidade e ética | — |
| 15 | Resultados | E no Brasil? | — |
| 16 | Demonstração | Painel da turma | filtros, capacidade da equipe, lista clicável |
| 17 | Demonstração | Ficha do estudante | escolher estudante; detalhar fatores |
| 18 | Demonstração | Simulador "e se?" | controles de comportamento |
| 19 | Encerramento | Conclusão e referências | — |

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

Basta avançar com o botão **próximo ▶** no fim de cada slide (ou usar o menu superior).
O balão azul de cada slide é a frase a dizer; o quadro amarelo explica os termos técnicos.

- **Slides 1–3 (2 min):** problema e proposta. No slide 2, alternar semana 2/4/6 mostra a janela de intervenção.
- **Slides 4–7 (3 min):** de onde vieram os dados e como foram validados. No slide 7, comparar
  "Aprovado" com "Cancelou".
- **Slides 8–11 (4 min):** vazamento (mover o corte), indicadores, divisão 2013 → 2014 e modelos
  (mover o slider da curva em S).
- **Slides 12–15 (3 min):** no slide 12, mover o limite de alerta e mostrar a troca entre
  precisão e recall; depois resultados, ética e Brasil.
- **Slides 16–18 (3 min), ao vivo:** na turma, mover a capacidade para 20%; clicar no primeiro
  estudante; na ficha, ler os fatores; no simulador, ligar a entrega da 1ª avaliação, subir as
  semanas ativas para 4 e zerar os dias sem acesso (o risco cai de alto para moderado).
- **Slide 19:** conclusão e perguntas.

Perguntas prováveis:
- *"Por que não um modelo mais complexo?"* O gradient boosting não superou a regressão logística
  (PR-AUC 0,285 contra 0,304), e o modelo linear é explicável por estudante.
- *"Funciona no Brasil?"* Ainda não foi validado: o protocolo e o contrato de dados estão prontos,
  mas falta a autorização da UFRN.
- *"Rotular estudantes não é perigoso?"* O painel prioriza o acompanhamento e não decide nada.
  No risco alto, cerca de 6 em cada 10 estudantes não cancelam.
