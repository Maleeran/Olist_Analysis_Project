-- ============================================
-- 数据清洗与特征工程 SQL 脚本
-- ============================================

-- 1. 创建订单宽表（包含物流时效、是否延迟等特征）
CREATE TABLE IF NOT EXISTS order_features AS
SELECT 
    o.order_id,
    o.customer_id,
    o.order_status,
    o.order_purchase_timestamp,
    o.order_approved_at,
    o.order_delivered_carrier_date,
    o.order_delivered_customer_date,
    o.order_estimated_delivery_date,
    
    -- 物流时效计算（天）
    EXTRACT(DAY FROM (o.order_delivered_customer_date - o.order_purchase_timestamp)) AS delivery_time_days,
    
    -- 预计与实际交付差异（天）
    EXTRACT(DAY FROM (o.order_delivered_customer_date - o.order_estimated_delivery_date)) AS delivery_delay_days,
    
    -- 是否延迟交付
    CASE 
        WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date THEN 1
        ELSE 0
    END AS is_delayed,
    
    -- 订单处理时间（从购买到批准，小时）
    EXTRACT(HOUR FROM (o.order_approved_at - o.order_purchase_timestamp)) AS approval_time_hours,
    
    -- 年份和月份提取
    EXTRACT(YEAR FROM o.order_purchase_timestamp) AS order_year,
    EXTRACT(MONTH FROM o.order_purchase_timestamp) AS order_month,
    TO_CHAR(o.order_purchase_timestamp, 'YYYY-MM') AS order_year_month
    
FROM olist_orders o
WHERE o.order_status = 'delivered';  -- 只分析已完成的订单

-- 2. 创建 RFM 特征表
CREATE TABLE IF NOT EXISTS customer_rfm AS
WITH customer_transactions AS (
    SELECT 
        o.customer_id,
        o.order_id,
        o.order_purchase_timestamp,
        oi.price,
        oi.freight_value,
        (oi.price + oi.freight_value) AS total_value
    FROM olist_orders o
    JOIN olist_order_items oi ON o.order_id = oi.order_id
    WHERE o.order_status = 'delivered'
),
rfm_calculation AS (
    SELECT 
        customer_id,
        -- Recency: 距离最后一次购买的天数（以数据集中最新日期为基准）
        EXTRACT(DAY FROM (MAX(order_purchase_timestamp) - MAX(order_purchase_timestamp))) AS recency_dummy,
        -- Frequency: 购买次数
        COUNT(DISTINCT order_id) AS frequency,
        -- Monetary: 总消费金额
        SUM(total_value) AS monetary,
        -- 平均订单价值
        AVG(total_value) AS avg_order_value,
        -- 首次购买时间
        MIN(order_purchase_timestamp) AS first_purchase_date,
        -- 最近一次购买时间
        MAX(order_purchase_timestamp) AS last_purchase_date,
        -- 购买时间跨度（天）
        EXTRACT(DAY FROM (MAX(order_purchase_timestamp) - MIN(order_purchase_timestamp))) AS customer_lifetime_days
    FROM customer_transactions
    GROUP BY customer_id
)
SELECT 
    r.*,
    c.customer_unique_id,
    c.customer_city,
    c.customer_state,
    c.customer_zip_code_prefix
FROM rfm_calculation r
JOIN olist_customers c ON r.customer_id = c.customer_id;

-- 3. 创建产品性能分析表
CREATE TABLE IF NOT EXISTS product_performance AS
SELECT 
    p.product_id,
    p.product_category_name,
    pct.product_category_name_english,
    COUNT(DISTINCT oi.order_id) AS total_orders,
    COUNT(oi.order_item_id) AS total_items_sold,
    SUM(oi.price) AS total_revenue,
    AVG(oi.price) AS avg_price,
    AVG(oi.freight_value) AS avg_freight,
    AVG(r.review_score) AS avg_review_score,
    COUNT(r.review_id) AS total_reviews,
    p.product_weight_g,
    p.product_photos_qty
FROM olist_products p
LEFT JOIN olist_product_category_name_translation pct 
    ON p.product_category_name = pct.product_category_name
JOIN olist_order_items oi ON p.product_id = oi.product_id
LEFT JOIN olist_orders o ON oi.order_id = o.order_id AND o.order_status = 'delivered'
LEFT JOIN olist_order_reviews r ON o.order_id = r.order_id
GROUP BY p.product_id, p.product_category_name, pct.product_category_name_english,
         p.product_weight_g, p.product_photos_qty;

-- 4. 创建卖家绩效表
CREATE TABLE IF NOT EXISTS seller_performance AS
SELECT 
    s.seller_id,
    s.seller_city,
    s.seller_state,
    COUNT(DISTINCT oi.order_id) AS total_orders,
    SUM(oi.price) AS total_revenue,
    AVG(oi.price) AS avg_product_price,
    AVG(oi.freight_value) AS avg_shipping_cost,
    AVG(r.review_score) AS avg_review_score,
    COUNT(r.review_id) AS total_reviews,
    AVG(EXTRACT(DAY FROM (o.order_delivered_customer_date - o.order_purchase_timestamp))) AS avg_delivery_days
FROM olist_sellers s
JOIN olist_order_items oi ON s.seller_id = oi.seller_id
JOIN olist_orders o ON oi.order_id = o.order_id AND o.order_status = 'delivered'
LEFT JOIN olist_order_reviews r ON o.order_id = r.order_id
GROUP BY s.seller_id, s.seller_city, s.seller_state;

-- 5. 创建用户评价特征表（用于机器学习）
CREATE TABLE IF NOT EXISTS user_review_features AS
SELECT 
    o.customer_id,
    COUNT(r.review_id) AS total_reviews_given,
    AVG(r.review_score) AS avg_review_score,
    MIN(r.review_score) AS min_review_score,
    MAX(r.review_score) AS max_review_score,
    STDDEV(r.review_score) AS review_score_stddev,
    -- 最近一次评分
    FIRST_VALUE(r.review_score) OVER (
        PARTITION BY o.customer_id 
        ORDER BY r.review_creation_date DESC
    ) AS latest_review_score,
    -- 评论中是否有文字反馈
    SUM(CASE WHEN r.review_comment_message IS NOT NULL THEN 1 ELSE 0 END) AS reviews_with_comments
FROM olist_orders o
JOIN olist_order_reviews r ON o.order_id = r.order_id
WHERE o.order_status = 'delivered'
GROUP BY o.customer_id;

-- 6. 创建机器学习特征宽表
CREATE TABLE IF NOT EXISTS ml_feature_table AS
SELECT 
    r.customer_id,
    r.frequency,
    r.monetary,
    r.avg_order_value,
    r.customer_lifetime_days,
    EXTRACT(DAY FROM (CURRENT_DATE - r.last_purchase_date)) AS days_since_last_purchase,
    urf.total_reviews_given,
    urf.avg_review_score,
    urf.reviews_with_comments,
    -- 目标变量：未来90天是否复购（需要根据实际数据调整逻辑）
    CASE 
        WHEN r.frequency > 1 THEN 1  -- 简化示例：购买超过1次视为活跃用户
        ELSE 0
    END AS is_repeat_customer
FROM customer_rfm r
LEFT JOIN user_review_features urf ON r.customer_id = urf.customer_id;

-- 查看创建的表
SELECT tablename FROM pg_tables WHERE schemaname = 'public' AND tablename LIKE '%features%' OR tablename LIKE '%performance%' OR tablename LIKE '%rfm%';
