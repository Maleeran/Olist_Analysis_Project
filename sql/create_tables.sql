-- ============================================
-- Olist 巴西电商数据集 - PostgreSQL 建表脚本
-- ============================================

-- 1. 订单数据集
CREATE TABLE IF NOT EXISTS olist_orders (
    order_id VARCHAR(50) PRIMARY KEY,
    customer_id VARCHAR(50),
    order_status VARCHAR(20),
    order_purchase_timestamp TIMESTAMP,
    order_approved_at TIMESTAMP,
    order_delivered_carrier_date TIMESTAMP,
    order_delivered_customer_date TIMESTAMP,
    order_estimated_delivery_date TIMESTAMP
);

-- 2. 客户数据集
CREATE TABLE IF NOT EXISTS olist_customers (
    customer_id VARCHAR(50) PRIMARY KEY,
    customer_unique_id VARCHAR(50),
    customer_zip_code_prefix VARCHAR(10),
    customer_city VARCHAR(100),
    customer_state VARCHAR(5)
);

-- 3. 地理位置数据集
CREATE TABLE IF NOT EXISTS olist_geolocation (
    geolocation_zip_code_prefix VARCHAR(10),
    geolocation_lat DECIMAL(10, 8),
    geolocation_lng DECIMAL(11, 8),
    geolocation_city VARCHAR(100),
    geolocation_state VARCHAR(5)
);

-- 4. 订单商品数据集
CREATE TABLE IF NOT EXISTS olist_order_items (
    order_id VARCHAR(50),
    order_item_id INTEGER,
    product_id VARCHAR(50),
    seller_id VARCHAR(50),
    shipping_limit_date TIMESTAMP,
    price DECIMAL(10, 2),
    freight_value DECIMAL(10, 2),
    PRIMARY KEY (order_id, order_item_id)
);

-- 5. 产品数据集
CREATE TABLE IF NOT EXISTS olist_products (
    product_id VARCHAR(50) PRIMARY KEY,
    product_category_name VARCHAR(100),
    product_name_lenght INTEGER,
    product_description_lenght INTEGER,
    product_photos_qty INTEGER,
    product_weight_g INTEGER,
    product_length_cm INTEGER,
    product_height_cm INTEGER,
    product_width_cm INTEGER
);

-- 6. 卖家数据集
CREATE TABLE IF NOT EXISTS olist_sellers (
    seller_id VARCHAR(50) PRIMARY KEY,
    seller_zip_code_prefix VARCHAR(10),
    seller_city VARCHAR(100),
    seller_state VARCHAR(5)
);

-- 7. 订单评价数据集
CREATE TABLE IF NOT EXISTS olist_order_reviews (
    review_id VARCHAR(50) PRIMARY KEY,
    order_id VARCHAR(50),
    review_score INTEGER,
    review_comment_title VARCHAR(500),
    review_comment_message TEXT,
    review_creation_date TIMESTAMP,
    review_answer_timestamp TIMESTAMP
);

-- 8. 订单支付数据集
CREATE TABLE IF NOT EXISTS olist_order_payments (
    order_id VARCHAR(50),
    payment_sequential INTEGER,
    payment_type VARCHAR(20),
    payment_installments INTEGER,
    payment_value DECIMAL(10, 2),
    PRIMARY KEY (order_id, payment_sequential)
);

-- 9. 产品分类翻译表
CREATE TABLE IF NOT EXISTS olist_product_category_name_translation (
    product_category_name VARCHAR(100) PRIMARY KEY,
    product_category_name_english VARCHAR(100)
);

-- 创建索引以提升查询性能
CREATE INDEX IF NOT EXISTS idx_orders_customer_id ON olist_orders(customer_id);
CREATE INDEX IF NOT EXISTS idx_orders_status ON olist_orders(order_status);
CREATE INDEX IF NOT EXISTS idx_orders_purchase_timestamp ON olist_orders(order_purchase_timestamp);
CREATE INDEX IF NOT EXISTS idx_order_items_product_id ON olist_order_items(product_id);
CREATE INDEX IF NOT EXISTS idx_order_items_seller_id ON olist_order_items(seller_id);
CREATE INDEX IF NOT EXISTS idx_order_reviews_order_id ON olist_order_reviews(order_id);
CREATE INDEX IF NOT EXISTS idx_order_payments_order_id ON olist_order_payments(order_id);

COMMENT ON TABLE olist_orders IS '订单主表，包含订单状态和时间戳信息';
COMMENT ON TABLE olist_customers IS '客户信息表，包含客户地理位置信息';
COMMENT ON TABLE olist_geolocation IS '地理位置表，包含邮政编码对应的经纬度';
COMMENT ON TABLE olist_order_items IS '订单商品明细表，包含价格和运费信息';
COMMENT ON TABLE olist_products IS '产品信息表，包含产品属性和分类';
COMMENT ON TABLE olist_sellers IS '卖家信息表';
COMMENT ON TABLE olist_order_reviews IS '订单评价表，包含评分和评论内容';
COMMENT ON TABLE olist_order_payments IS '订单支付表，包含支付方式和金额';
COMMENT ON TABLE olist_product_category_name_translation IS '产品分类英葡文翻译表';
