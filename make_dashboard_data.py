import pandas as pd

columns = ["Order ID", "Order Date", "Ship Date", "Lead Time",
           "Factory", "Region", "State/Province", "Ship Mode"]
df = pd.read_csv("data/cleaned.csv", usecols=columns)
df.to_csv("data/dashboard_data.csv", index=False)
print("Saved", len(df), "rows")