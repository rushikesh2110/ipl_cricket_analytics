# IPL Cricket Data Analytics Project

## Project Overview
This project focuses on analyzing Indian Premier League (IPL) match and ball-by-ball delivery data to understand team performance, batting and bowling efficiency, season trends, and the impact of toss decisions and venues on match outcomes.  
The objective is to transform raw cricket data into meaningful analytical insights using MySQL and an interactive 3-page Power BI dashboard.

## Tools & Technologies
- **SQL (MySQL):** Relational database setup (`ipl_analytics_db`), joins, aggregations, window functions, and analytical queries across `matches` and `deliveries` tables.
- **Power BI (DirectQuery):** Interactive 3-page dashboard with DAX measures, dynamic slicers, scatter plots, and clean portfolio-ready styling (DIN font).
- **Microsoft Excel:** Initial data inspection and preparation.
- **Data Modeling & DAX:** Handling Boolean vs. integer logic (`is_wicket`), percentage formatting (`Boundary %`, `Dot Ball %`), and adapting calculations for DirectQuery constraints.

## Project Structure
```text
IPL-Cricket-Data-Analytics/
│
├── Dashboard/
│   └── IPL_Analytics_Dashboard.pbix
│
├── SQL/
│   └── IPL_Analysis.sql
│
├── Data/
│   └── Cleaned_CSV_Files/
│
├── Export/
│   ├── Page1_Overview.png
│   ├── Page2_Batting_Bowling_Explorer.png
│   └── Page3_Venue_Toss_Deep_Dive.png
│
└── README.md
Analytical Objectives
Analyze overall IPL tournament metrics (total matches, runs, wickets, and bowling economy).

Track season-by-season scoring and toss decision trends.

Identify top-performing franchises, highest run scorers, and leading wicket takers.

Evaluate batter and bowler efficiency across match phases (Strike Rate vs. Average; Economy vs. Dot Ball %).

Examine venue-wise match counts, toss win percentages, and Chase vs. Defend outcomes.

SQL Analysis
SQL (ipl_analytics_db) was used to store, relate, and explore the matches and deliveries datasets using:

SELECT, WHERE, ORDER BY

GROUP BY and HAVING

INNER JOIN and LEFT JOIN

Subqueries and CASE WHEN statements

Common Table Expressions (CTEs)

Window Functions

Aggregate Functions

Power BI Dashboard
An interactive 3-page Power BI dashboard was built on top of MySQL using DirectQuery:

Overview:

KPI Cards: Total Matches, Total Runs, Total Wickets, and Bowling Economy.

Season Trend line chart, Top Winners bar chart, Top 10 Run/Wicket Takers, and Toss Decision donut chart.

Batting & Bowling Explorer:

Interactive slicers for Phase and Season.

Qualified Batter and Bowler performance tables with phase-wise breakdowns.

Scatter Plots: Strike Rate vs. Average (Batting) and Economy vs. Dot Ball % (Bowling).

Venue & Toss Deep Dive:

Venue Win Rate Summary table (Venue, Total Matches, Toss Win %).

Toss Decision Trend by Season (bat vs. field).

Chase vs. Defend Wins bar chart (wickets = 578 chase wins vs. runs = 498 defend wins).

Dashboard Preview
Dashboard screenshots for all three pages are available in the Export folder.

Key Analytical Insights
Chasing vs. Defending: Teams chasing (wickets = 578 wins) have outperformed teams defending totals (runs = 498 wins) across the analyzed IPL matches.

Venue & Toss Impact: Toss win rates vary by stadium—for example, Narendra Modi Stadium recorded 36 matches with a 50.0% toss win rate, highlighting balanced toss outcomes compared to venues with stronger toss advantages.

Toss Decision Shifts: The season-wise trend chart captures how captains' preference between batting first (bat) and fielding first (field) evolved over time.

Player Efficiency: Separating qualified batters and bowlers by phase (and plotting Strike Rate vs. Average and Economy vs. Dot Ball %) distinguishes high-impact players from pure volume performers.

Conclusion
This project demonstrates practical Data Analytics skills, including relational database management in MySQL, DirectQuery modeling in Power BI, DAX troubleshooting, and multi-page visual storytelling. It showcases the ability to convert real-world sports data into an interactive, portfolio-ready analytical product.

Author: Rushikesh Purushottam Bombale

Skills: SQL | Power BI | Excel | Data Analytics