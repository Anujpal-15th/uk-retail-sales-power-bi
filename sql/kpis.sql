-- Headline numbers for one business year and country.
-- :fy and :country are filters. NULL means "all".
WITH totals AS (
    SELECT
        SUM(CASE WHEN f.LineType = 'Sale'   THEN f.LineAmount ELSE 0 END)  AS gross_sales,
        -SUM(CASE WHEN f.LineType = 'Return' THEN f.LineAmount ELSE 0 END) AS returns_value,
        SUM(f.LineAmount)                                                  AS net_sales,
        COUNT(DISTINCT CASE WHEN f.LineType = 'Sale' THEN f.Invoice END)   AS orders,
        -- CustomerID 0 means "no customer recorded", so it is not counted
        COUNT(DISTINCT CASE WHEN f.LineType = 'Sale' AND f.CustomerID <> 0
                            THEN f.CustomerID END)                         AS customers
    FROM FactSales f
    JOIN DimDate d ON d.Date = f.Date
    WHERE (:fy IS NULL OR d.FiscalYear = :fy)
      AND (:country IS NULL OR f.Country = :country)
)
SELECT
    gross_sales,
    returns_value,
    net_sales,
    orders,
    gross_sales / NULLIF(orders, 0)        AS avg_order_value,
    returns_value / NULLIF(gross_sales, 0) AS return_rate,
    customers
FROM totals;
