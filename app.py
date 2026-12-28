from pathlib import Path

import pandas as pd
import streamlit as st

DATA_FILE = Path(__file__).parent / "data" / "fires.csv"

st.set_page_config(page_title="Farm Fire Watch", layout="wide")

if "started" not in st.session_state:
    st.title("🔥 Farm Fire Watch")
    st.subheader("Satellite fire hotspots across India")
    st.write("See where hotspots were detected, when, and which areas had the most.")
    if st.button("Start exploring", type="primary"):
        st.session_state["started"] = True
        st.rerun()
    st.stop()

page = st.sidebar.radio("Page", ["Fire map", "About"])
st.title("Farm Fire Watch")

if page == "About":
    st.write("Data: NASA FIRMS (VIIRS NOAA-20), October to November 2026.")
    st.write("The data was checked in Databricks with PySpark.")
    st.write("Not every hotspot is a farm fire. Satellites can miss some fires.")
    st.stop()

df = pd.read_csv(DATA_FILE)
df["acq_date"] = pd.to_datetime(df["acq_date"])
first, last = df["acq_date"].min().date(), df["acq_date"].max().date()

names = {"l": "Low", "n": "Nominal", "h": "High"}
levels = st.multiselect("Detection confidence", list(names), default=list(names), format_func=names.get)
df = df[df["confidence"].isin(levels)]
if df.empty:
    st.info("Select at least one confidence level.")
    st.stop()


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

st.subheader("Top 10 hotspot areas")
st.write("Each area is a 0.5 degree square, about 50 km wide. Covers October and November.")
grid = df.assign(
    lat=(df["latitude"] * 2).round() / 2,
    lon=(df["longitude"] * 2).round() / 2,
    month=df["acq_date"].dt.month,
)
table = grid.groupby(["lat", "lon", "month"]).size().unstack(fill_value=0)
table = table.reindex(columns=[10, 11], fill_value=0)
table.columns = ["October", "November"]
table["Total"] = table["October"] + table["November"]
rising = table["November"] / 30 > table["October"] / 31
table["Trend"] = rising.map({True: "Rising", False: "Not rising"})
top = table.sort_values("Total", ascending=False).head(10).reset_index()
top["Map"] = [f"https://www.google.com/maps?q={y},{x}" for y, x in zip(top["lat"], top["lon"])]
st.dataframe(top, hide_index=True, column_config={"Map": st.column_config.LinkColumn(display_text="Open")})
st.download_button("Download this list", top.to_csv(index=False), "top_areas.csv")
