import streamlit as st

from app.slides import card, footer, header

header("conclusao", "Conclusão",
       "É possível sinalizar cedo quem está em risco, com método rigoroso e de forma explicável. O próximo passo "
       "é validar com dados brasileiros.")

st.markdown("#### O que entregamos")
c = st.columns(3)
with c[0]:
    card("🧪 Método rigoroso", "Dados validados, recorte temporal sem vazamento, divisão por ano e por estudante, "
                              "166 testes automatizados.")
with c[1]:
    card("📈 Resultado útil", "1,7× melhor que o acaso; entre os 10% sinalizados, 39% cancelam (contra 18% na "
                              "turma). Probabilidades calibradas.")
with c[2]:
    card("⚖️ Responsável", "Atributos sensíveis fora do modelo, auditoria de equidade, LGPD e alertas explicados.")

st.markdown("")
a, b = st.columns(2)
with a:
    st.markdown("#### Limitações")
    st.markdown(
        "- Dados britânicos de ensino a distância (2013–2014).\n"
        "- Prevê cancelamento de **disciplina**, não do curso inteiro.\n"
        "- Desempenho modesto: serve para **priorizar**, não para decidir.\n"
        "- Os 26% que cancelam **antes** do início não são alcançados.\n"
        "- Subestima o risco de estudantes com deficiência (mitigação humana)."
    )
with b:
    st.markdown("#### Próximos passos")
    st.markdown(
        "- Validação com dados da UFRN (protocolo pronto, aguardando autorização).\n"
        "- Incluir **frequência** (faltas), o sinal mais forte esperado no Brasil.\n"
        "- API para integrar ao aplicativo EduGuard (Flutter).\n"
        "- Limite de alerta definido pela capacidade real da equipe pedagógica.\n"
        "- Monitoramento contínuo de desempenho e equidade."
    )

st.markdown("<div style='text-align:center;font-size:2.6rem;font-weight:800;color:#1a365d;margin:1.6rem 0 .4rem'>"
            "Obrigado! Perguntas?</div>", unsafe_allow_html=True)
with st.expander("📚 Referências"):
    st.markdown(
        "- Kuzilek, J., Hlosta, M., Zdrahal, Z. (2017). *Open University Learning Analytics dataset*. Scientific "
        "Data 4, 170171. Licença CC BY 4.0.\n"
        "- Realinho, V. et al. (2021). *Predict Students' Dropout and Academic Success*. UCI Machine Learning "
        "Repository, DOI 10.24432/C5MC89. Licença CC BY 4.0.\n"
        "- Brasil. Lei nº 13.709/2018 (LGPD).\n"
        "- Código, documentação e testes: repositório do projeto (pastas `docs/` e `tests/`)."
    )
footer("conclusao")
