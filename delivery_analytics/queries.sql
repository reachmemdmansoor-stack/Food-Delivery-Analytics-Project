-- Compatible with SQLite and MySQL. Run against the generated database.
-- Amounts are in source currency units. Revenue covers delivered orders with known amounts.
SELECT COUNT(*) AS total_orders,
       SUM(CASE WHEN order_status = 'Cancelled' THEN 1 ELSE 0 END) AS cancelled,
       1.0 * SUM(CASE WHEN order_status = 'Cancelled' THEN 1 ELSE 0 END) / COUNT(*) AS cancellation_rate,
       SUM(CASE WHEN order_status = 'Delivered' THEN final_amount END) AS revenue,
       AVG(CASE WHEN order_status = 'Delivered' THEN final_amount END) AS average_order_value,
       1.0 * COUNT(CASE WHEN order_status = 'Delivered' THEN final_amount END)
         / NULLIF(COUNT(CASE WHEN order_status = 'Delivered' THEN 1 END), 0) AS amount_coverage
FROM order_details;

-- Revenue-weighted estimated margin on orders with known amount and margin.
SELECT SUM(final_amount * margin_ratio) AS estimated_profit,
       SUM(final_amount * margin_ratio) / NULLIF(SUM(final_amount), 0) AS estimated_margin
FROM order_details
WHERE order_status = 'Delivered' AND final_amount IS NOT NULL AND margin_ratio IS NOT NULL;

SELECT customer_id, COUNT(*) AS delivered_orders, SUM(final_amount) AS known_spend
FROM order_details WHERE order_status = 'Delivered' AND final_amount IS NOT NULL
GROUP BY customer_id ORDER BY known_spend DESC LIMIT 10;

SELECT CASE WHEN age IS NULL THEN 'Unknown' WHEN age < 18 THEN '0-17'
            WHEN age < 25 THEN '18-24' WHEN age < 35 THEN '25-34'
            WHEN age < 45 THEN '35-44' WHEN age < 55 THEN '45-54' ELSE '55-100' END AS age_group,
       COUNT(*) AS orders, AVG(final_amount) AS average_order_value
FROM order_details WHERE order_status = 'Delivered' GROUP BY age_group;

SELECT CASE WHEN order_date IS NULL THEN 'Unknown'
            WHEN strftime('%w', order_date) IN ('0','6') THEN 'Weekend' ELSE 'Weekday' END AS day_type,
       COUNT(*) AS orders
FROM order_details GROUP BY day_type;
-- The preceding day-type query uses SQLite strftime. MySQL equivalent follows.
-- SELECT CASE WHEN order_date IS NULL THEN 'Unknown'
--   WHEN DAYOFWEEK(order_date) IN (1,7) THEN 'Weekend' ELSE 'Weekday' END AS day_type,
--   COUNT(*) AS orders FROM order_details GROUP BY day_type;

SELECT SUBSTR(order_date, 1, 7) AS month, COUNT(final_amount) AS known_orders,
       SUM(final_amount) AS revenue
FROM order_details WHERE order_status = 'Delivered' AND order_date IS NOT NULL
GROUP BY SUBSTR(order_date, 1, 7) ORDER BY month;

SELECT city, COUNT(final_amount) AS known_orders, SUM(final_amount) AS revenue
FROM order_details WHERE order_status = 'Delivered' GROUP BY city ORDER BY revenue DESC;
SELECT cuisine, COUNT(final_amount) AS known_orders, SUM(final_amount) AS revenue
FROM order_details WHERE order_status = 'Delivered' GROUP BY cuisine ORDER BY revenue DESC;

SELECT CASE WHEN order_value IS NULL OR order_value <= 0 OR discount IS NULL THEN 'Unknown'
            WHEN discount = 0 THEN 'None' WHEN discount / order_value < 0.1 THEN 'Under 10%'
            WHEN discount / order_value < 0.2 THEN '10-under 20%' ELSE '20% or more' END AS discount_band,
       COUNT(*) AS orders, AVG(final_amount * margin_ratio) AS mean_estimated_profit
FROM order_details WHERE order_status = 'Delivered' GROUP BY discount_band;

SELECT city, COUNT(delivery_minutes) AS observations, AVG(delivery_minutes) AS mean_minutes
FROM order_details WHERE order_status = 'Delivered' GROUP BY city ORDER BY mean_minutes DESC;

SELECT CASE WHEN distance_km IS NULL THEN 'Unknown' WHEN distance_km <= 2 THEN '0-2'
            WHEN distance_km <= 5 THEN '2-5' WHEN distance_km <= 10 THEN '5-10'
            WHEN distance_km <= 20 THEN '10-20' ELSE '20+' END AS distance_band,
       COUNT(*) AS orders, AVG(delivery_minutes) AS mean_minutes, AVG(delivery_rating) AS mean_rating
FROM order_details WHERE order_status = 'Delivered' GROUP BY distance_band;

SELECT restaurant_id, COUNT(restaurant_rating) AS ratings, AVG(restaurant_rating) AS mean_rating
FROM order_details WHERE order_status = 'Delivered'
GROUP BY restaurant_id HAVING COUNT(restaurant_rating) >= 50 ORDER BY mean_rating DESC LIMIT 10;

SELECT restaurant_id, COUNT(*) AS orders,
       1.0 * SUM(CASE WHEN order_status = 'Cancelled' THEN 1 ELSE 0 END) / COUNT(*) AS cancellation_rate
FROM order_details GROUP BY restaurant_id HAVING COUNT(*) >= 50
ORDER BY cancellation_rate DESC LIMIT 10;

SELECT cuisine, COUNT(*) AS orders, AVG(restaurant_rating) AS mean_rating,
       1.0 * SUM(CASE WHEN order_status = 'Cancelled' THEN 1 ELSE 0 END) / COUNT(*) AS cancellation_rate
FROM order_details GROUP BY cuisine ORDER BY orders DESC;

SELECT peak_hour, COUNT(*) AS orders FROM order_details GROUP BY peak_hour;
SELECT payment_mode, COUNT(*) AS orders FROM order_details GROUP BY payment_mode ORDER BY orders DESC;
SELECT cancellation_reason, COUNT(*) AS orders FROM order_details
WHERE order_status = 'Cancelled' GROUP BY cancellation_reason ORDER BY orders DESC;
