-- MySQL setup script for LifeFlow Blood Donation App
-- Run this as root user to initialize the database and create the app user

-- Create database if it doesn't exist
CREATE DATABASE IF NOT EXISTS lifeflow_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- Create the lifeflow user with password
-- If the user already exists, this will fail. Drop it first if needed:
-- DROP USER IF EXISTS 'lifeflow'@'localhost';

CREATE USER IF NOT EXISTS 'lifeflow'@'localhost' IDENTIFIED BY 'lifeflow_pass';

-- Grant all privileges on lifeflow_db to the lifeflow user
GRANT ALL PRIVILEGES ON lifeflow_db.* TO 'lifeflow'@'localhost';

-- Apply privilege changes
FLUSH PRIVILEGES;

-- Switch to the new database
USE lifeflow_db;

-- Create donors table
CREATE TABLE IF NOT EXISTS donors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    blood_group VARCHAR(5) NOT NULL,
    city VARCHAR(100) NOT NULL,
    email VARCHAR(100),
    phone VARCHAR(20),
    password VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_blood_group (blood_group),
    INDEX idx_city (city)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Create emergencies table
CREATE TABLE IF NOT EXISTS emergencies (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    blood_group VARCHAR(5) NOT NULL,
    city VARCHAR(100) NOT NULL,
    contact VARCHAR(20) NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_blood_group (blood_group),
    INDEX idx_city (city)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Create emails table (normalized for tracking and duplicate prevention)
CREATE TABLE IF NOT EXISTS emails (
    id INT AUTO_INCREMENT PRIMARY KEY,
    donor_id INT NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    is_verified BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_donor_email (donor_id, email),
    FOREIGN KEY (donor_id) REFERENCES donors(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Create phone_numbers table (normalized for tracking and duplicate prevention)
CREATE TABLE IF NOT EXISTS phone_numbers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    donor_id INT NOT NULL,
    phone VARCHAR(20) NOT NULL UNIQUE,
    is_verified BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_donor_phone (donor_id, phone),
    FOREIGN KEY (donor_id) REFERENCES donors(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Create notifications table (audit trail for email/SMS delivery)
CREATE TABLE IF NOT EXISTS notifications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    emergency_id INT DEFAULT NULL,
    donor_id INT DEFAULT NULL,
    method VARCHAR(20) NOT NULL COMMENT 'email or sms',
    recipient VARCHAR(255) NOT NULL,
    content TEXT,
    status VARCHAR(20) DEFAULT 'SENT' COMMENT 'SENT, FAILED, PENDING',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_emergency_donor (emergency_id, donor_id),
    INDEX idx_donor (donor_id),
    FOREIGN KEY (emergency_id) REFERENCES emergencies(id) ON DELETE SET NULL,
    FOREIGN KEY (donor_id) REFERENCES donors(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Verify tables were created
SHOW TABLES;
