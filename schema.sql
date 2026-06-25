CREATE DATABASE IF NOT EXISTS superstore_analytics;
USE superstore_analytics;

CREATE TABLE IF NOT EXISTS superstore_sales (
    row_id INT PRIMARY KEY,
    order_id VARCHAR(30), order_date DATE, ship_date DATE, ship_mode VARCHAR(40),
    customer_id VARCHAR(30), customer VARCHAR(120), segment VARCHAR(40),
    country VARCHAR(80), city VARCHAR(80), state VARCHAR(80), postal_code VARCHAR(20), region VARCHAR(40),
    product_id VARCHAR(40), category VARCHAR(60), sub_category VARCHAR(60), product VARCHAR(255),
    sales DECIMAL(12,2), quantity INT, discount DECIMAL(6,4), profit DECIMAL(12,2)
);
