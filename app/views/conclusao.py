import streamlit as st

from app.slides import card, footer, header

header("conclusao", "Conclusão",
       "Dá para sinalizar cedo quem está em risco, com método rigoroso e de forma explicável. O próximo passo é "
       "validar com dados brasileiros.")

c = st.columns(3)
with c[0]:
    card("🧪 Rigoroso", "Sem vazamento do futuro, teste em ano posterior, 170 testes automatizados.")
with c[1]:
    card("📈 Útil", "Entre os 10% sinalizados, 39% cancelam, contra 18% na turma.")
with c[2]:
    card("⚖️ Responsável", "Explicável, auditado por grupo, sem atributos sensíveis, alinhado à LGPD.")

st.markdown("")
a, b = st.columns(2)
a.markdown("**Limitações:** dados britânicos de EAD; prevê cancelamento de disciplina; desempenho modesto.")
b.markdown("**Próximos passos:** validar com a UFRN, incluir frequência e integrar ao app EduGuard.")

st.markdown("<div style='text-align:center;font-size:2.8rem;font-weight:800;color:#1a365d;margin:1.8rem 0 .4rem'>"
            "Obrigado! Perguntas?</div>", unsafe_allow_html=True)
st.caption("O menu **Apêndice** (no topo) tem os detalhes de cada etapa para responder perguntas.")
with st.expander("📚 Referências"):
    st.markdown(
        "- Kuzilek, J., Hlosta, M., Zdrahal, Z. (2017). *Open University Learning Analytics dataset*. Scientific "
        "Data 4, 170171. CC BY 4.0.\n"
        "- Realinho, V. et al. (2021). *Predict Students' Dropout and Academic Success*. UCI Machine Learning "
        "Repository, DOI 10.24432/C5MC89. CC BY 4.0.\n"
        "- Brasil. Lei nº 13.709/2018 (LGPD)."
    )
footer("conclusao")
