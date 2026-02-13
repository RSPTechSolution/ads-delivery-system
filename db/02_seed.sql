-- =========================================
-- SEED DATA : 10 ADVERTISERS
-- =========================================
INSERT INTO advertisers (name, status) VALUES
('Advertiser Alpha','active'),
('Advertiser Beta','active'),
('Advertiser Gamma','active'),
('Advertiser Delta','active'),
('Advertiser Epsilon','active'),
('Advertiser Zeta','active'),
('Advertiser Eta','active'),
('Advertiser Theta','active'),
('Advertiser Iota','active'),
('Advertiser Kappa','active');


-- =========================================
-- SEED DATA : 10 CAMPAIGNS (all leaderboard)
-- =========================================
INSERT INTO campaigns (
  advertiser_id,
  name,
  placement_type,
  redirect_url,
  target_share,
  status,
  start_date,
  end_date
) VALUES
(1,'Leaderboard Campaign A','leaderboard','https://www.google.com',30,'active',CURRENT_DATE,CURRENT_DATE + INTERVAL '30 days'),
(2,'Leaderboard Campaign B','leaderboard','https://www.google.com',20,'active',CURRENT_DATE,CURRENT_DATE + INTERVAL '30 days'),
(3,'Leaderboard Campaign C','leaderboard','https://www.google.com',30,'active',CURRENT_DATE,CURRENT_DATE + INTERVAL '30 days'),
(4,'Leaderboard Campaign D','leaderboard','https://www.google.com',10,'active',CURRENT_DATE,CURRENT_DATE + INTERVAL '30 days'),
(5,'Leaderboard Campaign E','leaderboard','https://www.google.com',10,'active',CURRENT_DATE,CURRENT_DATE + INTERVAL '30 days'),
(6,'Leaderboard Campaign F','leaderboard','https://www.google.com',25,'active',CURRENT_DATE,CURRENT_DATE + INTERVAL '30 days'),
(7,'Leaderboard Campaign G','leaderboard','https://www.google.com',9,'active',CURRENT_DATE,CURRENT_DATE + INTERVAL '30 days'),
(8,'Leaderboard Campaign H','leaderboard','https://www.google.com',10,'active',CURRENT_DATE,CURRENT_DATE + INTERVAL '30 days'),
(9,'Leaderboard Campaign I','leaderboard','https://www.google.com',30,'active',CURRENT_DATE,CURRENT_DATE + INTERVAL '30 days'),
(10,'Leaderboard Campaign J','leaderboard','https://www.google.com',20,'active',CURRENT_DATE,CURRENT_DATE + INTERVAL '30 days');


-- =========================================
-- SEED DATA : 10 CREATIVES
-- (different images so you can see rotation)
-- =========================================
INSERT INTO creatives (campaign_id, media_url, status) VALUES
(1,'https://media.potatopro.com/pulsemaster-new-leaderboard-20260110.mp4','active'),
(1,'https://media.potatopro.com/elea-leaderboad-20241112.jpg','active'),
(2,'https://media.potatopro.com/elea-leaderboad-20241112.mp4','active'),
(1,'https://media.potatopro.com/heat-and-control-leaderboard-20250622.jpg','active'),
(3,'https://media.potatopro.com/heat-and-control-leaderboard-20250622.mp4','active'),
(4,'https://media.potatopro.com/elea-leaderboad-20241112.jpg','active'),
(5,'https://media.potatopro.com/tomra-leaderboar-20251224.jpg','active'),
(6,'https://media.potatopro.com/heat-and-control-leaderboard-20250622.jpg','active'),
(7,'https://media.potatopro.com/pulsemaster-leaderboard-20260110.jpg','active'),
(8,'https://media.potatopro.com/international-food-and-consumable-goods-egypt-newsletterbutton-20240314.jpg','active'),
(9,'https://media.potatopro.com/avr-leaderboard-20251220.jpg','active'),
(10,'https://media.potatopro.com/potatoexp-dallas-leaderboard-20250915.jpg','active');

INSERT INTO campaign_focus_areas (campaign_id, focus_area) VALUES
(1,'cutting'),
(1,'sorting'),
(2,'processing'),
(2,'packaging'),
(3,'cutting'),
(3,'processing'),
(4,'storage'),
(5,'packaging'),
(6,'sorting'),
(6,'processing'),
(7,'cutting'),
(8,'storage'),
(8,'processing'),
(9,'packaging'),
(9,'sorting'),
(10,'cutting'),
(10,'storage');

INSERT INTO campaign_capabilities (campaign_id, capability) VALUES
(1,'automation'),
(1,'grading'),
(2,'washing'),
(3,'processing'),
(3,'peeling'),
(4,'freezing'),
(5,'automation'),
(5,'processing'),
(6,'grading'),
(7,'washing'),
(7,'processing'),
(8,'freezing'),
(8,'automation'),
(9,'grading'),
(9,'peeling'),
(10,'processing');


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

INSERT INTO users (email, password_hash, role, advertiser_id) VALUES
('alpha@ads.com', '$2b$12$aSHjq3V3comTwKB/t8ZDaedpy33hFGuKV1D30tPs1XsTgAoXocwA2', 'advertiser', 1),
('beta@ads.com',  '$2b$12$aSHjq3V3comTwKB/t8ZDaedpy33hFGuKV1D30tPs1XsTgAoXocwA2', 'advertiser', 2),
('gamma@ads.com', '$2b$12$aSHjq3V3comTwKB/t8ZDaedpy33hFGuKV1D30tPs1XsTgAoXocwA2', 'advertiser', 3);

-- Pass: pass123