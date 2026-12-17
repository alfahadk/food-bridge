-- Food Bridge: MySQL schema
-- The app creates these tables automatically on first start (see init_db() in app.py).
-- This file documents them, and you can run it by hand if you prefer.

USE foodbridge;

CREATE TABLE IF NOT EXISTS listings (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    donor_name    VARCHAR(120) NOT NULL,
    donor_phone   VARCHAR(20)  NOT NULL,
    food_name     VARCHAR(200) NOT NULL,
    category      VARCHAR(60),
    food_type     VARCHAR(20),
    suitable_for  VARCHAR(20),
    quantity      DOUBLE       NOT NULL,
    unit          VARCHAR(20),
    prepared_at   DATETIME,
    best_before   DATETIME     NOT NULL,
    area          VARCHAR(80),
    address       VARCHAR(255),
    notes         TEXT,
    status        VARCHAR(20)  NOT NULL DEFAULT 'Available',
    created_at    DATETIME     NOT NULL,
    INDEX idx_status_expiry (status, best_before),
    INDEX idx_donor (donor_phone)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS requests (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    listing_id      INT          NOT NULL,
    requester_name  VARCHAR(120),
    requester_phone VARCHAR(20),
    requester_role  VARCHAR(40),
    quantity        DOUBLE       NOT NULL,
    pickup_time     VARCHAR(20),
    message         TEXT,
    status          VARCHAR(20)  NOT NULL DEFAULT 'Pending',
    created_at      DATETIME     NOT NULL,
    INDEX idx_requester (requester_phone),
    CONSTRAINT fk_request_listing FOREIGN KEY (listing_id)
        REFERENCES listings(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

