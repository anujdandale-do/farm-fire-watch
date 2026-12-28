# Farm Fire Watch
**Live demo:** https://farm-fire-watch-anuj.streamlit.app
Shows where and when satellites detected fire hotspots in India,
using NASA FIRMS data (VIIRS NOAA-20), October to November 2026.

## Features
- Map of hotspots and daily detection chart
- Date filter and comparison of two periods
- Top 10 hotspot areas with October to November trend
- Confidence filter and CSV download

## Databricks
- Loaded 73,340 rows into a table
- Checked for missing and duplicate rows with PySpark (none removed)
- Built a dashboard with Databricks Genie

## Run
    pip install -r requirements.txt
    streamlit run app.py

## AI help
Most of the app code and step-by-step guidance came from an AI assistant (Claude). I set up the data, Databricks, GitHub and deployment.

## Limits
Hotspots are not all farm fires. Satellites can miss fires.

## Screenshots
![App](screenshots/app.png)
![Dashboard](screenshots/dashboard.png)
![Table](screenshots/table.png)
![Notebook](screenshots/Nootebook.png)

## Top 10 areas
9 of the top 10 areas had a higher daily average in November than in October.
Some hotspots may come from industry or mining, not farm fires.

![Top 10 areas](screenshots/top10.png.png)
