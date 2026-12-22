# Interview Notes: Online Retail II Power BI Project

Only claim what you can explain yourself. For result numbers, see `README.md`.

## 1. 30-second summary

"I built a Power BI sales dashboard on the UCI Online Retail II data, from a UK online gift shop, covering December 2009 to 9 December 2011. The two yearly Excel sheets overlap for 1 to 9 December 2010, so I kept only one copy. I cleaned the data in Python and built a star schema: one sales fact table and four dimension tables. The report has KPI cards, a monthly trend against last year, top products, top countries outside the UK, customer segments, and slicers for business year and country. I used AI assistance to help build it. I can explain the model, each measure, and why I made each choice."

## 2. The main measures

| Measure | What it means | Why it is written this way |
|---|---|---|
| Net Sales | Sales minus returns. | `SUM(FactSales[LineAmount])`. Return lines are already negative, so one sum gives the net total. |
| Gross Sales | Sale lines only, before returns. | `CALCULATE` changes the filter to "Sale" lines before summing. |
| Returns Value | Money returned, as a positive number. | Negated, so the figure reads easily. |
| Orders | Distinct invoices with a sale line. | `DISTINCTCOUNT` counts each invoice once, not each line. |
| Average Order Value | Gross sales per order. | `DIVIDE` avoids errors when there are no orders. |
| Return Rate | Share of gross sales returned. | A ratio, so `DIVIDE` guards against zero. |
| Net Sales Last Year | Net sales for the same dates a year earlier. | `SAMEPERIODLASTYEAR` needs a continuous date table. |
| YoY Growth | Percent change against last year. | `HASONEVALUE` keeps it blank unless one business year is selected, because growth across all years together has no meaning. |
| Customers | Known customers who bought something. | Leaves out CustomerID 0, which means "not recorded". |
| International Net Sales | Net sales outside the UK. | `KEEPFILTERS` adds the "International" rule to any filter already on `Market` instead of replacing it. |

## 3. Likely interview questions

**Q1. What is a star schema?**
One central fact table (FactSales, one row per invoice line) surrounded by dimension tables (date, product, customer, country). It is simple to filter.

**Q2. Calculated column or measure?**
A column is computed per row and stored. A measure is computed when a visual asks for it, and it responds to filters. `Net Sales` is a measure. I have no calculated columns: `LineAmount` (quantity x price) was made in Python before loading.

**Q3. What is filter context?**
The filters applied to a number: slicers, rows, columns. The same measure gives different results in different cells because each cell has a different filter context.

**Q4. What does CALCULATE do?**
It evaluates an expression with a changed filter context. In `Gross Sales`, it keeps only "Sale" lines before summing.

**Q5. Why DIVIDE instead of `/`?**
`DIVIDE` returns blank when the denominator is zero, instead of an error.

**Q6. Why a date table?**
Time functions need a continuous, marked date column. DimDate has every day with no gaps.

**Q7. Why a December-to-November business year?**
The data starts in December 2009. With this year, FY2010 and FY2011 are both complete 12-month years. FY2012 has only 9 days, so it is partial.

**Q8. What do relationship direction and cardinality mean?**
Each link is many-to-one from the fact table to a dimension. Many sale lines match one product. The filter flows one way, from dimension to fact.

**Q9. Import mode and refresh?**
Import mode copies data into the Power BI file. Refresh reloads it from the source. DirectQuery asks the source each time instead. My report uses import mode, because the data is a fixed set of CSV files and import is fast.

**Q10. How did you handle duplicates and data quality?**
- The overlap (1 to 9 December 2010) would double count 22,523 rows if both sheets were joined blindly. The script keeps one copy.
- Exact repeated lines are removed.
- Postage, fees, vouchers, tests and manual entries are removed. Stock corrections with no price are removed.
- Lines with no Customer ID become CustomerID 0. Sales stay complete, but customer counts are not.

## 4. Limitations to admit

- **Customer counts are incomplete.** Lines with no Customer ID are grouped as "No customer ID".
- **Revenue, not profit.** The data has no cost figures.
- **Return rate is a value ratio.** Returns are not matched to original orders.
- **Segment rules are my own choice.** The 90 and 365 day cut-offs are not an industry standard.
- **FY2012 is a 9-day partial year.** Do not compare it with full years.
- **One UK retailer.** Results do not show general retail patterns.
- **One huge cancelled order.** On 9 December 2011 an order of £168,469.60 was cancelled 12 minutes later. It makes the FY2012 return rate look very high.
