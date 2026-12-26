import pandas as pd

df = pd.read_csv("data/Nassau Candy Distributor.csv")

print("Rows, columns:", df.shape)
print("\nColumn types:")
print(df.dtypes)
print("\nMissing values:")
print(df.isna().sum())
print("\nUnique values per column:")
print(df.nunique())
print("\nDuplicate rows:", df.duplicated().sum())

for col in ["Order Date", "Ship Date"]:
    df[col] = pd.to_datetime(df[col], format="%d-%m-%Y", errors="coerce")
    print(f"\n{col}: {df[col].min()} to {df[col].max()}")
    print("Invalid or missing:", df[col].isna().sum())

lead = (df["Ship Date"] - df["Order Date"]).dt.days
print("\nShipping lead time (days):")
print(lead.describe())
print("Negative lead times:", (lead < 0).sum())