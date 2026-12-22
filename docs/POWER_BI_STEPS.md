# Build the Sales Overview report in Power BI, click by click

One page with 5 cards, 4 charts and 2 slicers. Install **Power BI Desktop** from the Microsoft Store (free). Button names can differ between versions.

## 1. Load the 5 CSV files

1. Open Power BI Desktop and choose **Blank report**.
2. **Home > Get data > Text/CSV**, pick `data/clean/FactSales.csv`.
3. Set **Data Type Detection** to **Based on entire dataset**. Why: by default Power BI reads only 200 rows. If those rows look like numbers, it can guess "number", and later codes such as `85123A` turn into errors.
4. Click **Transform Data**, not Load.
5. Select `Invoice` and `StockCode`, then **Transform > Data Type > Text**. Both contain letters (returns start with `C`), so they must stay text.
6. Check errors and empty values: tick **View > Column quality**, then **View > Column profile > Based on entire data set**.
7. Rename the query to `FactSales`.
8. Repeat steps 2 to 7 for `DimCountry`, `DimCustomer`, `DimDate` and `DimProduct`.
9. Click **Close & Apply**.

## 2. Relationships and settings (Model view)

Click **Model view**. Power BI usually creates these itself. If one is missing, drag the `FactSales` column onto the dimension column.

| From (FactSales) | To (dimension) |
|---|---|
| `Date` | `DimDate[Date]` |
| `StockCode` | `DimProduct[StockCode]` |
| `CustomerID` | `DimCustomer[CustomerID]` |
| `Country` | `DimCountry[Country]` |

Each link must be **Many to one (*:1)** with **Single** direction. Many sales lines match one date, product, customer or country.

Then:

- **Mark as date table:** right-click `DimDate` > **Mark as date table**, choose `Date`.
- **Sort months:** select `MonthName`, then **Column tools > Sort by column > FiscalMonthNo**. Otherwise months sort alphabetically. The business year starts in December.
- **Hide technical columns** (right-click > **Hide**): `FactSales` Date, StockCode, CustomerID, Country; `DimDate` FiscalMonthNo; `DimCustomer` Orders.

## 3. Create the measures

Select `FactSales`, then **Home > New measure**. Paste each formula, press Enter, then set the format in **Measure tools**. Build them in this order.

**3.1 Net Sales**
```DAX
Net Sales = SUM(FactSales[LineAmount])
```
Adds up every line. Returns are negative, so this is sales minus returns. Format: `£#,0`.

**3.2 Gross Sales**
```DAX
Gross Sales = CALCULATE([Net Sales], FactSales[LineType] = "Sale")
```
Net sales from "Sale" lines only. Format: `£#,0`.

**3.3 Returns Value**
```DAX
Returns Value = -CALCULATE([Net Sales], FactSales[LineType] = "Return")
```
Adds up the return lines and flips the sign, so the number shows as positive. Format: `£#,0`.

**3.4 Orders**
```DAX
Orders = CALCULATE(DISTINCTCOUNT(FactSales[Invoice]), FactSales[LineType] = "Sale")
```
Counts unique invoice numbers, so an order with 20 product lines counts once. Format: `#,0`.

**3.5 Average Order Value**
```DAX
Average Order Value = DIVIDE([Gross Sales], [Orders])
```
Gross sales per order. `DIVIDE` returns blank instead of an error when there are no orders. Format: `£#,0.00`.

**3.6 Return Rate**
```DAX
Return Rate = DIVIDE([Returns Value], [Gross Sales])
```
The share of gross sales that came back. Format: `0.0%`.

**3.7 Customers**
```DAX
Customers = CALCULATE(DISTINCTCOUNT(FactSales[CustomerID]), FactSales[LineType] = "Sale", FactSales[CustomerID] <> 0)
```
Counts unique buyers. Customer ID 0 means "no ID", so it is skipped. Format: `#,0`.

**3.8 International Net Sales**
```DAX
International Net Sales = CALCULATE([Net Sales], KEEPFILTERS(DimCountry[Market] = "International"))
```
Net sales outside the UK. `KEEPFILTERS` adds this rule to the filters already there. Without it, picking a country would still work, but a filter on `Market` would be replaced. Format: `£#,0`.

**3.9 Net Sales Last Year**
```DAX
Net Sales Last Year = CALCULATE([Net Sales], SAMEPERIODLASTYEAR(DimDate[Date]))
```
The same net sales, for the same dates one year earlier. Format: `£#,0`.

**3.10 YoY Growth**
```DAX
YoY Growth =
    IF(
        HASONEVALUE(DimDate[FiscalYear]),
        DIVIDE([Net Sales] - [Net Sales Last Year], [Net Sales Last Year])
    )
```
Growth against last year. Blank unless exactly one year is selected. Format: `0.0%`.

## 4. Build the page

**Title:** **Insert > Text box** at the top left: `UK Online Gift Shop: Sales Performance` (20 pt), then `Business year runs December to November. Source: UCI Online Retail II.` (10 pt, grey).

**5 cards** (choose **Card**, drag one measure into **Values**, give it a title in **Format visual**):

| Title | Measure | Note |
|---|---|---|
| Net sales | `Net Sales` | Display units: Auto (shows £9.33M) |
| Growth vs last year | `YoY Growth` | |
| Orders | `Orders` | |
| Average order value | `Average Order Value` | |
| Return rate | `Return Rate` | |

**4 charts:**

| Chart type | Axis / category | Values | Tooltips | Sort and filter |
|---|---|---|---|---|
| Line: "Monthly net sales, compared with last year" | `MonthName` | `Net Sales`, `Net Sales Last Year` | none | Legend on top |
| Bar: "Top 10 countries outside the UK by net sales" | `Country` | `International Net Sales` | `Orders` | Top N 10 by `International Net Sales` |
| Bar: "Top 10 products by net sales" | `Product` | `Net Sales` | `Orders`, `Return Rate` | Top N 10 by `Net Sales` |
| Bar: "Net sales by customer segment" | `Segment` | `Net Sales` | `Customers`, `Orders` | Untick `Returns only` |

Sort every bar chart by its value, descending. Sort the line chart by `MonthName`, ascending.

Colours: this year's line is blue (`#257DE0`), last year's is orange (`#F47230`).

**2 slicers** (choose **Slicer**, then **Format visual > Slicer settings > Style > Dropdown**):

- **Country:** drag `DimCountry` `Country`. Keep multi-select.
- **Business year:** drag `DimDate` `FiscalYear`. Turn on **Selection controls > Single select**, then choose **FY2011**. YoY needs exactly one year. In the **Filters** pane, untick `FY2012`, because it has only 9 days of data.

## 5. Check your numbers

With the slicers set as described, the cards should show:

| Slicer settings | Net sales | YoY | Orders | Avg order value | Return rate | Customers |
|---|---|---|---|---|---|---|
| FY2011, all countries | £9,330,918.60 (card: £9.33M) | 1.9% | 18,957 | £508.14 | 3.1% | 4,293 |
| FY2010, all countries | £9,156,080.89 | blank | 19,743 | £475.95 | 2.6% | 4,239 |
| FY2011 + Germany | £193,774.96 | 11.4% | 426 | £465.63 | 2.3% | 93 |

YoY is blank for FY2010 because the data has no earlier year. If a number differs, recheck steps 2 and 3.

## 6. Save

**File > Save as** in the `powerbi` folder. Take a screenshot too, because GitHub cannot preview Power BI files.

## Common problems

- **Blank visuals after opening the `.pbip`:** click **Home > Refresh** (Refresh now).
- **Data not found, or wrong folder:** the project reads its files through a parameter called `DataFolder`. Go to **Transform data > Edit parameters** and set it to your `data\clean` folder.
- **Indian commas (1,00,000):** set by Windows regional settings (Digit grouping), not Power BI.
