"""Clean the raw Excel file and save a star schema (1 fact table + 4 dimension tables).

Run from the project folder:  python scripts/01_prepare_data.py
"""
import pandas as pd

RAW = "data/raw/online_retail_II.xlsx"
OUT = "data/clean/"
log = []


def step(name, df):
    """Remember the row count after each cleaning step."""
    removed = log[-1]["rows_after"] - len(df) if log else 0
    log.append({"step": name, "rows_after": len(df), "rows_removed": removed})
    print(f"{name}: {len(df):,} rows ({removed:,} removed)")
    return df


# --- Load both yearly sheets ---------------------------------------------------
sheets = pd.read_excel(RAW, sheet_name=None, dtype={"Invoice": str, "StockCode": str})
first, second = sheets.values()
step("Load both sheets", pd.concat([first, second]))

# 1-9 December 2010 is in BOTH sheets. Keep it from the second sheet only.
first = first[first["InvoiceDate"] < second["InvoiceDate"].min()]
df = step("Remove the days that are in both sheets", pd.concat([first, second], ignore_index=True))
df = step("Remove repeated identical lines", df.drop_duplicates())

# --- Keep real product lines ----------------------------------------------------
df["StockCode"] = df["StockCode"].str.strip().str.upper()
is_product = df["StockCode"].str.match(r"^(\d{5}|DCGS|PADS$|SP1002$)")
df = step("Remove postage, fees, vouchers, tests and manual entries", df[is_product])
df = step("Remove lines with no price (stock corrections)", df[df["Price"] > 0]).copy()

# --- Tidy the values --------------------------------------------------------------
df["LineType"] = df["Quantity"].gt(0).map({True: "Sale", False: "Return"})
df["LineAmount"] = (df["Quantity"] * df["Price"]).round(2)
df["Date"] = df["InvoiceDate"].dt.normalize()
df["CustomerID"] = df["Customer ID"].fillna(0).astype(int)      # 0 = no customer recorded
df["Country"] = df["Country"].str.strip().replace(
    {"EIRE": "Ireland", "RSA": "South Africa", "Korea": "South Korea"})

# --- Dimension: product (one name per code: the most common one) -------------------
names = df.dropna(subset=["Description"]).groupby("StockCode")["Description"]
product = names.agg(lambda s: " ".join(str(s.mode().iloc[0]).split()).capitalize())
product = product.rename("Product").rename_axis("StockCode").reset_index()

# --- Dimension: country --------------------------------------------------------------
country = pd.DataFrame({"Country": sorted(df["Country"].unique())})
country["Market"] = country["Country"].eq("United Kingdom").map({True: "UK", False: "International"})

# --- Dimension: customer, with a simple segment ---------------------------------------
last_day = df["Date"].max()
sales = df[(df["LineType"] == "Sale") & (df["CustomerID"] != 0)]
customer = sales.groupby("CustomerID").agg(
    FirstPurchase=("Date", "min"), LastPurchase=("Date", "max"), Orders=("Invoice", "nunique"))
customer = customer.reindex(sorted(df["CustomerID"].unique()))
days_since = (last_day - customer["LastPurchase"]).dt.days


def segment(orders, days):
    if pd.isna(orders):
        return "Returns only"
    if orders == 1:
        return "One-time"
    if days <= 90:
        return "Active repeat"
    if days <= 365:
        return "At risk"
    return "Lost repeat"


customer["Segment"] = [segment(o, d) for o, d in zip(customer["Orders"], days_since)]
customer.loc[0, "Segment"] = "No customer ID"
customer["Orders"] = customer["Orders"].fillna(0).astype(int)
customer = customer.reset_index()

# --- Dimension: date (every day, no gaps). The business year runs December-November ----
date = pd.DataFrame({"Date": pd.date_range("2009-12-01", "2011-12-31")})
fiscal_year = date["Date"].dt.year + (date["Date"].dt.month == 12)
date["FiscalYear"] = "FY" + fiscal_year.astype(str)
date["FiscalMonthNo"] = date["Date"].dt.month % 12 + 1            # Dec = 1 ... Nov = 12
date["MonthName"] = date["Date"].dt.strftime("%b")

# --- Fact table --------------------------------------------------------------------------
fact = df[["Invoice", "Date", "StockCode", "CustomerID", "Country", "LineType",
           "Quantity", "Price", "LineAmount"]].rename(columns={"Price": "UnitPrice"})

# --- Checks: every key must exist once in its dimension -----------------------------------
for dim, key in [(product, "StockCode"), (country, "Country"), (customer, "CustomerID"), (date, "Date")]:
    assert dim[key].is_unique, f"{key} is repeated in its dimension"
    assert fact[key].isin(dim[key]).all(), f"{key} in the fact table has no match"
assert not fact.isna().any().any()
assert fact.groupby("Invoice")["Country"].nunique().max() == 1
assert ((fact["LineAmount"] > 0) == (fact["LineType"] == "Sale")).mean() > 0.9999

for name, table in {"FactSales": fact, "DimProduct": product, "DimCountry": country,
                    "DimCustomer": customer, "DimDate": date}.items():
    table.to_csv(f"{OUT}{name}.csv", index=False, date_format="%Y-%m-%d")
    print(f"Saved {name}: {len(table):,} rows")
pd.DataFrame(log).to_csv(OUT + "cleaning_log.csv", index=False)
