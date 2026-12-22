"""Run the SQL files on the clean CSVs and write web/data.js for the dashboard.

Run from the project folder:  python scripts/02_export_web_data.py
"""
import json
import sqlite3
from pathlib import Path

import pandas as pd

CLEAN = Path("data/clean")
YEARS = ["FY2010", "FY2011"]  # the two full business years (FY2012 has only 9 days)

# --- Load only the columns we need into an in-memory database ----------------------
fact = pd.read_csv(CLEAN / "FactSales.csv",
                   usecols=["Invoice", "Date", "StockCode", "CustomerID", "Country", "LineType", "LineAmount"],
                   dtype={"Invoice": "category", "Date": "category", "StockCode": "category",
                          "Country": "category", "LineType": "category", "CustomerID": "int32"})
db = sqlite3.connect(":memory:")
fact.to_sql("FactSales", db, index=False, chunksize=50_000)
for name, columns in {"DimProduct": ["StockCode", "Product"], "DimCountry": ["Country", "Market"],
                      "DimCustomer": ["CustomerID", "Segment"], "DimDate": ["Date", "FiscalYear"]
                      + ["FiscalMonthNo"]}.items():
    pd.read_csv(CLEAN / f"{name}.csv", usecols=columns, dtype={"StockCode": str}).to_sql(name, db, index=False)
db.executescript("""
    CREATE UNIQUE INDEX ix_date ON DimDate(Date);
    CREATE UNIQUE INDEX ix_product ON DimProduct(StockCode);
    CREATE UNIQUE INDEX ix_customer ON DimCustomer(CustomerID);
""")

sql = {path.stem: path.read_text(encoding="utf-8") for path in Path("sql").glob("*.sql")}


def run(name, fy, country=None):
    return db.execute(sql[name], {"fy": fy, "country": country}).fetchall()


# --- The same KPIs again in pandas, to check the SQL --------------------------------
fact["FY"] = fact["Date"].map(dict(db.execute("SELECT Date, FiscalYear FROM DimDate"))).astype(str)


def check_kpis(rows, got, label):
    sale = rows[rows["LineType"] == "Sale"]
    net = rows["LineAmount"].sum()
    gross = sale["LineAmount"].sum()
    returns = gross - net
    orders = sale["Invoice"].nunique()
    customers = sale.loc[sale["CustomerID"] != 0, "CustomerID"].nunique()
    expected = [gross, returns, net, orders, gross / orders if orders else None,
                returns / gross if gross else None, customers]
    for want, have in zip(expected, got):
        ok = want is None and have is None or abs(want - (have or 0)) < 0.01
        assert ok, f"{label}: pandas {want} but SQL {have}"


# --- Run every year x country -------------------------------------------------------
countries = sorted(fact.loc[fact["FY"].isin(YEARS), "Country"].astype(str).unique())
data = {"countries": countries, "views": {}, "topCountries": {}}
for fy in YEARS:
    year_rows = fact[fact["FY"] == fy]
    data["topCountries"][fy] = [[c, round(v)] for c, v in run("top_countries", fy)]
    for country in [None] + countries:
        kpi = list(run("kpis", fy, country)[0])
        rows = year_rows if country is None else year_rows[year_rows["Country"] == country]
        if rows.empty:  # this country had nothing in this year
            continue
        kpi = [0 if v is None and i not in (4, 5) else v for i, v in enumerate(kpi)]
        check_kpis(rows, kpi, f"{fy} {country or 'All'}")
        months = dict(run("monthly_sales", fy, country))
        data["views"][f"{fy}|{country or ''}"] = {
            "kpi": [None if v is None else round(v, 4) for v in kpi],
            "months": [round(months.get(m, 0)) for m in range(1, 13)],
            "products": [[p, round(v)] for p, v in run("top_products", fy, country)],
            "segments": {s: round(v) for s, v in run("customer_segments", fy, country)},
        }
    print(f"{fy} done")

# --- Key findings (all countries, latest full year) ----------------------------------
now, before = data["views"]["FY2011|"], data["views"]["FY2010|"]
net = now["kpi"][2]
change = net / before["kpi"][2] - 1
uk, uk_before = (data["views"][f"{fy}|United Kingdom"]["kpi"][2] for fy in ("FY2011", "FY2010"))
uk_share, uk_change = uk / net, uk / uk_before - 1
intl, intl_before = net - uk, before["kpi"][2] - uk_before
assert abs(uk_change) < 0.005 and intl > intl_before, "the 'growth came from outside the UK' finding no longer holds"
autumn_share = sum(now["months"][9:]) / net  # months 10-12 = Sep, Oct, Nov
repeat_share = now["segments"].get("Active repeat", 0) / net
no_id_share = now["segments"].get("No customer ID", 0) / net
data["findings"] = [
    f"Net sales were £{net / 1e6:.2f}M in FY2011, {'up' if change >= 0 else 'down'} "
    f"{abs(change):.1%} from £{before['kpi'][2] / 1e6:.2f}M in FY2010.",
    f"All growth came from outside the UK: international net sales rose {intl / intl_before - 1:.1%} "
    f"(£{intl_before:,.0f} to £{intl:,.0f}) while the UK was flat ({uk_change:+.2%}). "
    f"The UK still made {uk_share:.0%} of FY2011 net sales, so the business depends heavily on one market.",
    f"September to November made {autumn_share:.0%} of FY2011 net sales "
    f"(an even spread would be 25%).",
    f"Active repeat customers made {repeat_share:.0%} of FY2011 net sales.",
]
data["noIdShare"] = round(no_id_share, 4)

Path("web/data.js").write_text(
    "window.DATA = " + json.dumps(data, separators=(",", ":"), ensure_ascii=False) + ";\n", encoding="utf-8")

for key in ["FY2010|", "FY2011|", "FY2011|United Kingdom", "FY2011|Germany"]:
    view = data["views"][key]
    print(key, dict(zip(["gross", "returns", "net", "orders", "aov", "return_rate", "customers"], view["kpi"])))
print("YoY", change)
print("top products", data["views"]["FY2011|"]["products"][:3])
print("top countries", data["topCountries"]["FY2011"][:3])
print("segments", data["views"]["FY2011|"]["segments"])
print(*data["findings"], sep="\n")
print("data.js bytes", Path("web/data.js").stat().st_size)
