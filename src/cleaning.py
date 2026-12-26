import pandas as pd
from config import RAW_FILE, CLEAN_FILE, FACTORY_PRODUCTS

def simplify(name):
    # ignore spaces, punctuation and capitals when matching product names
    return "".join(c for c in str(name).lower() if c.isalnum())

df = pd.read_csv(RAW_FILE, dtype={"Postal Code": str})
start = len(df)

# Dates and lead time
for col in ["Order Date", "Ship Date"]:
    df[col] = pd.to_datetime(df[col], format="%d-%m-%Y", errors="coerce")
df = df.dropna(subset=["Order Date", "Ship Date"]).copy()
df["Lead Time"] = (df["Ship Date"] - df["Order Date"]).dt.days
df = df[df["Lead Time"] >= 0].copy()

# Tidy geographic text
for col in ["Country/Region", "City", "State/Province", "Region"]:
    df[col] = df[col].str.strip()

# Add the factory for each product
lookup = {simplify(p): f for f, items in FACTORY_PRODUCTS.items() for p in items}
df["Factory"] = df["Product Name"].map(lambda p: lookup.get(simplify(p)))

df.to_csv(CLEAN_FILE, index=False)
print("Rows before:", start, "| after:", len(df))
print("Rows without a factory:", df["Factory"].isna().sum())