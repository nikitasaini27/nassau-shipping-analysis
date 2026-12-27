# Nassau Candy Distributor: Shipping Route Efficiency Analysis
**Live dashboard:** https://route-efficiency-dashboard.streamlit.app/

## Overview
This project analyses shipping lead times from five factories to customers, to find efficient routes, slow routes and regional bottlenecks.

## Features
- Data cleaning and factory-to-product mapping
- Fastest and slowest route leaderboard
- US map of shipping performance by state
- Shipping method comparison
- State and order-level details
- Interactive filters

## Tools
Python, pandas, Plotly, Streamlit, Git

## Run locally
The dashboard needs the project dataset in the `data/` folder.

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Limitations
- Lead time is measured from order date to ship date, not to delivery.
- Shipping cost data was not available.