-- ======================================
-- ADMIN USER
-- ======================================
INSERT INTO users (email, password_hash, role)
VALUES (
  'admin@gmail.com',
  '$2b$12$61y6smBAgx2cpdgf.S90D.G8tzkAKR7oISXXW77M96rzanSbMfK.a',
  'admin'
);

-- pass : admin123
-- ======================================
-- ADVERTISERS USERS
-- advertiser_id must match advertisers table
-- ======================================

INSERT INTO users (email, password_hash, role) VALUES
('alpha@ads.com', '$2b$12$aSHjq3V3comTwKB/t8ZDaedpy33hFGuKV1D30tPs1XsTgAoXocwA2', 'advertiser'),
('beta@ads.com',  '$2b$12$aSHjq3V3comTwKB/t8ZDaedpy33hFGuKV1D30tPs1XsTgAoXocwA2', 'advertiser'),
('gamma@ads.com', '$2b$12$aSHjq3V3comTwKB/t8ZDaedpy33hFGuKV1D30tPs1XsTgAoXocwA2', 'advertiser');

-- Pass: pass123