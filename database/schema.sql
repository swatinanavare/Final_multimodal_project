
CREATE DATABASE reviews_db;
USE reviews_db;
CREATE TABLE reviews (
id INT AUTO_INCREMENT PRIMARY KEY,
text TEXT,
prediction VARCHAR(10),
trust_score INT,
created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
