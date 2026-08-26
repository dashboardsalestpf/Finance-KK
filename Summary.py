import streamlit as st
st.set_page_config(layout="wide")

import pandas as pd
from oauth2client.service_account import ServiceAccountCredentials
import altair as alt
import json
import datetime
import time
import io
from google.oauth2.service_account import Credentials
import gspread

@st.cache_resource
def connect_gsheet(x):
    creds_dict = st.secrets["projectfinance"]
    scopes = ["https://www.googleapis.com/auth/spreadsheets", "https://www.googleapis.com/auth/drive"]
    creds = Credentials.from_service_account_info(creds_dict, scopes=scopes)
    client = gspread.authorize(creds)
    sheet = client.open_by_key("1d2XOSEQnM4HJ57iSdCH4IHL49b74QMTOnaUBklcFS50").worksheet(x)
    return sheet

# ----- Load Google Sheet into DataFrame -----
def load_data(x):
    sheet = connect_gsheet(x)
    values = sheet.get_all_values()
    headers = values[0]
    rows = values[1:]
    df = pd.DataFrame(rows, columns=headers)
    return df

@st.cache_data
def loading_data():
    df = load_data("Sheet1")
    df2 = load_data("m_source")
    return df, df2

df, df2 = loading_data()

st.title("Data from Google Sheet")

if st.button("Reload Data"):
    time.sleep(1)
    st.cache_data.clear()
    df, df2 = loading_data()
    st.rerun()

editable_cols = ["GANTUNG", "AP INVOICE", "OUTGOING", "INCOMING", "REKONSAL"]

edited_df = st.data_editor(
    df.drop(columns=["NOMOR TICKET"]),
    use_container_width=True,
    hide_index=True,
    column_config={
        "GANTUNG": st.column_config.SelectboxColumn(
            "GANTUNG",
            options=["Not Done", "Done"],
        ),
        "AP INVOICE": st.column_config.TextColumn(
            "AP INVOICE",
        ),
        "OUTGOING": st.column_config.TextColumn(
            "OUTGOING",
        ),
        "INCOMING": st.column_config.TextColumn(
            "INCOMING",
        ),
        "REKONSAL": st.column_config.TextColumn(
            "REKONSAL",
        ),
    },
    disabled=[col for col in df.columns if col not in editable_cols]
)

if st.button("Save Changes"):
    sheet = connect_gsheet("Sheet1")

    sheet.update(
        [edited_df.columns.values.tolist()] +
        edited_df.fillna("").values.tolist()
    )
    st.success("Data updated to Google Sheet!")
    st.cache_data.clear()
    st.cache_resource.clear()
    st.switch_page("Summary.py")