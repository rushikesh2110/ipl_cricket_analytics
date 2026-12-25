USE ipl_analytics_db;

-- Sanity check
SELECT 'matches' AS tbl, COUNT(*) AS rows_loaded FROM matches
UNION ALL
SELECT 'deliveries', COUNT(*) FROM deliveries;

-- Batting KPIs view (by season, batter, phase)
CREATE OR REPLACE VIEW vw_batting_kpis AS
SELECT
    m.season,
    d.batting_team,
    d.batter,
    d.phase,
    COUNT(DISTINCT d.match_id) AS innings_played,
    COUNT(*) AS balls_faced,
    SUM(d.batsman_runs) AS runs_scored,
    SUM(CASE WHEN d.batsman_runs = 4 THEN 1 ELSE 0 END) AS fours,
    SUM(CASE WHEN d.batsman_runs = 6 THEN 1 ELSE 0 END) AS sixes,
    SUM(CASE WHEN d.player_dismissed = d.batter THEN 1 ELSE 0 END) AS dismissals,
    ROUND(SUM(d.batsman_runs) * 100.0 / NULLIF(COUNT(*), 0), 2) AS strike_rate
FROM deliveries d
JOIN matches m ON d.match_id = m.id
GROUP BY m.season, d.batting_team, d.batter, d.phase;

-- Bowling KPIs view (excluding run-outs/retired from bowler wickets)
CREATE OR REPLACE VIEW vw_bowling_kpis AS
SELECT
    m.season,
    d.bowling_team,
    d.bowler,
    d.phase,
    COUNT(DISTINCT d.match_id) AS matches_bowled,
    COUNT(*) AS balls_bowled,
    SUM(d.total_runs) AS runs_conceded,
    SUM(
        CASE
            WHEN d.is_wicket = 1
                 AND COALESCE(d.dismissal_kind, '') NOT IN (
                     'run out', 'retired hurt', 'retired out', 'obstructing the field'
                 )
            THEN 1 ELSE 0
        END
    ) AS wickets,
    ROUND(SUM(d.total_runs) * 6.0 / NULLIF(COUNT(*), 0), 2) AS economy
FROM deliveries d
JOIN matches m ON d.match_id = m.id
GROUP BY m.season, d.bowling_team, d.bowler, d.phase;










SELECT COUNT(*) AS current_deliveries_rows FROM deliveries;




USE ipl_analytics_db;

-- 1. Row count (expected: 1095)
SELECT COUNT(*) AS total_matches FROM matches;

-- 2. Season range & match count per season
SELECT
    season,
    COUNT(*) AS matches_count,
    MIN(date) AS first_match,
    MAX(date) AS last_match
FROM matches
GROUP BY season
ORDER BY season;

-- 3. Sample rows & check NULL winners (no-result/abandoned matches)
SELECT id, season, date, city, team1, team2, winner, result, result_margin
FROM matches
ORDER BY date DESC
LIMIT 10;

SELECT COUNT(*) AS null_winners
FROM matches
WHERE winner IS NULL OR TRIM(winner) = '';

-- 4. Top teams by wins
SELECT winner AS team, COUNT(*) AS wins
FROM matches
WHERE winner IS NOT NULL
GROUP BY winner
ORDER BY wins DESC
LIMIT 10;