CREATE DATABASE IF NOT EXISTS ipl_analytics_db;
USE ipl_analytics_db;

DROP TABLE IF EXISTS deliveries;
DROP TABLE IF EXISTS matches;

CREATE TABLE matches (
    id INT PRIMARY KEY,
    season INT NOT NULL,
    city VARCHAR(60),
    date DATE NOT NULL,
    match_type VARCHAR(30),
    player_of_match VARCHAR(100),
    venue VARCHAR(160),
    team1 VARCHAR(60),
    team2 VARCHAR(60),
    toss_winner VARCHAR(60),
    toss_decision VARCHAR(20),
    winner VARCHAR(60),
    result VARCHAR(30),
    result_margin INT NULL,
    target_runs INT NULL,
    target_overs DECIMAL(4,1) NULL,
    super_over VARCHAR(5),
    method VARCHAR(30),
    umpire1 VARCHAR(100),
    umpire2 VARCHAR(100),
    INDEX idx_matches_season (season),
    INDEX idx_matches_winner (winner)
);

CREATE TABLE deliveries (
    delivery_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    match_id INT NOT NULL,
    inning INT NOT NULL,
    batting_team VARCHAR(60),
    bowling_team VARCHAR(60),
    over_num INT NOT NULL,
    ball INT NOT NULL,
    phase VARCHAR(15) GENERATED ALWAYS AS (
        CASE
            WHEN over_num < 6 THEN 'Powerplay'
            WHEN over_num < 16 THEN 'Middle'
            ELSE 'Death'
        END
    ) STORED,
    batter VARCHAR(100),
    bowler VARCHAR(100),
    non_striker VARCHAR(100),
    batsman_runs INT NOT NULL,
    extra_runs INT NOT NULL,
    total_runs INT NOT NULL,
    extras_type VARCHAR(30),
    is_wicket TINYINT(1) NOT NULL,
    player_dismissed VARCHAR(100),
    dismissal_kind VARCHAR(50),
    fielder VARCHAR(100),
    INDEX idx_deliv_match (match_id),
    INDEX idx_deliv_batter (batter),
    INDEX idx_deliv_bowler (bowler),
    INDEX idx_deliv_phase (phase),
    CONSTRAINT fk_deliveries_match
        FOREIGN KEY (match_id) REFERENCES matches(id)
);