SELECT 
    DATE_FORMAT(invoice_date, '%Y-%m') AS periode,
    CASE 
        WHEN price < 250000000 THEN 'LOW'
        WHEN price BETWEEN 250000000 AND 400000000 THEN 'MEDIUM'
        WHEN price > 400000000 THEN 'HIGH'
    END AS class,
    model,
    SUM(price) AS total
FROM sales_clean
GROUP BY 1, 2, 3;