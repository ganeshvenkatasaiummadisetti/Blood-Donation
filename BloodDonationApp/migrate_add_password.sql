-- Migration script to add password column to existing donors table
-- and create the new normalized tables (emails, phone_numbers, notifications)

USE lifeflow_db;

-- Add password column to donors table if it doesn't exist
ALTER TABLE donors ADD COLUMN password VARCHAR(255) DEFAULT NULL;

-- Create emails table if it doesn't exist
CREATE TABLE IF NOT EXISTS emails (
    id INT AUTO_INCREMENT PRIMARY KEY,
    donor_id INT NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    is_verified BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_donor_email (donor_id, email),
    FOREIGN KEY (donor_id) REFERENCES donors(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Create phone_numbers table if it doesn't exist
CREATE TABLE IF NOT EXISTS phone_numbers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    donor_id INT NOT NULL,
    phone VARCHAR(20) NOT NULL UNIQUE,
    is_verified BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_donor_phone (donor_id, phone),
    FOREIGN KEY (donor_id) REFERENCES donors(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Create notifications table if it doesn't exist
CREATE TABLE IF NOT EXISTS notifications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    emergency_id INT NOT NULL,
    donor_id INT NOT NULL,
    method VARCHAR(20) NOT NULL COMMENT 'email or sms',
    recipient VARCHAR(255) NOT NULL,
    content TEXT,
    status VARCHAR(20) DEFAULT 'SENT' COMMENT 'SENT, FAILED, PENDING',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_emergency_donor (emergency_id, donor_id),
    INDEX idx_donor (donor_id),
    FOREIGN KEY (emergency_id) REFERENCES emergencies(id) ON DELETE CASCADE,
    FOREIGN KEY (donor_id) REFERENCES donors(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Verify the changes
DESCRIBE donors;
SHOW TABLES;
