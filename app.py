from pathlib import Path

import pandas as pd
import streamlit as st

DATA_FILE = Path(__file__).parent / "data" / "fires.csv"

st.set_page_config(page_title="Farm Fire Watch", layout="wide")
st.title("Farm Fire Watch")
st.write("See where and when NASA satellites detected fire hotspots.")

if not DATA_FILE.exists():
    st.info("Put fires.csv inside the data folder, then refresh.")
    st.stop()

df = pd.read_csv(DATA_FILE)
df["acq_date"] = pd.to_datetime(df["acq_date"])
first, last = df["acq_date"].min().date(), df["acq_date"].max().date()


def pick(label):
    chosen = st.date_input(label, (first, last), min_value=first, max_value=last)
    if len(chosen) != 2:
        st.stop()
    days = pd.date_range(*chosen)
    rows = df[df["acq_date"].isin(days)]
    daily = rows.groupby("acq_date").size().reindex(days, fill_value=0)
    return rows, daily


rows, daily = pick("Date range")
st.metric("Hotspots detected", len(rows))
if len(rows):
    st.map(rows[["latitude", "longitude"]])
    st.bar_chart(daily)

st.subheader("Compare two periods")
left, right = st.columns(2)
with left:
    a = pick("First period")[1]
    st.metric("Average per day", round(a.mean(), 1))
with right:
    b = pick("Second period")[1]
    st.metric("Average per day", round(b.mean(), 1))

st.caption("Hotspots are not always farm fires. Satellites can miss some fires.")