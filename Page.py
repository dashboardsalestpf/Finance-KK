import streamlit as st

#SetupPage
Summary = st.Page(
    page="Summary.py",
    title="Summary",
    default=True,
)

Summary2 = st.Page(
    page="Summary2.py",
    title="Summary2",
)

InputData = st.Page(
    page="InputData.py",
    title="Input Data",
)

pg = st.navigation({"Choose": [Summary, Summary2, InputData]})
pg.run()