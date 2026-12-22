-- Net sales for each month of the business year (1 = December ... 12 = November).
SELECT d.FiscalMonthNo AS month_no, SUM(f.LineAmount) AS net_sales
FROM FactSales f
JOIN DimDate d ON d.Date = f.Date
WHERE (:fy IS NULL OR d.FiscalYear = :fy)
  AND (:country IS NULL OR f.Country = :country)
GROUP BY d.FiscalMonthNo
ORDER BY d.FiscalMonthNo;
