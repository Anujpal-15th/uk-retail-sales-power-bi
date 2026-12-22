-- Net sales by customer segment. Segments are measured at 9 December 2011.
SELECT c.Segment AS segment, SUM(f.LineAmount) AS net_sales
FROM FactSales f
JOIN DimDate d     ON d.Date = f.Date
JOIN DimCustomer c ON c.CustomerID = f.CustomerID
WHERE (:fy IS NULL OR d.FiscalYear = :fy)
  AND (:country IS NULL OR f.Country = :country)
GROUP BY c.Segment
ORDER BY net_sales DESC;
