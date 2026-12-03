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
    values = sheet.get_all_values(value_render_option="UNFORMATTED_VALUE")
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

col1, col2 = st.columns(2)
with col1:
    denominations = [100000, 75000, 50000, 20000, 10000, 5000, 2000, 1000, 500, 200, 100]
    denomination_columns = [f"{x:,}" for x in denominations]
    sign = df["STATUS"].map({
        "Incoming": 1,
        "Outgoing": -1
    }).fillna(0)
    custom_df = pd.DataFrame({
        "Nominal Pecahan": denominations,
        "Total Lembar": [
            (
                pd.to_numeric(df[col], errors="coerce")
                .fillna(0)
                * sign
            ).sum()
            for col in denomination_columns
        ]
    })
    custom_df["Total Value"] = custom_df["Nominal Pecahan"] * custom_df["Total Lembar"]
    grand_total = custom_df["Total Value"].sum()
    display_df = custom_df.copy()
    for col in ["Nominal Pecahan", "Total Lembar", "Total Value"]:
        display_df[col] = display_df[col].apply(
            lambda x: f"{x:,.0f}".replace(",", ".")
        )

    total_row = pd.DataFrame({
        "Nominal Pecahan": [""],
        "Total Lembar": ["Total"],
        "Total Value": [f"{grand_total:,.0f}".replace(",", ".")]
    })
    display_df = pd.concat([display_df, total_row], ignore_index=True)

    st.markdown(
        display_df.to_html(
            index=False,
            justify="right",
            classes="custom-table"
        ),
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <style>
        .custom-table {
            width: 100%;
            border-collapse: collapse;
        }
        .custom-table th,
        .custom-table td {
            text-align: right !important;
            padding: 10px;
        }
        .custom-table th {
            text-align: right !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

with col2:
    new_df = df[df["GANTUNG"] != "Done"][["TANGGAL", "KETERANGAN", "NOMINAL"]]

    st.dataframe(
        new_df,
        use_container_width=True,
        hide_index=True
    )