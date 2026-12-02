import streamlit as st

from app.common import get_summary, pp
from app.slides import footer, glossary, header

s = get_summary()
header("responsabilidade", "Ética e o caminho para o Brasil",
       "Um modelo pode ser preciso e injusto ao mesmo tempo. Auditamos o modelo por grupo e mostramos o que falta "
       "para usá-lo no Brasil.")

dis = next(r for r in s["disability_gap"] if r["level"] == "Y")
left, right = st.columns(2)
with left:
    st.markdown("#### ⚖️ Ética e privacidade")
    st.markdown("- **Sexo, deficiência e renda não entram** no modelo; servem só para auditar.\n"
                "- Tirar a renda **não piorou** o modelo e eliminou uma disparidade de alarmes falsos.\n"
                f"- Ponto de atenção: o risco de estudantes com deficiência é **subestimado** em "
                f"{pp(abs(dis['gap']))[1:]}. Mitigação: acompanhamento humano independente do score.\n"
                "- **LGPD:** só os dados necessários, IDs codificados, uso apenas pedagógico.")
with right:
    st.markdown("#### 🌎 E no Brasil?")
    st.markdown("- Dos 46 indicadores, só **1** tem equivalente direto nos dados abertos da UFRN.\n"
                "- Faltam cliques e entregas com data; em compensação, há **frequência** (faltas).\n"
                "- **Protocolo de validação pronto e testado**; aguardando autorização da UFRN.")
    st.info("Conclusão: o modelo britânico não deve ser copiado. A **metodologia** é que se transfere.")

glossary({
    "Viés algorítmico": "quando o modelo erra mais para um grupo específico.",
    "LGPD": "Lei Geral de Proteção de Dados (Lei 13.709/2018).",
})
footer("responsabilidade")
