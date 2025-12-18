-- blood_donation.sql
-- Create database (run with a DB admin user first or edit to use existing DB)
CREATE DATABASE IF NOT EXISTS lifeflow_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE lifeflow_db;

-- donors table: stores donor profile info
CREATE TABLE IF NOT EXISTS donors (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(200) NOT NULL,
  blood_group VARCHAR(5) NOT NULL,
  city VARCHAR(150) NOT NULL,
  email VARCHAR(255),
  phone VARCHAR(50),
  latitude DECIMAL(10,7) DEFAULT NULL,
  longitude DECIMAL(10,7) DEFAULT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_blood_city (blood_group, city)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- emergencies table: stores emergency posts
CREATE TABLE IF NOT EXISTS emergencies (
  id INT AUTO_INCREMENT PRIMARY KEY,
  title VARCHAR(255) NOT NULL,
  blood_group VARCHAR(5) NOT NULL,
  city VARCHAR(150) NOT NULL,
  contact VARCHAR(100) NOT NULL,
  description TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_emergency_blood_city (blood_group, city)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- optional: a small audit/log table for notifications (useful later)
CREATE TABLE IF NOT EXISTS notifications_log (
  id INT AUTO_INCREMENT PRIMARY KEY,
  emergency_id INT,
  recipient_email VARCHAR(255),
  status ENUM('SENT','FAILED') DEFAULT 'SENT',
  note VARCHAR(500),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (emergency_id) REFERENCES emergencies(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
