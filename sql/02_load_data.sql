USE ipl_analytics_db;
SET GLOBAL local_infile = 1;



LOAD DATA LOCAL INFILE 'E:/Documents/Desktop/ipl_cricket_analytics/data/clean/matches_cleaned.csv'
INTO TABLE matches
FIELDS TERMINATED BY ','
ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS
(
    id,
    season,
    @city,
    date,
    @match_type,
    @player_of_match,
    @venue,
    @team1,
    @team2,
    @toss_winner,
    @toss_decision,
    @winner,
    @result,
    @result_margin,
    @target_runs,
    @target_overs,
    @super_over,
    @method,
    @umpire1,
    @umpire2
)
SET
    city = NULLIF(TRIM(@city), ''),
    match_type = NULLIF(TRIM(@match_type), ''),
    player_of_match = NULLIF(TRIM(@player_of_match), ''),
    venue = NULLIF(TRIM(@venue), ''),
    team1 = NULLIF(TRIM(@team1), ''),
    team2 = NULLIF(TRIM(@team2), ''),
    toss_winner = NULLIF(TRIM(@toss_winner), ''),
    toss_decision = NULLIF(TRIM(@toss_decision), ''),
    winner = NULLIF(TRIM(@winner), ''),
    result = NULLIF(TRIM(@result), ''),
    result_margin = NULLIF(TRIM(@result_margin), ''),
    target_runs = NULLIF(TRIM(@target_runs), ''),
    target_overs = NULLIF(TRIM(@target_overs), ''),
    super_over = NULLIF(TRIM(@super_over), ''),
    method = NULLIF(TRIM(@method), ''),
    umpire1 = NULLIF(TRIM(@umpire1), ''),
    umpire2 = NULLIF(TRIM(@umpire2), '');


    
    USE ipl_analytics_db;
TRUNCATE TABLE deliveries;
    
    LOAD DATA LOCAL INFILE 'E:/Documents/Desktop/ipl_cricket_analytics/data/clean/deliveries_cleaned.csv'
INTO TABLE deliveries
FIELDS TERMINATED BY ','
ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS
(
    match_id,
    inning,
    @batting_team,
    @bowling_team,
    over_num,
    ball,
    @batter,
    @bowler,
    @non_striker,
    batsman_runs,
    extra_runs,
    total_runs,
    @extras_type,
    is_wicket,
    @player_dismissed,
    @dismissal_kind,
    @fielder
)
SET
    batting_team = NULLIF(TRIM(@batting_team), ''),
    bowling_team = NULLIF(TRIM(@bowling_team), ''),
    batter = NULLIF(TRIM(@batter), ''),
    bowler = NULLIF(TRIM(@bowler), ''),
    non_striker = NULLIF(TRIM(@non_striker), ''),
    extras_type = NULLIF(TRIM(@extras_type), ''),
    player_dismissed = NULLIF(TRIM(@player_dismissed), ''),
    dismissal_kind = NULLIF(TRIM(@dismissal_kind), ''),
    fielder = NULLIF(TRIM(@fielder), '');
    
    
    SELECT 'matches' AS tbl, COUNT(*) AS rows_loaded FROM matches
UNION ALL
SELECT 'deliveries', COUNT(*) FROM deliveries;
    