CREATE DATABASE IF NOT EXISTS upi_monitor;
USE upi_monitor;

CREATE TABLE IF NOT EXISTS transactions (
    txn_id INT AUTO_INCREMENT PRIMARY KEY,
    txn_time DATETIME NOT NULL,
    bank VARCHAR(20),
    city VARCHAR(30),
    category VARCHAR(30),
    amount DECIMAL(10,2),
    status VARCHAR(10)
);