-- Eternal Bond Matrimonial Database Schema
-- DBMS Project - Relational Schema Definition

CREATE DATABASE IF NOT EXISTS eternal_bond_db;
USE eternal_bond_db;

-- Drop dependent tables first for clean recreation
DROP TABLE IF EXISTS messages;
DROP TABLE IF EXISTS blocked_users;
DROP TABLE IF EXISTS interests;
DROP TABLE IF EXISTS partner_preferences;
DROP TABLE IF EXISTS profiles;
DROP TABLE IF EXISTS users;

-- 1. Users table (Authentication, roles, security questions)
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('user', 'admin') DEFAULT 'user',
    status VARCHAR(50) DEFAULT 'Active', -- 'Active', 'Frozen'
    security_question VARCHAR(255) DEFAULT 'What was the name of your first school?',
    security_answer_hash VARCHAR(255) DEFAULT NULL,
    reset_token VARCHAR(64) DEFAULT NULL,
    reset_token_expiry DATETIME DEFAULT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- 2. Profiles table (Personal, career, lifestyle, and visual representation)
CREATE TABLE profiles (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    gender ENUM('Male', 'Female', 'Other') NOT NULL,
    dob DATE NOT NULL,
    marital_status VARCHAR(50) DEFAULT 'Never Married',
    religion VARCHAR(100) NOT NULL,
    mother_tongue VARCHAR(100) NOT NULL,
    education VARCHAR(150),
    profession VARCHAR(150),
    income INT, -- Annual income in INR
    city VARCHAR(100) NOT NULL,
    country VARCHAR(100) DEFAULT 'India',
    height DECIMAL(5,2), -- Height in cm
    lifestyle_veg VARCHAR(50) DEFAULT 'Vegetarian',
    lifestyle_drink VARCHAR(50) DEFAULT 'No',
    lifestyle_smoke VARCHAR(50) DEFAULT 'No',
    bio TEXT,
    avatar_color VARCHAR(20) DEFAULT '#B76E79',
    avatar_text VARCHAR(10) DEFAULT '',
    profile_pic VARCHAR(255) DEFAULT NULL,
    photo1 VARCHAR(255) DEFAULT NULL,
    photo2 VARCHAR(255) DEFAULT NULL,
    photo3 VARCHAR(255) DEFAULT NULL,
    photo4 VARCHAR(255) DEFAULT NULL,
    photo5 VARCHAR(255) DEFAULT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- 3. Partner preferences table
CREATE TABLE partner_preferences (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL UNIQUE,
    min_age INT DEFAULT 18,
    max_age INT DEFAULT 70,
    religion VARCHAR(255) DEFAULT 'Any',
    mother_tongue VARCHAR(255) DEFAULT 'Any',
    min_income INT DEFAULT 0,
    city VARCHAR(255) DEFAULT 'Any',
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- 4. Interests table (Express Interest & Match Requests)
CREATE TABLE interests (
    id INT AUTO_INCREMENT PRIMARY KEY,
    sender_id INT NOT NULL,
    receiver_id INT NOT NULL,
    status ENUM('pending', 'accepted', 'declined') DEFAULT 'pending',
    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (sender_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (receiver_id) REFERENCES users(id) ON DELETE CASCADE,
    UNIQUE KEY unique_interest (sender_id, receiver_id)
) ENGINE=InnoDB;

-- 5. Messages table (Direct messaging between connected users & support desk)
CREATE TABLE messages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    sender_id INT NOT NULL,
    receiver_id INT NOT NULL,
    message_text TEXT NOT NULL,
    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    read_status TINYINT(1) DEFAULT 0,
    FOREIGN KEY (sender_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (receiver_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- 6. Blocked users table (Blocks visibility, chat, and matchmaking)
CREATE TABLE blocked_users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    blocker_id INT NOT NULL,
    blocked_id INT NOT NULL,
    reason VARCHAR(255) DEFAULT 'User blocked',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (blocker_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (blocked_id) REFERENCES users(id) ON DELETE CASCADE,
    UNIQUE KEY unique_block_pair (blocker_id, blocked_id)
) ENGINE=InnoDB;

-- Indexes for performance
CREATE INDEX idx_profiles_gender ON profiles(gender);
CREATE INDEX idx_profiles_city ON profiles(city);
CREATE INDEX idx_interests_status ON interests(status);
CREATE INDEX idx_messages_pair ON messages(sender_id, receiver_id);

-- ============================================================
-- SEED DATA
-- Default password for user accounts: 'password123'
-- Default password for admin account: 'admin123'
-- Default security question answer: 'St. Xavier''s'
-- ============================================================

INSERT INTO users (id, email, password_hash, role, status, security_question, security_answer_hash) VALUES
-- Males 1-10
(1, 'rohit.mehta@example.com', 'scrypt:32768:8:1$hIURnoScbgW8pQT4$ab388558fa4d5d3bd3951bc55f2880e0d0f13a012a135b33e96d15eca58b6f5fd3321831908a174653f2ebf3dc3b3141ba49696e91cdb1817901accb0a64ab76', 'user', 'Active', 'What was the name of your first school?', 'scrypt:32768:8:1$JbTkHPfYW0OVW12i$0ad7117d3e010d3305ec20ed0860f745e626126fd26ee7dfe422fcb1a9ad2dca5b5ddf97bdfd25e9cad920502d0f6276e68cfc8dc5d0a290168556124ad2a131'),
(2, 'vikram.singh@example.com', 'scrypt:32768:8:1$hIURnoScbgW8pQT4$ab388558fa4d5d3bd3951bc55f2880e0d0f13a012a135b33e96d15eca58b6f5fd3321831908a174653f2ebf3dc3b3141ba49696e91cdb1817901accb0a64ab76', 'user', 'Active', 'What was the name of your first school?', 'scrypt:32768:8:1$JbTkHPfYW0OVW12i$0ad7117d3e010d3305ec20ed0860f745e626126fd26ee7dfe422fcb1a9ad2dca5b5ddf97bdfd25e9cad920502d0f6276e68cfc8dc5d0a290168556124ad2a131'),
(3, 'rahul.verma@example.com', 'scrypt:32768:8:1$hIURnoScbgW8pQT4$ab388558fa4d5d3bd3951bc55f2880e0d0f13a012a135b33e96d15eca58b6f5fd3321831908a174653f2ebf3dc3b3141ba49696e91cdb1817901accb0a64ab76', 'user', 'Active', 'What was the name of your first school?', 'scrypt:32768:8:1$JbTkHPfYW0OVW12i$0ad7117d3e010d3305ec20ed0860f745e626126fd26ee7dfe422fcb1a9ad2dca5b5ddf97bdfd25e9cad920502d0f6276e68cfc8dc5d0a290168556124ad2a131'),
(4, 'arjun.reddy@example.com', 'scrypt:32768:8:1$hIURnoScbgW8pQT4$ab388558fa4d5d3bd3951bc55f2880e0d0f13a012a135b33e96d15eca58b6f5fd3321831908a174653f2ebf3dc3b3141ba49696e91cdb1817901accb0a64ab76', 'user', 'Active', 'What was the name of your first school?', 'scrypt:32768:8:1$JbTkHPfYW0OVW12i$0ad7117d3e010d3305ec20ed0860f745e626126fd26ee7dfe422fcb1a9ad2dca5b5ddf97bdfd25e9cad920502d0f6276e68cfc8dc5d0a290168556124ad2a131'),
(5, 'siddharth.nair@example.com', 'scrypt:32768:8:1$hIURnoScbgW8pQT4$ab388558fa4d5d3bd3951bc55f2880e0d0f13a012a135b33e96d15eca58b6f5fd3321831908a174653f2ebf3dc3b3141ba49696e91cdb1817901accb0a64ab76', 'user', 'Active', 'What was the name of your first school?', 'scrypt:32768:8:1$JbTkHPfYW0OVW12i$0ad7117d3e010d3305ec20ed0860f745e626126fd26ee7dfe422fcb1a9ad2dca5b5ddf97bdfd25e9cad920502d0f6276e68cfc8dc5d0a290168556124ad2a131'),
(6, 'devendra.joshi@example.com', 'scrypt:32768:8:1$hIURnoScbgW8pQT4$ab388558fa4d5d3bd3951bc55f2880e0d0f13a012a135b33e96d15eca58b6f5fd3321831908a174653f2ebf3dc3b3141ba49696e91cdb1817901accb0a64ab76', 'user', 'Active', 'What was the name of your first school?', 'scrypt:32768:8:1$JbTkHPfYW0OVW12i$0ad7117d3e010d3305ec20ed0860f745e626126fd26ee7dfe422fcb1a9ad2dca5b5ddf97bdfd25e9cad920502d0f6276e68cfc8dc5d0a290168556124ad2a131'),
(7, 'kabir.sen@example.com', 'scrypt:32768:8:1$hIURnoScbgW8pQT4$ab388558fa4d5d3bd3951bc55f2880e0d0f13a012a135b33e96d15eca58b6f5fd3321831908a174653f2ebf3dc3b3141ba49696e91cdb1817901accb0a64ab76', 'user', 'Active', 'What was the name of your first school?', 'scrypt:32768:8:1$JbTkHPfYW0OVW12i$0ad7117d3e010d3305ec20ed0860f745e626126fd26ee7dfe422fcb1a9ad2dca5b5ddf97bdfd25e9cad920502d0f6276e68cfc8dc5d0a290168556124ad2a131'),
(8, 'aditya.kulkarni@example.com', 'scrypt:32768:8:1$hIURnoScbgW8pQT4$ab388558fa4d5d3bd3951bc55f2880e0d0f13a012a135b33e96d15eca58b6f5fd3321831908a174653f2ebf3dc3b3141ba49696e91cdb1817901accb0a64ab76', 'user', 'Active', 'What was the name of your first school?', 'scrypt:32768:8:1$JbTkHPfYW0OVW12i$0ad7117d3e010d3305ec20ed0860f745e626126fd26ee7dfe422fcb1a9ad2dca5b5ddf97bdfd25e9cad920502d0f6276e68cfc8dc5d0a290168556124ad2a131'),
(9, 'farhan.ahmed@example.com', 'scrypt:32768:8:1$hIURnoScbgW8pQT4$ab388558fa4d5d3bd3951bc55f2880e0d0f13a012a135b33e96d15eca58b6f5fd3321831908a174653f2ebf3dc3b3141ba49696e91cdb1817901accb0a64ab76', 'user', 'Active', 'What was the name of your first school?', 'scrypt:32768:8:1$JbTkHPfYW0OVW12i$0ad7117d3e010d3305ec20ed0860f745e626126fd26ee7dfe422fcb1a9ad2dca5b5ddf97bdfd25e9cad920502d0f6276e68cfc8dc5d0a290168556124ad2a131'),
(10, 'zorawar.gill@example.com', 'scrypt:32768:8:1$hIURnoScbgW8pQT4$ab388558fa4d5d3bd3951bc55f2880e0d0f13a012a135b33e96d15eca58b6f5fd3321831908a174653f2ebf3dc3b3141ba49696e91cdb1817901accb0a64ab76', 'user', 'Active', 'What was the name of your first school?', 'scrypt:32768:8:1$JbTkHPfYW0OVW12i$0ad7117d3e010d3305ec20ed0860f745e626126fd26ee7dfe422fcb1a9ad2dca5b5ddf97bdfd25e9cad920502d0f6276e68cfc8dc5d0a290168556124ad2a131'),

-- Females 11-20
(11, 'priya.sharma@example.com', 'scrypt:32768:8:1$hIURnoScbgW8pQT4$ab388558fa4d5d3bd3951bc55f2880e0d0f13a012a135b33e96d15eca58b6f5fd3321831908a174653f2ebf3dc3b3141ba49696e91cdb1817901accb0a64ab76', 'user', 'Active', 'What was the name of your first school?', 'scrypt:32768:8:1$JbTkHPfYW0OVW12i$0ad7117d3e010d3305ec20ed0860f745e626126fd26ee7dfe422fcb1a9ad2dca5b5ddf97bdfd25e9cad920502d0f6276e68cfc8dc5d0a290168556124ad2a131'),
(12, 'ananya.iyer@example.com', 'scrypt:32768:8:1$hIURnoScbgW8pQT4$ab388558fa4d5d3bd3951bc55f2880e0d0f13a012a135b33e96d15eca58b6f5fd3321831908a174653f2ebf3dc3b3141ba49696e91cdb1817901accb0a64ab76', 'user', 'Active', 'What was the name of your first school?', 'scrypt:32768:8:1$JbTkHPfYW0OVW12i$0ad7117d3e010d3305ec20ed0860f745e626126fd26ee7dfe422fcb1a9ad2dca5b5ddf97bdfd25e9cad920502d0f6276e68cfc8dc5d0a290168556124ad2a131'),
(13, 'sneha.patel@example.com', 'scrypt:32768:8:1$hIURnoScbgW8pQT4$ab388558fa4d5d3bd3951bc55f2880e0d0f13a012a135b33e96d15eca58b6f5fd3321831908a174653f2ebf3dc3b3141ba49696e91cdb1817901accb0a64ab76', 'user', 'Active', 'What was the name of your first school?', 'scrypt:32768:8:1$JbTkHPfYW0OVW12i$0ad7117d3e010d3305ec20ed0860f745e626126fd26ee7dfe422fcb1a9ad2dca5b5ddf97bdfd25e9cad920502d0f6276e68cfc8dc5d0a290168556124ad2a131'),
(14, 'aisha.khan@example.com', 'scrypt:32768:8:1$hIURnoScbgW8pQT4$ab388558fa4d5d3bd3951bc55f2880e0d0f13a012a135b33e96d15eca58b6f5fd3321831908a174653f2ebf3dc3b3141ba49696e91cdb1817901accb0a64ab76', 'user', 'Active', 'What was the name of your first school?', 'scrypt:32768:8:1$JbTkHPfYW0OVW12i$0ad7117d3e010d3305ec20ed0860f745e626126fd26ee7dfe422fcb1a9ad2dca5b5ddf97bdfd25e9cad920502d0f6276e68cfc8dc5d0a290168556124ad2a131'),
(15, 'meera.nambiar@example.com', 'scrypt:32768:8:1$hIURnoScbgW8pQT4$ab388558fa4d5d3bd3951bc55f2880e0d0f13a012a135b33e96d15eca58b6f5fd3321831908a174653f2ebf3dc3b3141ba49696e91cdb1817901accb0a64ab76', 'user', 'Active', 'What was the name of your first school?', 'scrypt:32768:8:1$JbTkHPfYW0OVW12i$0ad7117d3e010d3305ec20ed0860f745e626126fd26ee7dfe422fcb1a9ad2dca5b5ddf97bdfd25e9cad920502d0f6276e68cfc8dc5d0a290168556124ad2a131'),
(16, 'tanvi.deshmukh@example.com', 'scrypt:32768:8:1$hIURnoScbgW8pQT4$ab388558fa4d5d3bd3951bc55f2880e0d0f13a012a135b33e96d15eca58b6f5fd3321831908a174653f2ebf3dc3b3141ba49696e91cdb1817901accb0a64ab76', 'user', 'Active', 'What was the name of your first school?', 'scrypt:32768:8:1$JbTkHPfYW0OVW12i$0ad7117d3e010d3305ec20ed0860f745e626126fd26ee7dfe422fcb1a9ad2dca5b5ddf97bdfd25e9cad920502d0f6276e68cfc8dc5d0a290168556124ad2a131'),
(17, 'ritika.banerjee@example.com', 'scrypt:32768:8:1$hIURnoScbgW8pQT4$ab388558fa4d5d3bd3951bc55f2880e0d0f13a012a135b33e96d15eca58b6f5fd3321831908a174653f2ebf3dc3b3141ba49696e91cdb1817901accb0a64ab76', 'user', 'Active', 'What was the name of your first school?', 'scrypt:32768:8:1$JbTkHPfYW0OVW12i$0ad7117d3e010d3305ec20ed0860f745e626126fd26ee7dfe422fcb1a9ad2dca5b5ddf97bdfd25e9cad920502d0f6276e68cfc8dc5d0a290168556124ad2a131'),
(18, 'pooja.hegde@example.com', 'scrypt:32768:8:1$hIURnoScbgW8pQT4$ab388558fa4d5d3bd3951bc55f2880e0d0f13a012a135b33e96d15eca58b6f5fd3321831908a174653f2ebf3dc3b3141ba49696e91cdb1817901accb0a64ab76', 'user', 'Active', 'What was the name of your first school?', 'scrypt:32768:8:1$JbTkHPfYW0OVW12i$0ad7117d3e010d3305ec20ed0860f745e626126fd26ee7dfe422fcb1a9ad2dca5b5ddf97bdfd25e9cad920502d0f6276e68cfc8dc5d0a290168556124ad2a131'),
(19, 'simran.kaur@example.com', 'scrypt:32768:8:1$hIURnoScbgW8pQT4$ab388558fa4d5d3bd3951bc55f2880e0d0f13a012a135b33e96d15eca58b6f5fd3321831908a174653f2ebf3dc3b3141ba49696e91cdb1817901accb0a64ab76', 'user', 'Active', 'What was the name of your first school?', 'scrypt:32768:8:1$JbTkHPfYW0OVW12i$0ad7117d3e010d3305ec20ed0860f745e626126fd26ee7dfe422fcb1a9ad2dca5b5ddf97bdfd25e9cad920502d0f6276e68cfc8dc5d0a290168556124ad2a131'),
(20, 'kavya.mehra@example.com', 'scrypt:32768:8:1$hIURnoScbgW8pQT4$ab388558fa4d5d3bd3951bc55f2880e0d0f13a012a135b33e96d15eca58b6f5fd3321831908a174653f2ebf3dc3b3141ba49696e91cdb1817901accb0a64ab76', 'user', 'Active', 'What was the name of your first school?', 'scrypt:32768:8:1$JbTkHPfYW0OVW12i$0ad7117d3e010d3305ec20ed0860f745e626126fd26ee7dfe422fcb1a9ad2dca5b5ddf97bdfd25e9cad920502d0f6276e68cfc8dc5d0a290168556124ad2a131'),

-- Admin 21
(21, 'admin@eternalbond.com', 'scrypt:32768:8:1$5av4FXp6UHiQ8Fm4$d2f8cd5a3da8349e1b72f2f8b2abbbf4ccb13eba34eb903cd18cea3634f95d1d5acbd3e525a8df19a115fed29462cbb2aacf3d427ad646fe899da3ed87e7e5d7', 'admin', 'Active', 'What was the name of your first school?', 'scrypt:32768:8:1$JbTkHPfYW0OVW12i$0ad7117d3e010d3305ec20ed0860f745e626126fd26ee7dfe422fcb1a9ad2dca5b5ddf97bdfd25e9cad920502d0f6276e68cfc8dc5d0a290168556124ad2a131'),

-- Kerala & Christian Males (22-27)
(22, 'rohan.mathew@example.com', 'scrypt:32768:8:1$hIURnoScbgW8pQT4$ab388558fa4d5d3bd3951bc55f2880e0d0f13a012a135b33e96d15eca58b6f5fd3321831908a174653f2ebf3dc3b3141ba49696e91cdb1817901accb0a64ab76', 'user', 'Active', 'What was the name of your first school?', 'scrypt:32768:8:1$JbTkHPfYW0OVW12i$0ad7117d3e010d3305ec20ed0860f745e626126fd26ee7dfe422fcb1a9ad2dca5b5ddf97bdfd25e9cad920502d0f6276e68cfc8dc5d0a290168556124ad2a131'),
(23, 'mathew.varghese@example.com', 'scrypt:32768:8:1$hIURnoScbgW8pQT4$ab388558fa4d5d3bd3951bc55f2880e0d0f13a012a135b33e96d15eca58b6f5fd3321831908a174653f2ebf3dc3b3141ba49696e91cdb1817901accb0a64ab76', 'user', 'Active', 'What was the name of your first school?', 'scrypt:32768:8:1$JbTkHPfYW0OVW12i$0ad7117d3e010d3305ec20ed0860f745e626126fd26ee7dfe422fcb1a9ad2dca5b5ddf97bdfd25e9cad920502d0f6276e68cfc8dc5d0a290168556124ad2a131'),
(24, 'thomas.kurian@example.com', 'scrypt:32768:8:1$hIURnoScbgW8pQT4$ab388558fa4d5d3bd3951bc55f2880e0d0f13a012a135b33e96d15eca58b6f5fd3321831908a174653f2ebf3dc3b3141ba49696e91cdb1817901accb0a64ab76', 'user', 'Active', 'What was the name of your first school?', 'scrypt:32768:8:1$JbTkHPfYW0OVW12i$0ad7117d3e010d3305ec20ed0860f745e626126fd26ee7dfe422fcb1a9ad2dca5b5ddf97bdfd25e9cad920502d0f6276e68cfc8dc5d0a290168556124ad2a131'),
(25, 'vishnu.menon@example.com', 'scrypt:32768:8:1$hIURnoScbgW8pQT4$ab388558fa4d5d3bd3951bc55f2880e0d0f13a012a135b33e96d15eca58b6f5fd3321831908a174653f2ebf3dc3b3141ba49696e91cdb1817901accb0a64ab76', 'user', 'Active', 'What was the name of your first school?', 'scrypt:32768:8:1$JbTkHPfYW0OVW12i$0ad7117d3e010d3305ec20ed0860f745e626126fd26ee7dfe422fcb1a9ad2dca5b5ddf97bdfd25e9cad920502d0f6276e68cfc8dc5d0a290168556124ad2a131'),
(26, 'nikhil.george@example.com', 'scrypt:32768:8:1$hIURnoScbgW8pQT4$ab388558fa4d5d3bd3951bc55f2880e0d0f13a012a135b33e96d15eca58b6f5fd3321831908a174653f2ebf3dc3b3141ba49696e91cdb1817901accb0a64ab76', 'user', 'Active', 'What was the name of your first school?', 'scrypt:32768:8:1$JbTkHPfYW0OVW12i$0ad7117d3e010d3305ec20ed0860f745e626126fd26ee7dfe422fcb1a9ad2dca5b5ddf97bdfd25e9cad920502d0f6276e68cfc8dc5d0a290168556124ad2a131'),
(27, 'kevin.dsouza@example.com', 'scrypt:32768:8:1$hIURnoScbgW8pQT4$ab388558fa4d5d3bd3951bc55f2880e0d0f13a012a135b33e96d15eca58b6f5fd3321831908a174653f2ebf3dc3b3141ba49696e91cdb1817901accb0a64ab76', 'user', 'Active', 'What was the name of your first school?', 'scrypt:32768:8:1$JbTkHPfYW0OVW12i$0ad7117d3e010d3305ec20ed0860f745e626126fd26ee7dfe422fcb1a9ad2dca5b5ddf97bdfd25e9cad920502d0f6276e68cfc8dc5d0a290168556124ad2a131'),

-- Kerala & Christian Females (28-33)
(28, 'sarah.abraham@example.com', 'scrypt:32768:8:1$hIURnoScbgW8pQT4$ab388558fa4d5d3bd3951bc55f2880e0d0f13a012a135b33e96d15eca58b6f5fd3321831908a174653f2ebf3dc3b3141ba49696e91cdb1817901accb0a64ab76', 'user', 'Active', 'What was the name of your first school?', 'scrypt:32768:8:1$JbTkHPfYW0OVW12i$0ad7117d3e010d3305ec20ed0860f745e626126fd26ee7dfe422fcb1a9ad2dca5b5ddf97bdfd25e9cad920502d0f6276e68cfc8dc5d0a290168556124ad2a131'),
(29, 'anju.thomas@example.com', 'scrypt:32768:8:1$hIURnoScbgW8pQT4$ab388558fa4d5d3bd3951bc55f2880e0d0f13a012a135b33e96d15eca58b6f5fd3321831908a174653f2ebf3dc3b3141ba49696e91cdb1817901accb0a64ab76', 'user', 'Active', 'What was the name of your first school?', 'scrypt:32768:8:1$JbTkHPfYW0OVW12i$0ad7117d3e010d3305ec20ed0860f745e626126fd26ee7dfe422fcb1a9ad2dca5b5ddf97bdfd25e9cad920502d0f6276e68cfc8dc5d0a290168556124ad2a131'),
(30, 'rhea.joseph@example.com', 'scrypt:32768:8:1$hIURnoScbgW8pQT4$ab388558fa4d5d3bd3951bc55f2880e0d0f13a012a135b33e96d15eca58b6f5fd3321831908a174653f2ebf3dc3b3141ba49696e91cdb1817901accb0a64ab76', 'user', 'Active', 'What was the name of your first school?', 'scrypt:32768:8:1$JbTkHPfYW0OVW12i$0ad7117d3e010d3305ec20ed0860f745e626126fd26ee7dfe422fcb1a9ad2dca5b5ddf97bdfd25e9cad920502d0f6276e68cfc8dc5d0a290168556124ad2a131'),
(31, 'aparna.namboodiri@example.com', 'scrypt:32768:8:1$hIURnoScbgW8pQT4$ab388558fa4d5d3bd3951bc55f2880e0d0f13a012a135b33e96d15eca58b6f5fd3321831908a174653f2ebf3dc3b3141ba49696e91cdb1817901accb0a64ab76', 'user', 'Active', 'What was the name of your first school?', 'scrypt:32768:8:1$JbTkHPfYW0OVW12i$0ad7117d3e010d3305ec20ed0860f745e626126fd26ee7dfe422fcb1a9ad2dca5b5ddf97bdfd25e9cad920502d0f6276e68cfc8dc5d0a290168556124ad2a131'),
(32, 'fathima.rasheed@example.com', 'scrypt:32768:8:1$hIURnoScbgW8pQT4$ab388558fa4d5d3bd3951bc55f2880e0d0f13a012a135b33e96d15eca58b6f5fd3321831908a174653f2ebf3dc3b3141ba49696e91cdb1817901accb0a64ab76', 'user', 'Active', 'What was the name of your first school?', 'scrypt:32768:8:1$JbTkHPfYW0OVW12i$0ad7117d3e010d3305ec20ed0860f745e626126fd26ee7dfe422fcb1a9ad2dca5b5ddf97bdfd25e9cad920502d0f6276e68cfc8dc5d0a290168556124ad2a131'),
(33, 'cheryl.fernandes@example.com', 'scrypt:32768:8:1$hIURnoScbgW8pQT4$ab388558fa4d5d3bd3951bc55f2880e0d0f13a012a135b33e96d15eca58b6f5fd3321831908a174653f2ebf3dc3b3141ba49696e91cdb1817901accb0a64ab76', 'user', 'Active', 'What was the name of your first school?', 'scrypt:32768:8:1$JbTkHPfYW0OVW12i$0ad7117d3e010d3305ec20ed0860f745e626126fd26ee7dfe422fcb1a9ad2dca5b5ddf97bdfd25e9cad920502d0f6276e68cfc8dc5d0a290168556124ad2a131');

-- Profiles
INSERT INTO profiles (user_id, full_name, gender, dob, marital_status, religion, mother_tongue, education, profession, income, city, country, height, lifestyle_veg, lifestyle_drink, lifestyle_smoke, bio, avatar_color, avatar_text) VALUES
-- 10 Males
(1, 'Rohit Mehta', 'Male', '1995-08-22', 'Never Married', 'Hindu', 'Gujarati', 'MBA in Finance', 'Investment Banker', 2400000, 'Ahmedabad', 'India', 178.0, 'Vegetarian', 'No', 'No', 'Finance professional who loves squash, long drives, and acoustic guitar. Looking for an ambitious and kind partner.', '#1976D2', 'RM'),
(2, 'Vikram Singh', 'Male', '1993-01-15', 'Never Married', 'Sikh', 'Punjabi', 'B.Tech in Computer Science', 'EdTech Co-Founder', 3200000, 'Delhi', 'India', 183.0, 'Non-Vegetarian', 'Socially', 'No', 'Tech entrepreneur and avid road tripper. Believe in mutual respect and pursuing passions together.', '#388E3C', 'VS'),
(3, 'Rahul Verma', 'Male', '1994-06-18', 'Never Married', 'Hindu', 'Hindi', 'MD in Pediatrics', 'Consultant Pediatrician', 2600000, 'Lucknow', 'India', 175.0, 'Non-Vegetarian', 'No', 'No', 'Doctor dedicated to child wellness. Simple lifestyle, love classical literature and badminton.', '#0288D1', 'RV'),
(4, 'Arjun Reddy', 'Male', '1996-03-25', 'Never Married', 'Hindu', 'Telugu', 'MS in Mechanical Engineering', 'Automotive Systems Engineer', 1800000, 'Hyderabad', 'India', 180.0, 'Non-Vegetarian', 'Socially', 'No', 'Passionate about sports cars, weekend cycling, and good coffee. Looking for a cheerful companion.', '#5D4037', 'AR'),
(5, 'Siddharth Nair', 'Male', '1995-10-14', 'Never Married', 'Hindu', 'Malayalam', 'B.Tech & Cloud Specialist', 'Principal Cloud Architect', 2800000, 'Kochi', 'India', 176.0, 'Non-Vegetarian', 'Socially', 'No', 'Calm and optimistic techie. Enjoy coastal travels, documentary films, and experimenting in the kitchen.', '#00796B', 'SN'),
(6, 'Devendra Joshi', 'Male', '1992-12-04', 'Never Married', 'Hindu', 'Marathi', 'Chartered Accountant (FCA)', 'Senior Audit Manager', 2100000, 'Pune', 'India', 172.5, 'Vegetarian', 'No', 'No', 'Grounded family values with modern outlook. Passionate about trek routes in the Western Ghats and chess.', '#D84315', 'DJ'),
(7, 'Kabir Sen', 'Male', '1996-05-19', 'Never Married', 'Hindu', 'Bengali', 'Master in Visual Arts', 'Wildlife Photographer & Filmmaker', 1500000, 'Kolkata', 'India', 177.0, 'Non-Vegetarian', 'Socially', 'No', 'Nature wanderer who tells stories through lenses. Love slow jazz, heritage bookshops, and mountain trails.', '#4E342E', 'KS'),
(8, 'Aditya Kulkarni', 'Male', '1994-09-08', 'Never Married', 'Hindu', 'Kannada', 'B.E & Executive MBA', 'Senior Product Manager', 2900000, 'Bangalore', 'India', 181.0, 'Vegetarian', 'No', 'No', 'Working at a top fintech firm. Fitness enthusiast, marathon runner, and deeply committed to continuous growth.', '#2E7D32', 'AK'),
(9, 'Farhan Ahmed', 'Male', '1995-02-28', 'Never Married', 'Muslim', 'Urdu', 'M.Tech in Structural Engineering', 'Senior Civil Infrastructure Consultant', 1900000, 'Chennai', 'India', 179.0, 'Non-Vegetarian', 'No', 'No', 'Grounded, respectful, and family-oriented. Enjoy cricket matches, architecture history, and weekend gardening.', '#1565C0', 'FA'),
(10, 'Zorawar Gill', 'Male', '1993-07-11', 'Never Married', 'Sikh', 'Punjabi', 'B.Sc Agriculture & Agribusiness', 'Agribusiness Owner', 3500000, 'Chandigarh', 'India', 185.0, 'Non-Vegetarian', 'No', 'No', 'Managing modern organic farmlands. Warm-hearted, fitness-driven, and looking for someone with an infectious smile.', '#6A1B9A', 'ZG'),

-- 10 Females
(11, 'Priya Sharma', 'Female', '1998-04-12', 'Never Married', 'Hindu', 'Hindi', 'M.Tech in Computer Science', 'Senior Software Engineer', 1800000, 'Mumbai', 'India', 163.0, 'Vegetarian', 'No', 'No', 'Software engineer by day and classical dancer at heart. Looking for someone grounded with an easy sense of humor.', '#D32F2F', 'PS'),
(12, 'Ananya Iyer', 'Female', '1997-11-05', 'Never Married', 'Hindu', 'Tamil', 'MS in Data Science', 'Lead Data Scientist', 2200000, 'Bangalore', 'India', 165.0, 'Vegetarian', 'No', 'No', 'Lover of clean code, South Indian filter coffee, and contemporary fiction. Value open minds and kind hearts.', '#7B1FA2', 'AI'),
(13, 'Sneha Patel', 'Female', '1996-09-30', 'Never Married', 'Hindu', 'Gujarati', 'B.Des in Fashion & Textiles', 'Creative Fashion Director', 1600000, 'Surat', 'India', 158.0, 'Vegetarian', 'No', 'No', 'Creative soul who loves interior design, handloom crafts, and baking. Seeking a partner who appreciates honest bonds.', '#F57C00', 'SP'),
(14, 'Aisha Khan', 'Female', '1998-02-14', 'Never Married', 'Muslim', 'Urdu', 'MA in English Literature', 'Content Strategist & Author', 1200000, 'Hyderabad', 'India', 161.0, 'Non-Vegetarian', 'No', 'No', 'Author and creative writer who finds magic in everyday moments. Cherish conversations about books, cinema, and art.', '#C2185B', 'AK'),
(15, 'Dr. Meera Nambiar', 'Female', '1995-03-20', 'Never Married', 'Hindu', 'Malayalam', 'DM Cardiology & MD Medicine', 'Interventional Cardiologist', 3100000, 'Trivandrum', 'India', 164.0, 'Non-Vegetarian', 'No', 'No', 'Doctor passionate about patient care. Love Carnatic music, terrace gardening, and peaceful seaside evenings.', '#00897B', 'MN'),
(16, 'Tanvi Deshmukh', 'Female', '1997-08-16', 'Never Married', 'Hindu', 'Marathi', 'B.Arch & UX Specialization', 'Staff Product Designer', 2400000, 'Mumbai', 'India', 167.0, 'Vegetarian', 'Socially', 'No', 'Passionate about minimalist architecture, ceramics, and weekend trekking. Looking for someone with genuine zest for life.', '#E64A19', 'TD'),
(17, 'Ritika Banerjee', 'Female', '1996-01-29', 'Never Married', 'Hindu', 'Bengali', 'LL.M in Corporate Law', 'Senior Legal Counsel', 2300000, 'Kolkata', 'India', 162.0, 'Non-Vegetarian', 'No', 'No', 'Corporate attorney who balances legal sharpness with a deep love for Rabindra Sangeet and street food trails.', '#3949AB', 'RB'),
(18, 'Pooja Hegde', 'Female', '1998-10-03', 'Never Married', 'Hindu', 'Kannada', 'B.Arch & Urban Planning', 'Architectural Consultant', 1500000, 'Mangalore', 'India', 166.0, 'Vegetarian', 'No', 'No', 'Designing sustainable coastal homes. Enthusiastic swimmer, home chef, and seeker of meaningful companionship.', '#558B2F', 'PH'),
(19, 'Simran Kaur', 'Female', '1997-06-24', 'Never Married', 'Sikh', 'Punjabi', 'M.Ed in Higher Education', 'High School Senior Lecturer', 1100000, 'Amritsar', 'India', 168.0, 'Vegetarian', 'No', 'No', 'Educator shaping young minds. Warm, family-loving, fond of folk poetry, and looking for a caring and genuine partner.', '#8E24AA', 'SK'),
(20, 'Kavya Mehra', 'Female', '1996-12-12', 'Never Married', 'Hindu', 'Hindi', 'MBA in Capital Markets', 'Senior Financial Analyst', 2000000, 'Jaipur', 'India', 160.0, 'Vegetarian', 'No', 'No', 'Heritage and numbers enthusiast. Love Rajasthani miniature painting, exploring palace history, and good debates.', '#AD1457', 'KM'),

-- Admin Profile
(21, 'System Administrator', 'Other', '1990-01-01', 'Never Married', 'Other', 'English', 'Master in Information Security', 'Platform Security & Support Desk', 0, 'Headquarters', 'India', 170.0, 'Vegetarian', 'No', 'No', 'Official Eternal Bond Support & Admin Desk. Here to assist with account verification, safety, and member queries.', '#1E293B', 'ADM'),

-- Kerala & Christian Males (22-27)
(22, 'Rohan Mathew', 'Male', '1994-07-14', 'Never Married', 'Christian', 'Malayalam', 'B.Tech in Naval Architecture', 'Senior Marine Engineer', 2400000, 'Kochi', 'India', 180.0, 'Non-Vegetarian', 'Socially', 'No', 'Marine engineer working with international shipping fleets. Passionate about coastal sailing, badminton, and acoustic guitar. Looking for a grounded Christian partner.', '#0288D1', 'RM'),
(23, 'Mathew Varghese', 'Male', '1995-11-20', 'Never Married', 'Christian', 'Malayalam', 'MBA in Marketing & Logistics', 'Supply Chain Specialist', 1900000, 'Kottayam', 'India', 176.5, 'Non-Vegetarian', 'No', 'No', 'Born and raised in Kottayam. Enjoy landscape photography, road trips through Munnar, and active community involvement. Value honesty and traditional warmth.', '#388E3C', 'MV'),
(24, 'Dr. Thomas Kurian', 'Male', '1993-04-09', 'Never Married', 'Christian', 'Malayalam', 'MS in Orthopedic Surgery', 'Consultant Orthopedic Surgeon', 3100000, 'Thrissur', 'India', 182.0, 'Non-Vegetarian', 'No', 'No', 'Surgeon practicing in Thrissur. Passionate about health camps, fitness, and playing keyboard. Seeking an understanding partner who values family life.', '#1976D2', 'TK'),
(25, 'Vishnu Menon', 'Male', '1996-02-18', 'Never Married', 'Hindu', 'Malayalam', 'M.Tech in AI & Robotics', 'Senior Machine Learning Engineer', 2700000, 'Kozhikode', 'India', 177.0, 'Non-Vegetarian', 'Socially', 'No', 'Calicut native working in deep tech. Big fan of Malabar food, football, and tech podcasts. Seeking a cheerful and progressive partner.', '#D32F2F', 'VM'),
(26, 'Nikhil George', 'Male', '1995-09-03', 'Never Married', 'Christian', 'Malayalam', 'B.Des in Visual Interaction', 'Lead Product Designer', 2200000, 'Kochi', 'India', 175.0, 'Non-Vegetarian', 'Socially', 'No', 'Product designer working remotely from Fort Kochi. Passionate about architecture sketches, artisanal coffee, and cycling along the coastline.', '#7B1FA2', 'NG'),
(27, 'Kevin D''Souza', 'Male', '1994-12-25', 'Never Married', 'Christian', 'English', 'BHM & MBA in Hospitality', 'Luxury Hospitality Manager', 2000000, 'Mumbai', 'India', 179.0, 'Non-Vegetarian', 'Socially', 'No', 'Hospitality professional who loves culinary arts, classic rock, and traveling. Warm-hearted and searching for an affectionate companion.', '#00796B', 'KD'),

-- Kerala & Christian Females (28-33)
(28, 'Dr. Sarah Abraham', 'Female', '1996-08-11', 'Never Married', 'Christian', 'Malayalam', 'MDS in Orthodontics', 'Consultant Orthodontist', 2100000, 'Kochi', 'India', 164.0, 'Non-Vegetarian', 'No', 'No', 'Dental specialist practicing in Ernakulam. Enjoy choral music, indoor gardening, and peaceful backwater cruises. Seeking a caring Christian partner.', '#C2185B', 'SA'),
(29, 'Anju Thomas', 'Female', '1997-03-24', 'Never Married', 'Christian', 'Malayalam', 'B.Tech in Electronics', 'Senior QA Automation Engineer', 1700000, 'Kottayam', 'India', 162.0, 'Non-Vegetarian', 'No', 'No', 'Software engineer from a close-knit Kottayam family. Enjoy baking, badminton, and reading historical fiction. Looking for someone cheerful and caring.', '#F57C00', 'AT'),
(30, 'Rhea Maria Joseph', 'Female', '1998-05-16', 'Never Married', 'Christian', 'Malayalam', 'M.Sc in Environmental Policy', 'Sustainability & Climate Consultant', 1600000, 'Trivandrum', 'India', 165.5, 'Non-Vegetarian', 'No', 'No', 'Working on sustainability solutions. Enjoy nature walks around Ponmudi, pottery, and books. Seeking a partner with an open mind and strong values.', '#AD1457', 'RJ'),
(31, 'Aparna Namboodiri', 'Female', '1997-10-29', 'Never Married', 'Hindu', 'Malayalam', 'MA in English Literature & B.Ed', 'High School Literature Educator', 1100000, 'Palakkad', 'India', 161.0, 'Vegetarian', 'No', 'No', 'Literature teacher who loves classical Carnatic music, temple architecture, and quiet reading. Looking for a cultured, simple, and sincere partner.', '#6A1B9A', 'AN'),
(32, 'Fathima Rasheed', 'Female', '1996-01-19', 'Never Married', 'Muslim', 'Malayalam', 'M.Phil in Clinical Psychology', 'Senior Clinical Psychologist', 1750000, 'Kozhikode', 'India', 163.0, 'Non-Vegetarian', 'No', 'No', 'Practicing psychologist in Calicut. Enjoy deep conversations, pencil sketching, and coastal heritage walks. Looking for an empathetic companion.', '#00897B', 'FR'),
(33, 'Cheryl Fernandes', 'Female', '1997-06-08', 'Never Married', 'Christian', 'English', 'MA in Corporate Communications', 'Senior Brand & PR Consultant', 1950000, 'Mumbai', 'India', 167.0, 'Non-Vegetarian', 'Socially', 'No', 'PR consultant who loves live theatre, weekend fitness, and baking. Seeking an ambitious Christian partner with a great sense of humor.', '#3949AB', 'CF');

-- Partner preferences
INSERT INTO partner_preferences (user_id, min_age, max_age, religion, mother_tongue, min_income, city) VALUES
(1, 24, 30, 'Hindu', 'Gujarati', 1200000, 'Any'),
(2, 24, 31, 'Sikh', 'Punjabi', 1000000, 'Delhi'),
(3, 23, 29, 'Hindu', 'Hindi', 1000000, 'Any'),
(4, 22, 28, 'Hindu', 'Telugu', 1000000, 'Hyderabad'),
(5, 23, 30, 'Hindu', 'Malayalam', 1200000, 'Any'),
(6, 24, 31, 'Hindu', 'Marathi', 1000000, 'Pune'),
(7, 22, 29, 'Hindu', 'Bengali', 800000, 'Kolkata'),
(8, 23, 30, 'Hindu', 'Kannada', 1500000, 'Bangalore'),
(9, 23, 29, 'Muslim', 'Urdu', 800000, 'Any'),
(10, 23, 30, 'Sikh', 'Punjabi', 1000000, 'Chandigarh'),
(11, 26, 33, 'Hindu', 'Hindi', 1800000, 'Any'),
(12, 26, 33, 'Hindu', 'Tamil', 2000000, 'Bangalore'),
(13, 26, 34, 'Hindu', 'Gujarati', 1500000, 'Any'),
(14, 25, 32, 'Muslim', 'Urdu', 1000000, 'Hyderabad'),
(15, 27, 34, 'Hindu', 'Malayalam', 2000000, 'Any'),
(16, 26, 33, 'Hindu', 'Marathi', 1800000, 'Mumbai'),
(17, 26, 34, 'Hindu', 'Bengali', 1500000, 'Any'),
(18, 24, 32, 'Hindu', 'Kannada', 1200000, 'Any'),
(19, 25, 33, 'Sikh', 'Punjabi', 1200000, 'Any'),
(20, 26, 34, 'Hindu', 'Hindi', 1600000, 'Any'),
(21, 18, 70, 'Any', 'Any', 0, 'Any'),
(22, 24, 31, 'Christian', 'Malayalam', 800000, 'Any'),
(23, 23, 29, 'Christian', 'Malayalam', 600000, 'Any'),
(24, 25, 32, 'Christian', 'Malayalam', 1000000, 'Any'),
(25, 23, 30, 'Hindu', 'Malayalam', 1000000, 'Any'),
(26, 24, 31, 'Christian', 'Malayalam', 800000, 'Any'),
(27, 23, 30, 'Christian', 'Any', 800000, 'Any'),
(28, 27, 34, 'Christian', 'Malayalam', 1200000, 'Any'),
(29, 27, 33, 'Christian', 'Malayalam', 1000000, 'Any'),
(30, 26, 33, 'Christian', 'Malayalam', 1000000, 'Trivandrum'),
(31, 27, 34, 'Hindu', 'Malayalam', 1000000, 'Any'),
(32, 27, 34, 'Muslim', 'Malayalam', 1000000, 'Any'),
(33, 27, 33, 'Christian', 'Any', 1200000, 'Any');

-- Mock Interests / Connections
INSERT INTO interests (sender_id, receiver_id, status) VALUES
(1, 11, 'accepted'), -- Rohit & Priya
(2, 13, 'accepted'), -- Vikram & Sneha
(8, 12, 'accepted'), -- Aditya & Ananya
(3, 16, 'pending'),  -- Rahul to Tanvi
(4, 14, 'pending'),  -- Arjun to Aisha
(5, 15, 'pending'),  -- Siddharth to Meera
(10, 19, 'pending'), -- Zorawar to Simran
(22, 28, 'accepted'), -- Rohan Mathew & Dr. Sarah Abraham
(23, 29, 'accepted'), -- Mathew Varghese & Anju Thomas
(24, 30, 'pending'),  -- Dr. Thomas Kurian to Rhea Maria Joseph
(25, 31, 'pending');  -- Vishnu Menon to Aparna Namboodiri

-- Mock Messages
INSERT INTO messages (sender_id, receiver_id, message_text, sent_at) VALUES
(1, 11, 'Hi Priya! I went through your profile and was really impressed by your classical dance journey.', '2026-10-25 10:15:00'),
(11, 1, 'Hello Rohit, thank you so much! I noticed you are in investment banking. Do you travel often for work?', '2026-10-25 10:25:00'),
(1, 11, 'Occasionally between Mumbai and Ahmedabad. It gives me a great chance to explore local cafes!', '2026-10-25 10:35:00'),
(2, 13, 'Hey Sneha! Your design portfolio concepts look fantastic.', '2026-10-26 14:00:00'),
(13, 2, 'Thanks Vikram! Loved the idea behind your EdTech startup as well.', '2026-10-26 14:20:00'),
(8, 12, 'Hi Ananya! Always great to connect with a fellow tech professional in Bangalore.', '2026-10-27 11:00:00'),
(12, 8, 'Hi Aditya! Indeed, small world! Which tech stack does your team primarily focus on?', '2026-10-27 11:15:00'),
(22, 28, 'Hello Dr. Sarah! Loved reading about your orthodontic practice in Ernakulam. Do you also enjoy coastal sailing?', '2026-10-29 11:30:00'),
(28, 22, 'Hi Rohan! Thank you for connecting. Sailing sounds fascinating! I often visit Marine Drive in the evenings.', '2026-10-29 11:45:00'),
(23, 29, 'Hi Anju! It is great to connect with someone from Kottayam. Which part of town are you based in?', '2026-10-29 14:10:00'),
(29, 23, 'Hello Mathew! Nice to meet you. We are located near Kanjikuzhy. How about your family?', '2026-10-29 14:30:00'),
-- Sample Support Messages to Admin
(11, 21, 'Hello Admin support team, could you please explain how profile verification works on this platform?', '2026-10-28 09:30:00'),
(21, 11, 'Hi Priya! Our team verifies photo IDs within 24 hours of submission to guarantee a safe community.', '2026-10-28 09:45:00');
