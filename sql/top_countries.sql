-- Top 10 countries outside the UK by net sales.
-- There is no country filter here: the chart always shows the full ranking.
SELECT f.Country AS country, SUM(f.LineAmount) AS net_sales
FROM FactSales f
JOIN DimDate d    ON d.Date = f.Date
JOIN DimCountry c ON c.Country = f.Country
WHERE (:fy IS NULL OR d.FiscalYear = :fy)
  AND c.Market = 'International'
GROUP BY f.Country
ORDER BY net_sales DESC
LIMIT 10;
