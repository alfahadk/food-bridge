-- Food Bridge: one-time MySQL setup
-- Run this once as the MySQL root user, for example in MySQL Workbench,
-- or from a terminal with:  mysql -u root -p < setup.sql

CREATE DATABASE IF NOT EXISTS foodbridge CHARACTER SET utf8mb4;

CREATE USER IF NOT EXISTS 'foodbridge'@'localhost' IDENTIFIED BY 'foodbridge123';
GRANT ALL PRIVILEGES ON foodbridge.* TO 'foodbridge'@'localhost';
FLUSH PRIVILEGES;

-- The app creates its two tables (listings and requests) by itself the first time it runs.
