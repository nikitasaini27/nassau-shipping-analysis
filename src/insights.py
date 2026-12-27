import pandas as pd
from config import CLEAN_FILE

df = pd.read_csv(CLEAN_FILE)
threshold = df["Lead Time"].quantile(0.75)
df["Delayed"] = df["Lead Time"] > threshold

def summarize(column):
    out = df.groupby(column).agg(
        Shipments=("Order ID", "nunique"),
        Avg_Lead_Time=("Lead Time", "mean"),
        Delay_Pct=("Delayed", "mean"),
        Avg_Sales=("Sales", "mean"),
        Avg_Cost=("Cost", "mean"),
        Avg_Profit=("Gross Profit", "mean"),
    )
    out["Delay_Pct"] *= 100
    return out.round(2)

# 1. Ship mode comparison
modes = summarize("Ship Mode").sort_values("Avg_Lead_Time")
modes.to_csv("reports/ship_modes.csv")
print("SHIP MODES\n", modes.to_string())

# 2. Bottlenecks: busy states that are also slower than average
states = summarize("State/Province")
busy = states["Shipments"] >= states["Shipments"].quantile(0.75)
slow = states["Avg_Lead_Time"] > df["Lead Time"].mean()
bottlenecks = states[busy & slow].sort_values("Avg_Lead_Time", ascending=False)
bottlenecks.to_csv("reports/bottlenecks.csv")
print("\nBOTTLENECK STATES\n", bottlenecks.to_string())