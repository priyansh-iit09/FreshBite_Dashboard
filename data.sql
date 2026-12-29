-- Dummy data for FreshBite Foods (SQLite)

CREATE TABLE sales_reps (
  rep_id INT PRIMARY KEY,
  rep_name VARCHAR(50),
  region VARCHAR(50)
);

CREATE TABLE clients (
  client_id INT PRIMARY KEY,
  client_name VARCHAR(60),
  city VARCHAR(50),
  rep_id INT,
  credit_days INT,
  FOREIGN KEY (rep_id) REFERENCES sales_reps(rep_id)
);

CREATE TABLE products (
  product_id INT PRIMARY KEY,
  product_name VARCHAR(50),
  category VARCHAR(30),
  price INT
);

CREATE TABLE orders (
  order_id INT PRIMARY KEY,
  client_id INT,
  order_date DATE,
  status VARCHAR(20),
  FOREIGN KEY (client_id) REFERENCES clients(client_id)
);

CREATE TABLE order_items (
  item_id INT PRIMARY KEY,
  order_id INT,
  product_id INT,
  quantity INT,
  unit_price INT,
  FOREIGN KEY (order_id) REFERENCES orders(order_id),
  FOREIGN KEY (product_id) REFERENCES products(product_id)
);

CREATE TABLE invoices (
  invoice_id INT PRIMARY KEY,
  order_id INT,
  invoice_date DATE,
  due_date DATE,
  amount INT,
  FOREIGN KEY (order_id) REFERENCES orders(order_id)
);

CREATE TABLE payments (
  payment_id INT PRIMARY KEY,
  invoice_id INT,
  payment_date DATE,
  amount_paid INT,
  FOREIGN KEY (invoice_id) REFERENCES invoices(invoice_id)
);

INSERT INTO sales_reps VALUES
(1,'Rahul','Delhi'), (2,'Priya','Noida'), (3,'Aman','Gurgaon');

INSERT INTO clients VALUES
(1,'Sharma General Store','Delhi',1,30),
(2,'Big Mart','Noida',2,45),
(3,'Hotel Royal','Gurgaon',1,30),
(4,'Fresh Cafe','Delhi',2,15),
(5,'City Supermart','Noida',2,30),
(6,'Green Grocers','Faridabad',1,30);

INSERT INTO products VALUES
(1,'Glucose Biscuit','Biscuits',10),
(2,'Cream Biscuit','Biscuits',15),
(3,'Salted Namkeen','Snacks',20),
(4,'Masala Chips','Snacks',12),
(5,'Cookies Box','Premium',80),
(6,'Choco Wafer','Premium',25);

INSERT INTO orders VALUES
(1,1,'2026-08-05','Delivered'),
(2,2,'2026-08-12','Delivered'),
(3,3,'2026-08-20','Delivered'),
(4,1,'2026-09-03','Delivered'),
(5,4,'2026-09-10','Delivered'),
(6,2,'2026-09-18','Delivered'),
(7,5,'2026-09-25','Delivered'),
(8,3,'2026-10-02','Delivered'),
(9,1,'2026-10-15','Delivered'),
(10,2,'2026-10-22','Delivered'),
(11,4,'2026-11-05','Delivered'),
(12,5,'2026-11-12','Cancelled'),
(13,3,'2026-11-20','Delivered'),
(14,1,'2026-12-01','Delivered'),
(15,2,'2026-12-10','Delivered'),
(16,4,'2026-12-18','Pending');

INSERT INTO order_items VALUES
(1,1,1,200,10), (2,1,2,100,15),
(3,2,1,500,10), (4,2,3,200,20),
(5,3,5,50,80),  (6,3,2,100,15),
(7,4,1,300,10),
(8,5,4,150,12), (9,5,2,80,15),
(10,6,3,250,20),(11,6,4,100,12),
(12,7,1,100,10),
(13,8,5,40,80), (14,8,1,200,10),
(15,9,2,150,15),(16,9,3,100,20),
(17,10,5,60,80),
(18,11,1,120,10),
(19,12,3,80,20),
(20,13,2,200,15),(21,13,4,100,12),
(22,14,1,250,10),(23,14,3,120,20),
(24,15,5,70,80),(25,15,1,400,10),
(26,16,2,60,15);

INSERT INTO invoices (invoice_id, order_id, invoice_date, due_date, amount)
SELECT o.order_id, o.order_id, o.order_date,
       date(o.order_date, '+' || c.credit_days || ' days'),
       SUM(oi.quantity * oi.unit_price)
FROM orders o
JOIN clients c ON o.client_id = c.client_id
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.status = 'Delivered'
GROUP BY o.order_id, o.order_date, c.credit_days;

INSERT INTO payments VALUES
(1,1,'2026-09-01',3500),
(2,2,'2026-09-20',9000),
(3,3,'2026-09-25',3000),
(4,4,'2026-10-05',3000),
(5,5,'2026-09-28',3000),
(6,6,'2026-11-10',3000),
(7,8,'2026-11-05',5200),
(8,9,'2026-11-12',2000),
(9,10,'2026-12-08',4800),
(10,13,'2026-12-22',2000);
