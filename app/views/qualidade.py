import streamlit as st

from app.slides import footer, glossary, header

header("qualidade", "Como validamos os dados",
       "Antes de qualquer modelo, conferimos se os dados eram confiáveis, e cada verificação virou um "
       "teste automático que roda sempre que o código muda.")

# Source: docs/EXPLORATORY_DATA_ANALYSIS.md A.2, docs/FEATURE_VALIDATION.md, src/data/download.py
CHECKS = {
    "1. Origem e integridade": [
        ("Download reprodutível", "script baixa os dados da fonte oficial e registra data, URL e licença."),
        ("Impressão digital (hash SHA-256)", "cada arquivo e cada conjunto gerado tem um hash; se um byte mudar, "
                                             "o treino é bloqueado."),
    ],
    "2. Estrutura": [
        ("Ligações entre tabelas", "todas as chaves verificadas: 0 registros órfãos."),
        ("Chaves únicas", "confirmado que cada matrícula aparece uma única vez."),
        ("Valores ausentes", "\"?\" no arquivo original foi convertido em ausente de verdade."),
    ],
    "3. Inconsistências encontradas": [
        ("Cliques duplicados", "787.170 linhas (7,4%) idênticas no registro de cliques. Podem ser sessões "
                               "diferentes, então foram mantidas e somadas por estudante e dia; a decisão foi "
                               "documentada para revisão."),
        ("Cancelou sem data", "93 cancelamentos sem data não podem ser posicionados no tempo."),
        ("Matrícula sem data", "45 casos, 86,7% deles cancelaram: a ausência \"denuncia\" o desfecho, por isso "
                               "não foi usada como sinal."),
    ],
    "4. Testes automatizados": [
        ("170 testes (pytest)", "incluem: nenhum dado posterior ao corte, nenhum estudante em treino e teste ao "
                                "mesmo tempo, resultados idênticos ao rodar de novo."),
        ("Embaralhar o teste não muda nada", "prova de que as respostas do teste nunca influenciaram o "
                                             "aprendizado."),
    ],
}

tab_names = list(CHECKS)
tabs = st.tabs(tab_names)
for tab, name in zip(tabs, tab_names):
    with tab:
        for title, text in CHECKS[name]:
            st.markdown(f"✅ **{title}**: {text}")

st.markdown("")
st.info("**Por que isso importa?** Um modelo treinado com dados errados aprende padrões errados, e "
        "parece funcionar até ser usado de verdade.")

glossary({
    "Hash SHA-256": "\"impressão digital\" de um arquivo: um código que muda completamente se qualquer parte do "
                    "arquivo mudar.",
    "Valor ausente": "campo vazio; precisa de tratamento explícito para não ser confundido com zero.",
    "Teste automatizado": "pequeno programa que verifica se o código produz o resultado esperado; roda em "
                          "segundos e evita regressões.",
    "Reprodutibilidade": "qualquer pessoa, rodando os mesmos scripts, obtém exatamente os mesmos resultados.",
})
footer("qualidade")
