import os
import sys
sys.path.append("src")

import pandas as pd
import plotly.express as px
import streamlit as st
from config import CLEAN_FILE

st.set_page_config(page_title="Nassau Candy | Shipping Efficiency", page_icon="🚚", layout="wide")
st.title("🚚 Nassau Candy Distributor: Shipping Efficiency Dashboard")
st.caption("How long does it take from order date to ship date? Fewer days is better.")

source = CLEAN_FILE if os.path.exists(CLEAN_FILE) else st.secrets["DATA_URL"]
df = pd.read_csv(source, parse_dates=["Order Date", "Ship Date"])

# ---------- Filters ----------
st.sidebar.header("🔎 Filters")
st.sidebar.caption("Leave a box empty to include everything.")
first, last = df["Order Date"].min().date(), df["Order Date"].max().date()
dates = st.sidebar.date_input("Order dates", (first, last), first, last)
threshold = st.sidebar.slider("Count as late after (days)", 0, int(df["Lead Time"].max()),
                              int(df["Lead Time"].quantile(0.75)))
for column in ["Factory", "Region", "State/Province", "Ship Mode"]:
    values = st.sidebar.multiselect(column, sorted(df[column].dropna().unique()))
    if values:
        df = df[df[column].isin(values)]
if len(dates) == 2:
    df = df[df["Order Date"].between(pd.Timestamp(dates[0]), pd.Timestamp(dates[1]))]
if df.empty:
    st.warning("No shipments match these filters.")
    st.stop()
df = df.assign(Late=df["Lead Time"] > threshold)

def compare(columns):
    out = df.groupby(columns, as_index=False).agg(
        Orders=("Order ID", "nunique"), Days=("Lead Time", "mean"), Late=("Late", "mean"))
    out["Late"] *= 100
    return out.round(1).rename(columns={"Days": "Average days", "Late": "Late %"})

# ---------- Key numbers ----------
c1, c2, c3 = st.columns(3)
c1.metric("📦 Orders", f"{df['Order ID'].nunique():,}")
c2.metric("⏱️ Average days to ship", f"{df['Lead Time'].mean():.0f}")
c3.metric("⚠️ Late shipments", f"{df['Late'].mean():.0%}")

tab1, tab2, tab3, tab4 = st.tabs(["🏆 Routes", "🗺️ Map", "🚚 Shipping methods", "🔍 State details"])

# ---------- Routes ----------
with tab1:
    st.info("A **route** is one factory shipping to one state.")
    a, b, c = st.columns(3)
    view = a.radio("Show me", ["Fastest", "Slowest"], horizontal=True)
    n = b.slider("How many routes", 5, 20, 10)
    min_orders = c.slider("Ignore routes with fewer orders than", 1, 50, 10)
    routes = compare(["Factory", "State/Province"])
    routes = routes[routes["Orders"] >= min_orders].copy()
    if routes.empty:
        st.write("No routes to show. Lower the minimum orders.")
    else:
        routes["Route"] = routes["Factory"] + " → " + routes["State/Province"]
        routes = routes.sort_values("Average days")
        top = routes.head(n) if view == "Fastest" else routes.tail(n).iloc[::-1]
        st.success(f"👉 {view} route: **{top.iloc[0]['Route']}** "
                   f"({top.iloc[0]['Average days']:.0f} days on average)")
        fig = px.bar(top, x="Average days", y="Route", orientation="h", color="Late %",
                     color_continuous_scale="RdYlGn_r", hover_data=["Orders"])
        fig.update_yaxes(autorange="reversed", title="")
        st.plotly_chart(fig)

        st.subheader("🏆 Route leaderboard")
        st.caption("Rank 1 is the fastest or slowest route, depending on your choice above.")
        board = top[["Route", "Average days", "Late %", "Orders"]].copy()
        board.insert(0, "Rank", range(1, len(board) + 1))
        st.dataframe(board, hide_index=True)

        st.subheader("Busy and slow routes")
        st.caption("Each dot is a route. Dots in the top-right are busy AND slow, so fix them first.")
        fig = px.scatter(routes, x="Orders", y="Average days", color="Factory", hover_name="Route")
        fig.add_hline(y=routes["Average days"].mean(), line_dash="dash")
        fig.add_vline(x=routes["Orders"].mean(), line_dash="dash")
        st.plotly_chart(fig)
        st.download_button("⬇️ Download route table", routes.to_csv(index=False), "routes.csv")

# ---------- Map ----------
with tab2:
    st.info("Hover over a state for details. Stars are factories.")
    pairs = """Alabama AL,Alaska AK,Arizona AZ,Arkansas AR,California CA,Colorado CO,Connecticut CT,
Delaware DE,District of Columbia DC,Florida FL,Georgia GA,Hawaii HI,Idaho ID,Illinois IL,Indiana IN,
Iowa IA,Kansas KS,Kentucky KY,Louisiana LA,Maine ME,Maryland MD,Massachusetts MA,Michigan MI,
Minnesota MN,Mississippi MS,Missouri MO,Montana MT,Nebraska NE,Nevada NV,New Hampshire NH,
New Jersey NJ,New Mexico NM,New York NY,North Carolina NC,North Dakota ND,Ohio OH,Oklahoma OK,
Oregon OR,Pennsylvania PA,Rhode Island RI,South Carolina SC,South Dakota SD,Tennessee TN,Texas TX,
Utah UT,Vermont VT,Virginia VA,Washington WA,West Virginia WV,Wisconsin WI,Wyoming WY"""
    codes = dict(p.strip().rsplit(" ", 1) for p in pairs.split(","))
    choice = st.radio("Colour the map by", ["Average days", "Late %", "Orders"], horizontal=True)
    states = compare("State/Province")
    states["Code"] = states["State/Province"].map(codes)
    fig = px.choropleth(states.dropna(), locations="Code", locationmode="USA-states", scope="usa",
                        color=choice, hover_name="State/Province",
                        hover_data={"Code": False, "Orders": True, "Average days": True, "Late %": True},
                        color_continuous_scale="Blues" if choice == "Orders" else "RdYlGn_r")
    fig.add_scattergeo(lat=[32.881893, 32.076176, 48.11914, 41.446333, 35.1175],
                       lon=[-111.768036, -81.088371, -96.18115, -90.565487, -89.971107],
                       text=["Lot's O' Nuts", "Wicked Choccy's", "Sugar Shack",
                             "Secret Factory", "The Other Factory"],
                       mode="markers", marker=dict(size=12, color="black", symbol="star"), showlegend=False)
    fig.update_layout(height=550)
    st.plotly_chart(fig)
    st.subheader("Factory and region: average days")
    st.caption("Each box shows one factory shipping to one region. Red is slower.")
    grid = df.pivot_table(index="Factory", columns="Region", values="Lead Time", aggfunc="mean")
    st.plotly_chart(px.imshow(grid.round(0), text_auto=True, color_continuous_scale="RdYlGn_r"))

# ---------- Shipping methods ----------
with tab3:
    modes = compare("Ship Mode").sort_values("Average days")
    st.success(f"👉 Shortest average: **{modes.iloc[0]['Ship Mode']}**. "
               f"Fewest late: **{modes.loc[modes['Late %'].idxmin(), 'Ship Mode']}**.")
    left, right = st.columns(2)
    left.plotly_chart(px.bar(modes, x="Ship Mode", y="Average days", color="Ship Mode", text_auto=True))
    right.plotly_chart(px.bar(modes, x="Ship Mode", y="Late %", color="Ship Mode", text_auto=True))
    st.subheader("Change over time")
    monthly = df.assign(Month=df["Order Date"].dt.to_period("M").dt.to_timestamp())
    monthly = monthly.groupby(["Month", "Ship Mode"], as_index=False)["Lead Time"].mean()
    st.plotly_chart(px.line(monthly, x="Month", y="Lead Time", color="Ship Mode", markers=True,
                            labels={"Lead Time": "Average days"}))

# ---------- State details ----------
with tab4:
    state = st.selectbox("Choose a state", sorted(df["State/Province"].unique()))
    detail = df[df["State/Province"] == state]
    a, b, c = st.columns(3)
    a.metric("Orders", detail["Order ID"].nunique())
    b.metric("Average days", f"{detail['Lead Time'].mean():.0f}")
    c.metric("Late", f"{detail['Late'].mean():.0%}")

    all_orders = detail.sort_values("Lead Time", ascending=False).drop_duplicates("Order ID")
    most = min(50, len(all_orders))
    count = st.slider("How many orders to show", 1, most, min(10, most)) if most > 1 else 1
    st.subheader(f"{count} longest-waiting orders")
    st.caption("Each bar starts on the order date and ends on the ship date.")
    fig = px.timeline(all_orders.head(count), x_start="Order Date", x_end="Ship Date",
                      y="Order ID", color="Ship Mode")
    fig.update_layout(height=max(400, count * 25))
    st.plotly_chart(fig)

    with st.expander(f"See all {len(all_orders)} orders for {state}"):
        st.dataframe(all_orders[["Order ID", "Order Date", "Ship Date", "Lead Time", "Ship Mode"]],
                     hide_index=True)