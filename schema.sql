-- ========================================================
-- Women Safety Companion - MySQL Database Schema
-- Affiliated to B.M.S. College of Engineering Project
-- ========================================================

CREATE DATABASE IF NOT EXISTS `women_safety_companion`
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE `women_safety_companion`;

-- --------------------------------------------------------
-- Table structure for `users`
-- --------------------------------------------------------
DROP TABLE IF EXISTS `users`;
CREATE TABLE `users` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `username` VARCHAR(50) NOT NULL UNIQUE,
  `password_hash` VARCHAR(256) NOT NULL,
  `full_name` VARCHAR(100) DEFAULT '',
  `email` VARCHAR(100) DEFAULT '',
  `phone` VARCHAR(20) DEFAULT '',
  `address` TEXT DEFAULT NULL,
  `blood_group` VARCHAR(10) DEFAULT '',
  `medical_notes` TEXT DEFAULT NULL,
  `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  INDEX `idx_username` (`username`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- --------------------------------------------------------
-- Table structure for `emergency_contacts`
-- --------------------------------------------------------
DROP TABLE IF EXISTS `emergency_contacts`;
CREATE TABLE `emergency_contacts` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `user_id` INT NULL,
  `username` VARCHAR(50) NOT NULL,
  `name` VARCHAR(100) NOT NULL,
  `phone` VARCHAR(25) NOT NULL,
  `email` VARCHAR(100) DEFAULT '',
  `relation` VARCHAR(50) DEFAULT 'Guardian',
  `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX `idx_contact_user` (`username`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- --------------------------------------------------------
-- Table structure for `police_stations`
-- --------------------------------------------------------
DROP TABLE IF EXISTS `police_stations`;
CREATE TABLE `police_stations` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `station_name` VARCHAR(120) NOT NULL,
  `area` VARCHAR(80) NOT NULL,
  `phone` VARCHAR(30) DEFAULT '',
  `address` TEXT DEFAULT NULL,
  `latitude` DECIMAL(10, 6) DEFAULT NULL,
  `longitude` DECIMAL(10, 6) DEFAULT NULL,
  INDEX `idx_station_area` (`area`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- --------------------------------------------------------
-- Table structure for `crime_records`
-- --------------------------------------------------------
DROP TABLE IF EXISTS `crime_records`;
CREATE TABLE `crime_records` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `crime_id` VARCHAR(50) NOT NULL UNIQUE,
  `crime_type` VARCHAR(100) NOT NULL,
  `area` VARCHAR(80) NOT NULL,
  `police_station` VARCHAR(120) DEFAULT '',
  `crime_date` DATE NOT NULL,
  `crime_time` TIME NOT NULL,
  `severity` ENUM('Low', 'Medium', 'High', 'Critical') DEFAULT 'Medium',
  `latitude` DECIMAL(10, 6) DEFAULT NULL,
  `longitude` DECIMAL(10, 6) DEFAULT NULL,
  `description` TEXT DEFAULT NULL,
  INDEX `idx_crime_area` (`area`),
  INDEX `idx_crime_date` (`crime_date`),
  INDEX `idx_crime_type` (`crime_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- --------------------------------------------------------
-- Table structure for `sos_alerts`
-- --------------------------------------------------------
DROP TABLE IF EXISTS `sos_alerts`;
CREATE TABLE `sos_alerts` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `sos_code` VARCHAR(50) NOT NULL UNIQUE,
  `username` VARCHAR(50) NOT NULL,
  `location_text` TEXT NOT NULL,
  `latitude` DECIMAL(10, 6) DEFAULT NULL,
  `longitude` DECIMAL(10, 6) DEFAULT NULL,
  `message` TEXT DEFAULT NULL,
  `status` VARCHAR(50) DEFAULT 'Triggered',
  `battery_level` VARCHAR(20) DEFAULT NULL,
  `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  INDEX `idx_sos_user` (`username`),
  INDEX `idx_sos_time` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- --------------------------------------------------------
-- Table structure for `incident_logs`
-- --------------------------------------------------------
DROP TABLE IF EXISTS `incident_logs`;
CREATE TABLE `incident_logs` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `incident_code` VARCHAR(50) NOT NULL UNIQUE,
  `username` VARCHAR(50) NOT NULL,
  `incident_date` DATE NOT NULL,
  `incident_time` TIME NOT NULL,
  `area` VARCHAR(80) NOT NULL,
  `crime_type` VARCHAR(100) NOT NULL,
  `severity` ENUM('Low', 'Medium', 'High', 'Critical') DEFAULT 'Medium',
  `description` TEXT NOT NULL,
  `status` VARCHAR(50) DEFAULT 'Logged',
  `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  INDEX `idx_incident_user` (`username`),
  INDEX `idx_incident_area` (`area`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- --------------------------------------------------------
-- Initial Demo Users (passwords hashed with SHA-256)
-- Password for both is: admin123  -> 240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9
-- --------------------------------------------------------
INSERT INTO `users` (`username`, `password_hash`, `full_name`, `email`, `phone`, `address`)
VALUES 
('srujana', '240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9', 'G. Srujana', 'srujana@bmsce.ac.in', '+919845012345', 'Basavanagudi, Bengaluru'),
('harshita810', '240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9', 'Harshita K.S', 'harshita@bmsce.ac.in', '+919876543210', 'Jayanagar, Bengaluru')
ON DUPLICATE KEY UPDATE `username`=`username`;
