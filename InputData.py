import streamlit as st
import pandas as pd
from oauth2client.service_account import ServiceAccountCredentials
import altair as alt
import json
import datetime
import time
import io
from google.oauth2.service_account import Credentials
import gspread

today = datetime.datetime.today()
yyyymm = today.strftime("%Y%m")

@st.cache_resource
def connect_gsheet(x):
    creds_dict = st.secrets["projectfinance"]
    scopes = ["https://www.googleapis.com/auth/spreadsheets", "https://www.googleapis.com/auth/drive"]
    creds = Credentials.from_service_account_info(creds_dict, scopes=scopes)
    client = gspread.authorize(creds)
    sheet = client.open_by_key("1d2XOSEQnM4HJ57iSdCH4IHL49b74QMTOnaUBklcFS50").worksheet(x)
    return sheet

EXPECTED_COLUMNS = [
    "TANGGAL",
    "UNIQUE CODE",
    "STATUS",
    "PIC",
    "KETERANGAN",
    "NOMINAL",
    "GANTUNG",
    "AP INVOICE",
    "OUTGOING",
    "INCOMING",
    "100000",
    "75000",
    "50000",
    "20000",
    "10000",
    "5000",
    "2000",
    "1000",
    "500",
    "200",
    "100",
]

def load_data(x):
    sheet = connect_gsheet(x)
    data = sheet.get_all_records()
    df = pd.DataFrame(data)
    # force schema even if sheet is empty
    if df.empty:
        df = pd.DataFrame(columns=EXPECTED_COLUMNS)
    return df

@st.cache_data
def loading_data():
    df = load_data("Sheet1")
    df2 = load_data("m_source")
    return df, df2

df, df2 = loading_data()

def append_to_database(new_data):
    sheet_db = connect_gsheet("Sheet1")
    for _, row in new_data.iterrows():
        sheet_db.append_row([
            row["TANGGAL"].strftime("%d/%m/%Y"),
            row["UNIQUE CODE"],
            row["STATUS"],
            row["PIC"],
            row["KETERANGAN"],
            row["NOMINAL"],
            row.get("GANTUNG", "Not Done"),
            row.get("AP INVOICE", ""),
            row.get("OUTGOING", ""),
            row.get("INCOMING", ""),
            row["100000"],
            row["75000"],
            row["50000"],
            row["20000"],
            row["10000"],
            row["5000"],
            row["2000"],
            row["1000"],
            row["500"],
            row["200"],
            row["100"],
        ])

st.title("Input Data")

if st.button("Reload Data"):
    time.sleep(1)
    st.cache_data.clear()
    df, df2 = loading_data()
    st.rerun()

Status = st.radio("Status", ['Incoming', 'Outgoing'], horizontal=True)
Date = st.date_input("Tanggal")
Source = st.selectbox("Source", df2['Source'].sort_values().unique())
Keterangan = st.text_input("Keterangan")

col1, col2 = st.columns(2)
with col1:
    Pecahan100000 = st.number_input("100000", min_value=0, step=1)
    Pecahan75000 = st.number_input("75000", min_value=0, step=1)
    Pecahan50000 = st.number_input("50000", min_value=0, step=1)
    Pecahan20000 = st.number_input("20000", min_value=0, step=1)
    Pecahan10000 = st.number_input("10000", min_value=0, step=1)
    Pecahan5000 = st.number_input("5000", min_value=0, step=1)
with col2:
    Pecahan2000 = st.number_input("2000", min_value=0, step=1)
    Pecahan1000 = st.number_input("1000", min_value=0, step=1)
    Pecahan500 = st.number_input("500", min_value=0, step=1)
    Pecahan200 = st.number_input("200", min_value=0, step=1)
    Pecahan100 = st.number_input("100", min_value=0, step=1)
    Nominal = (
        Pecahan100000 * 100000
        + Pecahan75000 * 75000
        + Pecahan50000 * 50000
        + Pecahan20000 * 20000
        + Pecahan10000 * 10000
        + Pecahan5000 * 5000
        + Pecahan2000 * 2000
        + Pecahan1000 * 1000
        + Pecahan500 * 500
        + Pecahan200 * 200
        + Pecahan100 * 100
    )
    st.markdown("<div style='margin-top: 20px;'></div>", unsafe_allow_html=True)
    st.success(f"Total Nominal: Rp {Nominal:,.0f}")

x = "IN" if Status == "Incoming" else "OUT"
prefix = f"KK/{yyyymm}/{x}/"
df_live = df
existing = df_live[df_live["UNIQUE CODE"].astype(str).str.startswith(prefix, na=False)]
if existing.empty:
    seq = 1
else:
    last_num = (
        existing["UNIQUE CODE"]
        .astype(str)
        .str.extract(r"(\d{4})$")[0]
        .astype(int)
        .max()
    )
    seq = last_num + 1
Code = f"{prefix}{seq:04d}"

# def make_key(branch, source, vendor, invoice, date):
#     return f"{branch}|{source}|{vendor}|{invoice}|{pd.to_datetime(date)}"

# existing_keys = df_live.apply(
#     lambda r: make_key(
#         r["Branch"],
#         r["Source"],
#         r["Vendor"],
#         r["No Invoice"],
#         r["Payment Date"]
#     ),
#     axis=1
# ).astype(str)

# current_key = make_key(Branch, Source, Vendor, No_Invoice, Date2)

# is_duplicate = current_key in set(existing_keys)

# # 🔥 LIVE WARNING (shows before submit)
# if is_duplicate:
#     st.warning("⚠️ Duplicate detected! This combination already exists.")

# # 🔥 DISABLE BUTTON BEFORE SUBMIT
# if st.button("Submit", disabled=is_duplicate):
#     new_data = pd.DataFrame({
#         "Branch": [Branch],
#         "Source": [Source],
#         "Tanggal Terima": [Date],
#         "Vendor": [Vendor],
#         "No Invoice": [No_Invoice],
#         "Keterangan": [Keterangan],
#         "Nominal": [Price],
#         "Payment Date": [Date2],
#         "Payment Code": [Code],
#         "Invoice": ["Not Done"],
#         "FP": ["Not Done"],
#         "Surat Jalan": ["Not Done"],
#         "Refund": ["No Refund"],
#         "Notes": [""]
#     })

if st.button("Submit",):
    new_data = pd.DataFrame({
        "TANGGAL" : [Date],
        "UNIQUE CODE" : [Code],
        "STATUS" : [Status],
        "PIC" : [Source],
        "KETERANGAN" : [Keterangan],
        "NOMINAL" : [Nominal],
        "GANTUNG" : ["Not Done"],
        "AP INVOICE" : [""],
        "OUTGOING" : [""],
        "INCOMING" : [""],
        "100000" : [Pecahan100000],
        "75000" : [Pecahan75000],
        "50000" : [Pecahan50000],
        "20000" : [Pecahan20000],
        "10000" : [Pecahan10000],
        "5000" : [Pecahan5000],
        "2000" : [Pecahan2000],
        "1000" : [Pecahan1000],
        "500" : [Pecahan500],
        "200" : [Pecahan200],
        "100" : [Pecahan100]
    })
    append_to_database(new_data)
    st.success("Data submitted successfully!")
    st.cache_data.clear()
    st.cache_resource.clear()
    st.switch_page("Summary.py")