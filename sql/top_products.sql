-- Top 10 products by net sales (sales minus returns).
SELECT p.Product AS product, SUM(f.LineAmount) AS net_sales
FROM FactSales f
JOIN DimDate d    ON d.Date = f.Date
JOIN DimProduct p ON p.StockCode = f.StockCode
WHERE (:fy IS NULL OR d.FiscalYear = :fy)
  AND (:country IS NULL OR f.Country = :country)
GROUP BY f.StockCode, p.Product
ORDER BY net_sales DESC
LIMIT 10;
