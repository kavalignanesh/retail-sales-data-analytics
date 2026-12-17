-- Monthly revenue and distinct order count
SELECT substr(order_date, 1, 7) AS order_month,
       ROUND(SUM(revenue), 2) AS revenue,
       COUNT(DISTINCT order_id) AS orders
FROM sales
GROUP BY order_month
ORDER BY order_month;

-- Category revenue using the product dimension
SELECT p.category,
       ROUND(SUM(s.revenue), 2) AS revenue,
       SUM(s.quantity) AS units,
       COUNT(DISTINCT s.order_id) AS orders
FROM sales AS s
JOIN products AS p ON p.product_id = s.product_id
GROUP BY p.category
ORDER BY revenue DESC;

-- Regional revenue with customer counts
SELECT s.region,
       ROUND(SUM(s.revenue), 2) AS revenue,
       COUNT(DISTINCT s.order_id) AS orders,
       COUNT(DISTINCT c.customer_id) AS customers
FROM sales AS s
JOIN customers AS c ON c.customer_id = s.customer_id
GROUP BY s.region
ORDER BY revenue DESC;

-- Top ten customers by revenue
SELECT c.customer_id,
       c.customer_segment,
       ROUND(SUM(s.revenue), 2) AS revenue,
       COUNT(DISTINCT s.order_id) AS orders
FROM sales AS s
JOIN customers AS c ON c.customer_id = s.customer_id
GROUP BY c.customer_id, c.customer_segment
ORDER BY revenue DESC
LIMIT 10;