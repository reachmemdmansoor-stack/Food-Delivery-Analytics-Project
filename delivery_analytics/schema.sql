CREATE TABLE customers (
    customer_id VARCHAR(50) PRIMARY KEY
);
CREATE TABLE customer_profiles (
    profile_id VARCHAR(64) PRIMARY KEY,
    customer_id VARCHAR(50) NOT NULL,
    age INTEGER,
    gender VARCHAR(30),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);
CREATE TABLE restaurants (
    restaurant_id VARCHAR(50) PRIMARY KEY
);
CREATE TABLE restaurant_profiles (
    profile_id VARCHAR(64) PRIMARY KEY,
    restaurant_id VARCHAR(50) NOT NULL,
    restaurant_name VARCHAR(150),
    cuisine VARCHAR(80),
    FOREIGN KEY (restaurant_id) REFERENCES restaurants(restaurant_id)
);
CREATE TABLE orders (
    order_id VARCHAR(50) PRIMARY KEY,
    customer_profile_id VARCHAR(64) NOT NULL,
    restaurant_profile_id VARCHAR(64) NOT NULL,
    city VARCHAR(80),
    area VARCHAR(80),
    order_date DATE,
    peak_hour INTEGER,
    payment_mode VARCHAR(40),
    order_status VARCHAR(20) NOT NULL,
    cancellation_reason VARCHAR(100),
    order_value DECIMAL(14,2),
    discount DECIMAL(14,2),
    final_amount DECIMAL(14,2),
    margin_ratio DECIMAL(10,6),
    FOREIGN KEY (customer_profile_id) REFERENCES customer_profiles(profile_id),
    FOREIGN KEY (restaurant_profile_id) REFERENCES restaurant_profiles(profile_id)
);
CREATE TABLE deliveries (
    order_id VARCHAR(50) PRIMARY KEY,
    partner_id VARCHAR(50),
    distance_km DECIMAL(10,2),
    delivery_minutes DECIMAL(10,2),
    delivery_rating DECIMAL(4,2),
    restaurant_rating DECIMAL(4,2),
    FOREIGN KEY (order_id) REFERENCES orders(order_id)
);
CREATE INDEX idx_orders_date ON orders(order_date);
CREATE INDEX idx_orders_city ON orders(city);
CREATE INDEX idx_orders_status ON orders(order_status);
CREATE VIEW order_details AS
SELECT o.*, cp.customer_id, cp.age, cp.gender, rp.restaurant_id,
       rp.restaurant_name, rp.cuisine, d.partner_id, d.distance_km,
       d.delivery_minutes, d.delivery_rating, d.restaurant_rating
FROM orders o
JOIN customer_profiles cp ON cp.profile_id = o.customer_profile_id
JOIN restaurant_profiles rp ON rp.profile_id = o.restaurant_profile_id
LEFT JOIN deliveries d ON d.order_id = o.order_id;
