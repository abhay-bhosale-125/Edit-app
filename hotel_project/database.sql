-- -- ============================================================
-- -- Royal Stay Hotel Management System - Database Setup
-- -- Run this file in your MySQL client to set up the database
-- -- ============================================================

-- -- Create and select the database
-- CREATE DATABASE IF NOT EXISTS hotel_db;
-- USE hotel_+ PS C:\Users\Admin\Desktop\new app\hotl_project>
-- + ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
--     + CategoryInfo          : InvalidArgument: (:) [Get-Process], ParameterBindingException
--     + FullyQualifiedErrorId : PositionalParameterNotFound,Microsoft.PowerShell.Commands.GetProcessCommanddb;

-- -- ============================================================
-- -- Table 1: rooms
-- -- Stores information about all available rooms
-- -- ============================================================
-- CREATE TABLE IF NOT EXISTS rooms (
--     id INT AUTO_INCREMENT PRIMARY KEY,
--     room_type VARCHAR(50) NOT NULL,          -- e.g., Standard, Deluxe, Suite
--     price DECIMAL(10, 2) NOT NULL,           -- Price per night
--     status ENUM('Available', 'Booked') DEFAULT 'Available'  -- Current availability
-- );

-- -- ============================================================
-- -- Table 2: bookings
-- -- Stores all customer booking records
-- -- ============================================================
-- CREATE TABLE IF NOT EXISTS bookings (
--     id INT AUTO_INCREMENT PRIMARY KEY,
--     customer_name VARCHAR(100) NOT NULL,     -- Guest full name
--     email VARCHAR(100) NOT NULL,             -- Guest email address
--     phone VARCHAR(20) NOT NULL,              -- Guest phone number
--     room_type VARCHAR(50) NOT NULL,          -- Room type booked
--     check_in DATE NOT NULL,                  -- Check-in date
--     check_out DATE NOT NULL,                 -- Check-out date
--     booking_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP  -- When booking was made
-- );

-- -- ============================================================
-- -- Seed Data: Insert default rooms
-- -- ============================================================
-- INSERT INTO rooms (room_type, price, status) VALUES
--     ('Standard', 999.00, 'Available'),
--     ('Standard', 999.00, 'Available'),
--     ('Standard', 999.00, 'Available'),
--     ('Deluxe', 1700.00, 'Available'),
--     ('Deluxe', 1700.00, 'Available'),
--     ('Deluxe', 1700.00, 'Available'),
--     ('Suite', 3000.00, 'Available'),
--     ('Suite', 3000.00, 'Available'),
--     ('Suite', 3000.00, 'Available');

-- -- ============================================================
-- -- Admin Credentials (used in app.py as a constant)
-- -- Default: username = admin | password = admin123
-- -- ============================================================
-- -- (No admin table needed - credentials are stored in app.py)

-- SELECT 'Database setup complete!' AS message;
