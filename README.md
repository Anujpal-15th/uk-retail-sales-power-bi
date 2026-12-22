# UK Online Gift Shop: Sales Performance

**Goal:** find out if sales are growing, what sells best, which countries matter most, and which customers may be leaving.

**[Open the live dashboard](https://uk-retail-sales-power-bi.vercel.app)**

**Tools:** Power BI (DAX, Power Query), Python, Pandas, SQL (SQLite), HTML and JavaScript, Git

![Power BI report: sales performance for FY2011](web/power_bi_dashboard.png)

## Main findings

The business year runs from December to November, so FY2010 and FY2011 are two complete years.

| Question | Answer |
|---|---|
| Are sales growing? | Slowly. Net sales rose 1.9%, from £9.16M to £9.33M. |
| Why? | Orders fell 4.0% (19,743 to 18,957), but the average order grew 6.8% (£475.95 to £508.14). |
| What is returned? | The return rate rose from 2.56% to 3.13% of gross sales, but one cancelled order of £77,184 caused this. Without it, the rate would be about 2.35%, lower than the year before. |
| Where did growth come from? | Outside the UK. International net sales rose 14.1% (£1.27M to £1.45M), while UK sales were flat (-0.06%). |
| Where are the buyers? | The UK brings 84.5% of FY2011 net sales. The Netherlands is the largest market outside the UK (£271,752). |
| Which customers matter? | Repeat customers who bought in the last 90 days bring £6.91M, or 74% of FY2011 net sales. Repeat customers who have been quiet for 91 to 365 days bring £745,925. |

## Dataset

[Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii), UCI Machine Learning Repository, licensed under CC BY 4.0. It holds 1,067,371 invoice lines from a UK online gift shop, from 1 December 2009 to 9 December 2011.

Citation: Chen, D. (2012). *Online Retail II* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D

## Cleaning steps

| Step | Rows after |
|---|---|
| Load both yearly sheets | 1,067,371 |
| Remove 1-9 December 2010 from the first sheet, because both sheets contain it | 1,044,848 |
| Remove repeated identical lines | 1,033,036 |
| Remove postage, fees, vouchers, tests and manual entries | 1,027,235 |
| Remove lines with no price (stock corrections) | 1,021,272 |

**The overlap matters.** Joining the two sheets without checking counts 22,523 rows twice.

## Data model

A star schema: one fact table and four dimension tables. Each relationship is many-to-one, and filters flow from the dimension to the fact table.

| Table | One row is |
|---|---|
| `FactSales` | one product line on an invoice |
| `DimDate` | one day |
| `DimProduct` | one product |
| `DimCustomer` | one customer, with a segment |
| `DimCountry` | one country |

## Checking the numbers

The same figures were calculated three ways: DAX in Power BI, SQL in SQLite, and Pandas. They match for both years, for the UK and Germany, and for every month and customer segment of FY2011.

## Limitations

- Many lines have no customer ID. Their sales are counted, but customer numbers are not complete.
- There is no cost data, so this shows sales and not profit.
- The segments use my own limits of 90 and 365 days, measured on 9 December 2011.
- Repeated identical lines are treated as errors. Some may be real purchases.
- The data ends on 9 December 2011, so FY2012 has only 9 days and is not shown as a year.

## How to run it

1. Download the dataset from the UCI link and put `online_retail_II.xlsx` in `data/raw/`.
2. From the project folder, run:

```
pip install -r requirements.txt
python scripts/01_prepare_data.py
python scripts/02_export_web_data.py
```

3. To only look at the report, open `powerbi/RetailSales.pbix` in Power BI Desktop. The data is already inside.
   To rebuild it from the text files, open `powerbi/RetailSales.pbip`. In **Transform data > Edit parameters**, set `DataFolder` to your own `data\clean\` folder, with a `\` at the end. Then click **Refresh**.
4. Open `web/index.html` in a browser for the web version.

## Folders

| Folder | Contents |
|---|---|
| `powerbi/` | Power BI project: data model, measures and report page |
| `scripts/` | Python cleaning and export |
| `sql/` | SQL queries behind the web dashboard |
| `web/` | Web version of the dashboard |
| `docs/` | [Steps to rebuild the report](docs/POWER_BI_STEPS.md) and [interview notes](docs/INTERVIEW_NOTES.md) |
