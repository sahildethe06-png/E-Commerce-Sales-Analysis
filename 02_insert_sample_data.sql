-- Sample dataset: fictional Indian e-commerce business.
USE ecommerce_analytics;

INSERT INTO customers
(first_name,last_name,email,city,state,signup_date) VALUES
('Aarav','Sharma','aarav.sharma@example.com','Pune','Maharashtra','2024-01-10'),
('Diya','Patil','diya.patil@example.com','Mumbai','Maharashtra','2024-01-15'),
('Rohan','Verma','rohan.verma@example.com','Delhi','Delhi','2024-02-02'),
('Ananya','Desai','ananya.desai@example.com','Ahmedabad','Gujarat','2024-02-18'),
('Vivaan','Kulkarni','vivaan.k@example.com','Pune','Maharashtra','2024-03-05'),
('Isha','Mehta','isha.mehta@example.com','Bengaluru','Karnataka','2024-03-22'),
('Kabir','Singh','kabir.singh@example.com','Jaipur','Rajasthan','2024-04-01'),
('Saanvi','Joshi','saanvi.joshi@example.com','Nashik','Maharashtra','2024-04-12'),
('Aditya','Rao','aditya.rao@example.com','Hyderabad','Telangana','2024-05-09'),
('Myra','Shah','myra.shah@example.com','Surat','Gujarat','2024-05-20'),
('Arjun','Nair','arjun.nair@example.com','Kochi','Kerala','2024-06-03'),
('Tara','Gupta','tara.gupta@example.com','Lucknow','Uttar Pradesh','2024-06-19');

INSERT INTO products
(product_name,category,unit_price,stock_quantity) VALUES
('Wireless Mouse','Electronics',799.00,120),
('Mechanical Keyboard','Electronics',2499.00,65),
('Bluetooth Headphones','Electronics',1999.00,80),
('USB-C Hub','Electronics',1499.00,50),
('Office Chair','Furniture',6499.00,25),
('Study Desk','Furniture',8999.00,18),
('Water Bottle','Home & Kitchen',499.00,200),
('Coffee Maker','Home & Kitchen',3299.00,35),
('Running Shoes','Fashion',2999.00,70),
('Backpack','Fashion',1599.00,90),
('Notebook Pack','Stationery',299.00,300),
('Desk Lamp','Home & Kitchen',1199.00,60);

INSERT INTO orders
(customer_id,order_date,order_status,shipping_city,shipping_state) VALUES
(1,'2024-07-02','Delivered','Pune','Maharashtra'),
(2,'2024-07-05','Delivered','Mumbai','Maharashtra'),
(3,'2024-07-11','Shipped','Delhi','Delhi'),
(1,'2024-08-03','Delivered','Pune','Maharashtra'),
(4,'2024-08-15','Delivered','Ahmedabad','Gujarat'),
(5,'2024-08-20','Cancelled','Pune','Maharashtra'),
(6,'2024-09-01','Delivered','Bengaluru','Karnataka'),
(7,'2024-09-12','Processing','Jaipur','Rajasthan'),
(8,'2024-09-25','Delivered','Nashik','Maharashtra'),
(2,'2024-10-04','Delivered','Mumbai','Maharashtra'),
(9,'2024-10-18','Returned','Hyderabad','Telangana'),
(10,'2024-10-22','Delivered','Surat','Gujarat'),
(3,'2024-11-02','Delivered','Delhi','Delhi'),
(11,'2024-11-16','Pending','Kochi','Kerala'),
(5,'2024-11-28','Delivered','Pune','Maharashtra'),
(12,'2024-12-05','Delivered','Lucknow','Uttar Pradesh'),
(6,'2024-12-12','Delivered','Bengaluru','Karnataka'),
(1,'2025-01-08','Delivered','Pune','Maharashtra'),
(4,'2025-01-19','Shipped','Ahmedabad','Gujarat'),
(7,'2025-02-03','Delivered','Jaipur','Rajasthan'),
(8,'2025-02-14','Cancelled','Nashik','Maharashtra'),
(9,'2025-03-01','Delivered','Hyderabad','Telangana'),
(10,'2025-03-17','Delivered','Surat','Gujarat'),
(2,'2025-04-06','Processing','Mumbai','Maharashtra');

INSERT INTO order_items (order_id,product_id,quantity,unit_price) VALUES
(1,1,2,799.00),(1,11,3,299.00),
(2,3,1,1999.00),(2,10,1,1599.00),
(3,2,1,2499.00),(3,4,1,1499.00),
(4,5,1,6499.00),(4,7,2,499.00),
(5,8,1,3299.00),(5,12,2,1199.00),
(6,9,1,2999.00),(6,10,1,1599.00),
(7,3,2,1999.00),(7,1,1,799.00),
(8,6,1,8999.00),
(9,11,5,299.00),(9,7,2,499.00),
(10,2,1,2499.00),(10,3,1,1999.00),
(11,5,1,6499.00),
(12,9,2,2999.00),(12,10,1,1599.00),
(13,4,2,1499.00),(13,1,1,799.00),
(14,8,1,3299.00),
(15,6,1,8999.00),(15,12,1,1199.00),
(16,10,2,1599.00),(16,11,4,299.00),
(17,3,1,1999.00),(17,7,3,499.00),
(18,5,1,6499.00),(18,1,2,799.00),
(19,2,1,2499.00),(19,4,1,1499.00),
(20,9,1,2999.00),(20,11,2,299.00),
(21,8,1,3299.00),
(22,6,1,8999.00),(22,12,2,1199.00),
(23,3,2,1999.00),(23,10,1,1599.00),
(24,1,1,799.00),(24,7,1,499.00);

-- Payments are sample transaction records; cancelled/returned orders may have
-- pending/refunded payment statuses. Revenue analysis should filter order status
-- and/or payment status according to the business definition used.
INSERT INTO payments
(order_id,payment_date,payment_method,payment_status,amount) VALUES
(1,'2024-07-02','UPI','Paid',2495.00),
(2,'2024-07-05','Credit Card','Paid',3598.00),
(3,'2024-07-11','Debit Card','Paid',3998.00),
(4,'2024-08-03','UPI','Paid',7497.00),
(5,'2024-08-15','Net Banking','Paid',5697.00),
(6,'2024-08-20','UPI','Failed',4598.00),
(7,'2024-09-01','Credit Card','Paid',4797.00),
(8,'2024-09-12','UPI','Pending',8999.00),
(9,'2024-09-25','Cash on Delivery','Paid',2493.00),
(10,'2024-10-04','UPI','Paid',4498.00),
(11,'2024-10-18','Credit Card','Refunded',6499.00),
(12,'2024-10-22','Debit Card','Paid',7597.00),
(13,'2024-11-02','UPI','Paid',3797.00),
(14,'2024-11-16','Net Banking','Pending',3299.00),
(15,'2024-11-28','UPI','Paid',10198.00),
(16,'2024-12-05','Cash on Delivery','Paid',4394.00),
(17,'2024-12-12','Credit Card','Paid',3496.00),
(18,'2025-01-08','UPI','Paid',8097.00),
(19,'2025-01-19','Debit Card','Paid',3998.00),
(20,'2025-02-03','UPI','Paid',3597.00),
(21,'2025-02-14','UPI','Failed',3299.00),
(22,'2025-03-01','Net Banking','Paid',11397.00),
(23,'2025-03-17','Credit Card','Paid',5597.00),
(24,'2025-04-06','UPI','Pending',1298.00);
