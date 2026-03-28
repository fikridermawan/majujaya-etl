SELECT 
    DATE_FORMAT(s.invoice_date, '%Y') AS periode,
    s.vin,
    c.name AS customer_name,
    a.address,
    COUNT(asl.service_ticket) AS count_service,
    CASE 
        WHEN COUNT(asl.service_ticket) > 10 THEN 'HIGH'
        WHEN COUNT(asl.service_ticket) BETWEEN 5 AND 10 THEN 'MED'
        ELSE 'LOW'
    END AS priority
FROM sales_clean s
JOIN customers_clean c ON s.customer_id = c.id
LEFT JOIN customer_addresses_clean a ON c.id = a.customer_id
LEFT JOIN after_sales_clean asl ON s.vin = asl.vin
GROUP BY 1, 2, 3, 4;