import os
import pandas as pd
from config import CLEAN_FILE

def route_summary(df, place, threshold):
    data = df.assign(Delayed=df["Lead Time"] > threshold)
    out = data.groupby(["Factory", place]).agg(
        Shipments=("Order ID", "nunique"),
        Avg_Lead_Time=("Lead Time", "mean"),
        Variability=("Lead Time", "std"),
        Delay_Pct=("Delayed", "mean"),
    ).reset_index()
    out["Delay_Pct"] *= 100
    # 100 = fastest route, 0 = slowest route
    slowest, fastest = out["Avg_Lead_Time"].max(), out["Avg_Lead_Time"].min()
    spread = (slowest - fastest) or 1
    out["Efficiency_Score"] = (slowest - out["Avg_Lead_Time"]) / spread * 100
    return out.sort_values("Avg_Lead_Time").round(2)

if __name__ == "__main__":
    df = pd.read_csv(CLEAN_FILE)
    threshold = df["Lead Time"].quantile(0.75)  # slower than 75% = delayed
    os.makedirs("reports", exist_ok=True)

    states = route_summary(df, "State/Province", threshold)
    regions = route_summary(df, "Region", threshold)

    # rank only routes with enough shipments to be reliable
    ranked = states[states["Shipments"] >= 10]

    states.to_csv("reports/state_routes.csv", index=False)
    regions.to_csv("reports/region_routes.csv", index=False)

    print("Delay threshold (days):", threshold)
    print("Routes:", len(states), "| with 10+ shipments:", len(ranked))
    print("\nTOP 10\n", ranked.head(10).to_string(index=False))
    print("\nBOTTOM 10\n", ranked.tail(10).iloc[::-1].to_string(index=False))