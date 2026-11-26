-- ============================================================
--  TimeSense Database Schema
--  Run this file in MySQL Workbench or MySQL CLI:
--      source /path/to/schema.sql
-- ============================================================

CREATE DATABASE IF NOT EXISTS timesense_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE timesense_db;

-- ── Users ────────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS users (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    name          VARCHAR(100)  NOT NULL,
    email         VARCHAR(150)  NOT NULL UNIQUE,
    password_hash VARCHAR(255)  NOT NULL,
    role          ENUM('employee','manager') DEFAULT 'employee',
    department    VARCHAR(100)  DEFAULT 'General',
    created_at    TIMESTAMP     DEFAULT CURRENT_TIMESTAMP
);

-- ── Projects ─────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS projects (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(150) NOT NULL,
    description TEXT,
    client      VARCHAR(100),
    status      ENUM('active','completed','on_hold') DEFAULT 'active',
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ── Categories ───────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS categories (
    id    INT AUTO_INCREMENT PRIMARY KEY,
    name  VARCHAR(60)  NOT NULL UNIQUE,
    color VARCHAR(7)   DEFAULT '#4e73df'
);

-- ── Timesheet Entries ────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS timesheet_entries (
    id                    INT AUTO_INCREMENT PRIMARY KEY,
    user_id               INT            NOT NULL,
    project_id            INT            NOT NULL,
    category_id           INT,
    date                  DATE           NOT NULL,
    hours                 DECIMAL(4,2)   NOT NULL,
    description           TEXT           NOT NULL,
    ai_suggested_category VARCHAR(60),
    ai_confidence         DECIMAL(5,4)   DEFAULT 0,
    is_confirmed          TINYINT(1)     DEFAULT 0,
    created_at            TIMESTAMP      DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id)     REFERENCES users(id)      ON DELETE CASCADE,
    FOREIGN KEY (project_id)  REFERENCES projects(id)   ON DELETE CASCADE,
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET NULL
);

-- ── Seed: Default Categories ──────────────────────────────────────────────────
INSERT IGNORE INTO categories (name, color) VALUES
    ('Development',   '#4e73df'),
    ('Testing',       '#1cc88a'),
    ('Meeting',       '#36b9cc'),
    ('Design',        '#f6c23e'),
    ('Documentation', '#858796'),
    ('Deployment',    '#e74a3b'),
    ('Research',      '#fd7e14'),
    ('Management',    '#6f42c1');

-- ── Seed: Demo Projects ───────────────────────────────────────────────────────
INSERT IGNORE INTO projects (name, description, client, status) VALUES
    ('E-Commerce Platform', 'Online shopping portal rebuild',     'RetailCo Ltd',     'active'),
    ('HR Management System','Internal HR tool with analytics',   'Internal',         'active'),
    ('Mobile Banking App',  'iOS & Android banking application',  'FinBank Corp',     'active'),
    ('AI Chatbot POC',      'Proof of concept NLP chatbot',       'TechStart Inc',    'on_hold'),
    ('Legacy Migration',    'Migrating monolith to microservices','Internal',         'completed');

-- ── Seed: Demo Manager Account (password: Admin@123) ─────────────────────────
-- bcrypt hash is generated at runtime by Flask; run app once to register.
-- Or use the /register endpoint with role=manager.
