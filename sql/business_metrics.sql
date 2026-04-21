-- ============================================
-- 业务指标查询 SQL 脚本
-- ============================================

-- 1. 月度销售趋势分析
SELECT 
    TO_CHAR(order_purchase_timestamp, 'YYYY-MM') AS month,
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(DISTINCT customer_id) AS unique_customers,
    SUM(price + freight_value) AS total_revenue,
    AVG(price + freight_value) AS avg_order_value,
    SUM(price) AS total_product_revenue,
    SUM(freight_value) AS total_shipping_revenue
FROM olist_orders o
JOIN olist_order_items oi ON o.order_id = oi.order_id
WHERE o.order_status = 'delivered'
GROUP BY TO_CHAR(order_purchase_timestamp, 'YYYY-MM')
ORDER BY month;

-- 2. 各州销售分布
SELECT 
    c.customer_state,
    COUNT(DISTINCT o.order_id) AS total_orders,
    COUNT(DISTINCT o.customer_id) AS unique_customers,
    SUM(oi.price + oi.freight_value) AS total_revenue,
    AVG(oi.price + oi.freight_value) AS avg_order_value
FROM olist_orders o
JOIN olist_customers c ON o.customer_id = c.customer_id
JOIN olist_order_items oi ON o.order_id = oi.order_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_state
ORDER BY total_revenue DESC;

-- 3. 产品类别销售排名
SELECT 
    pct.product_category_name_english,
    COUNT(DISTINCT oi.order_id) AS total_orders,
    SUM(oi.quantity) AS total_units_sold,
    SUM(oi.price) AS total_revenue,
    AVG(oi.price) AS avg_price,
    AVG(r.review_score) AS avg_rating
FROM olist_order_items oi
JOIN olist_products p ON oi.product_id = p.product_id
LEFT JOIN olist_product_category_name_translation pct ON p.product_category_name = pct.product_category_name
JOIN olist_orders o ON oi.order_id = o.order_id AND o.order_status = 'delivered'
LEFT JOIN olist_order_reviews r ON o.order_id = r.order_id
GROUP BY pct.product_category_name_english
ORDER BY total_revenue DESC
LIMIT 20;

-- 4. 物流时效分析
SELECT 
    CASE 
        WHEN delivery_delay_days < 0 THEN 'Early Delivery'
        WHEN delivery_delay_days = 0 THEN 'On Time'
        WHEN delivery_delay_days BETWEEN 1 AND 3 THEN '1-3 Days Late'
        WHEN delivery_delay_days BETWEEN 4 AND 7 THEN '4-7 Days Late'
        ELSE 'More than 7 Days Late'
    END AS delivery_status,
    COUNT(*) AS order_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER(), 2) AS percentage,
    AVG(review_score) AS avg_review_score
FROM order_features of
LEFT JOIN olist_order_reviews r ON of.order_id = r.order_id
GROUP BY delivery_status
ORDER BY order_count DESC;

-- 5. 支付方式分析
SELECT 
    payment_type,
    COUNT(DISTINCT op.order_id) AS total_orders,
    SUM(op.payment_value) AS total_payment_value,
    AVG(op.payment_installments) AS avg_installments,
    ROUND(AVG(op.payment_value), 2) AS avg_payment_value
FROM olist_order_payments op
JOIN olist_orders o ON op.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY payment_type
ORDER BY total_payment_value DESC;

-- 6. 客户留存率分析（ cohort analysis ）
WITH customer_cohorts AS (
    SELECT 
        customer_id,
        MIN(TO_CHAR(order_purchase_timestamp, 'YYYY-MM')) AS cohort_month,
        TO_CHAR(order_purchase_timestamp, 'YYYY-MM') AS order_month
    FROM olist_orders
    WHERE order_status = 'delivered'
    GROUP BY customer_id, TO_CHAR(order_purchase_timestamp, 'YYYY-MM')
),
cohort_size AS (
    SELECT 
        cohort_month,
        COUNT(DISTINCT customer_id) AS cohort_customers
    FROM customer_cohorts
    GROUP BY cohort_month
),
retention AS (
    SELECT 
        cc.cohort_month,
        cc.order_month,
        COUNT(DISTINCT cc.customer_id) AS active_customers,
        cs.cohort_customers
    FROM customer_cohorts cc
    JOIN cohort_size cs ON cc.cohort_month = cs.cohort_month
    GROUP BY cc.cohort_month, cc.order_month, cs.cohort_customers
)
SELECT 
    cohort_month,
    order_month,
    active_customers,
    cohort_customers,
    ROUND((active_customers::DECIMAL / cohort_customers) * 100, 2) AS retention_rate
FROM retention
ORDER BY cohort_month, order_month;

-- 7. 高价值客户识别（前10%）
SELECT 
    customer_id,
    frequency,
    monetary,
    avg_order_value,
    NTILE(10) OVER (ORDER BY monetary DESC) AS decile
FROM customer_rfm
ORDER BY monetary DESC
LIMIT 100;

-- 8. 卖家绩效排名
SELECT 
    seller_id,
    seller_city,
    seller_state,
    total_orders,
    total_revenue,
    avg_review_score,
    avg_delivery_days
FROM seller_performance
ORDER BY total_revenue DESC
LIMIT 20;
