import csv
import json
import os
import re
from collections import Counter

RAW_DIR = "/home/antigravity/ipl_data/raw"
CLEAN_DIR = "/home/antigravity/ipl_data/cleaned"
SUMMARY_PATH = "/home/antigravity/ipl_data/cleaning_summary.json"

os.makedirs(CLEAN_DIR, exist_ok=True)

# 1. Season mapping (standardize dual-year labels to actual match calendar year)
SEASON_MAP = {
    "2007/08": "2008",
    "2009/10": "2010",
    "2020/21": "2020",
}

# 2. Missing city imputation (100% deterministic from stadium name)
MISSING_CITY_BY_VENUE = {
    "Dubai International Cricket Stadium": "Dubai",
    "Sharjah Cricket Stadium": "Sharjah",
}

# 3. City name standardization
CITY_MAP = {
    "Bangalore": "Bengaluru",
}

# Venues whose true city is Navi Mumbai (Nerul, Navi Mumbai)
NAVI_MUMBAI_VENUES = {
    "Dr DY Patil Sports Academy",
    "Dr DY Patil Sports Academy, Mumbai",
}

# 4. Canonical venue standardization (removes duplicate city suffixes & renamed stadium splits)
VENUE_MAP = {
    "Arun Jaitley Stadium, Delhi": "Arun Jaitley Stadium",
    "Feroz Shah Kotla": "Arun Jaitley Stadium",
    "Barsapara Cricket Stadium, Guwahati": "Barsapara Cricket Stadium",
    "Bharat Ratna Shri Atal Bihari Vajpayee Ekana Cricket Stadium, Lucknow": (
        "Bharat Ratna Shri Atal Bihari Vajpayee Ekana Cricket Stadium"
    ),
    "Brabourne Stadium, Mumbai": "Brabourne Stadium",
    "Dr DY Patil Sports Academy, Mumbai": "Dr DY Patil Sports Academy",
    "Dr. Y.S. Rajasekhara Reddy ACA-VDCA Cricket Stadium, Visakhapatnam": (
        "Dr. Y.S. Rajasekhara Reddy ACA-VDCA Cricket Stadium"
    ),
    "Eden Gardens, Kolkata": "Eden Gardens",
    "Himachal Pradesh Cricket Association Stadium, Dharamsala": (
        "Himachal Pradesh Cricket Association Stadium"
    ),
    "M Chinnaswamy Stadium, Bengaluru": "M Chinnaswamy Stadium",
    "M.Chinnaswamy Stadium": "M Chinnaswamy Stadium",
    "MA Chidambaram Stadium, Chepauk": "MA Chidambaram Stadium",
    "MA Chidambaram Stadium, Chepauk, Chennai": "MA Chidambaram Stadium",
    "Maharaja Yadavindra Singh International Cricket Stadium, Mullanpur": (
        "Maharaja Yadavindra Singh International Cricket Stadium"
    ),
    "Maharashtra Cricket Association Stadium, Pune": "Maharashtra Cricket Association Stadium",
    "Subrata Roy Sahara Stadium": "Maharashtra Cricket Association Stadium",
    "Narendra Modi Stadium, Ahmedabad": "Narendra Modi Stadium",
    "Sardar Patel Stadium, Motera": "Narendra Modi Stadium",
    "Punjab Cricket Association IS Bindra Stadium, Mohali": (
        "Punjab Cricket Association IS Bindra Stadium"
    ),
    "Punjab Cricket Association IS Bindra Stadium, Mohali, Chandigarh": (
        "Punjab Cricket Association IS Bindra Stadium"
    ),
    "Punjab Cricket Association Stadium, Mohali": (
        "Punjab Cricket Association IS Bindra Stadium"
    ),
    "Rajiv Gandhi International Stadium, Uppal": "Rajiv Gandhi International Stadium",
    "Rajiv Gandhi International Stadium, Uppal, Hyderabad": "Rajiv Gandhi International Stadium",
    "Sawai Mansingh Stadium, Jaipur": "Sawai Mansingh Stadium",
    "Vidarbha Cricket Association Stadium, Jamtha": "Vidarbha Cricket Association Stadium",
    "Wankhede Stadium, Mumbai": "Wankhede Stadium",
    "Zayed Cricket Stadium, Abu Dhabi": "Sheikh Zayed Stadium",
}

# 5. Renamed / spelling-variant franchise names (same legal franchise entity only)
# Note: Deccan Chargers, Pune Warriors, and Gujarat Lions are intentionally kept
# separate from Sunrisers Hyderabad, Rising Pune Supergiant, and Gujarat Titans
# because they are distinct IPL franchises.
TEAM_MAP = {
    "Rising Pune Supergiants": "Rising Pune Supergiant",
    "Royal Challengers Bangalore": "Royal Challengers Bengaluru",
    "Delhi Daredevils": "Delhi Capitals",
    "Kings XI Punjab": "Punjab Kings",
}

# 6. Verified duplicate player names (confirmed against official match scorecards)
# - Arshad Khan (2) in match 1426266 (2024-04-14, LSG vs KKR) -> Arshad Khan
# - NA Saini in match 1359478 (2023-04-02, RR vs SRH) -> Navdeep Saini
PLAYER_MAP = {
    "Arshad Khan (2)": "Arshad Khan",
    "NA Saini": "Navdeep Saini",
}

NULL_TOKENS = {"na", "n/a", "null", "none", "nan"}


def clean_text(val: str) -> tuple[str, bool]:
    """Trim surrounding whitespace and collapse repeated internal spaces."""
    cleaned = re.sub(r"\s+", " ", val.strip())
    return cleaned, (cleaned != val)


def normalize_null(val: str) -> tuple[str, bool]:
    """Convert literal null-token strings (e.g. 'NA') to empty CSV null."""
    if val != "" and val.lower() in NULL_TOKENS:
        return "", True
    return val, False


def clean_matches(stats: dict) -> list[str]:
    in_path = os.path.join(RAW_DIR, "matches.csv")
    out_path = os.path.join(CLEAN_DIR, "matches_cleaned.csv")
    changes = Counter()
    detail_counts = Counter()

    with open(in_path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        rows = list(reader)

    before_rows = len(rows)
    orig_unique_venues = len(set(r["venue"] for r in rows))
    seen_rows = set()
    cleaned_rows = []
    match_order = {}

    for row in rows:
        # Step A: trim/collapse whitespace on all fields
        for col in fieldnames:
            new_val, changed = clean_text(row[col])
            if changed:
                changes[f"whitespace:{col}"] += 1
            row[col] = new_val

        # Step B: standardize season
        orig_season = row["season"]
        if orig_season in SEASON_MAP:
            row["season"] = SEASON_MAP[orig_season]
            changes["season_standardized"] += 1
            detail_counts[f"season:{orig_season}->{row['season']}"] += 1

        # Step C: impute missing city deterministically from venue BEFORE venue rename
        orig_venue = row["venue"]
        if row["city"].lower() in NULL_TOKENS or row["city"] == "":
            if orig_venue in MISSING_CITY_BY_VENUE:
                row["city"] = MISSING_CITY_BY_VENUE[orig_venue]
                changes["city_imputed"] += 1
                detail_counts[f"city_imputed:{orig_venue}->{row['city']}"] += 1

        # Step D: standardize city name
        if orig_venue in NAVI_MUMBAI_VENUES and row["city"] == "Mumbai":
            row["city"] = "Navi Mumbai"
            changes["city_standardized"] += 1
            detail_counts[f"city:Mumbai->{row['city']} ({orig_venue})"] += 1
        elif row["city"] in CITY_MAP:
            old_city = row["city"]
            row["city"] = CITY_MAP[old_city]
            changes["city_standardized"] += 1
            detail_counts[f"city:{old_city}->{row['city']}"] += 1

        # Step E: standardize venue name
        if orig_venue in VENUE_MAP:
            row["venue"] = VENUE_MAP[orig_venue]
            changes["venue_standardized"] += 1
            detail_counts[f"venue:{orig_venue}->{row['venue']}"] += 1

        # Step F: standardize team names
        for tcol in ("team1", "team2", "toss_winner", "winner"):
            if row[tcol] in TEAM_MAP:
                old_t = row[tcol]
                row[tcol] = TEAM_MAP[old_t]
                changes[f"team_standardized:{tcol}"] += 1
                detail_counts[f"team:{old_t}->{row[tcol]}"] += 1

        # Step G: standardize verified duplicate player names
        if row["player_of_match"] in PLAYER_MAP:
            old_p = row["player_of_match"]
            row["player_of_match"] = PLAYER_MAP[old_p]
            changes["player_standardized:player_of_match"] += 1
            detail_counts[f"player:{old_p}->{row['player_of_match']}"] += 1

        # Step H: normalize literal null tokens ('NA', etc.) to empty CSV null ""
        for col in fieldnames:
            old_val = row[col]
            new_val, changed = normalize_null(old_val)
            if changed:
                changes[f"null_normalized:{col}"] += 1
            row[col] = new_val

        # Exact duplicate guard
        key = tuple(row[c] for c in fieldnames)
        if key in seen_rows:
            changes["exact_duplicate_removed"] += 1
            continue
        seen_rows.add(key)
        cleaned_rows.append(row)

    # Sort chronologically by (date, int(id))
    cleaned_rows.sort(key=lambda r: (r["date"], int(r["id"])))
    for idx, r in enumerate(cleaned_rows):
        match_order[r["id"]] = idx

    # Write clean UTF-8 LF CSV
    with open(out_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(cleaned_rows)

    stats["matches"] = {
        "rows_before": before_rows,
        "rows_after": len(cleaned_rows),
        "rows_removed": before_rows - len(cleaned_rows),
        "unique_venues_before": orig_unique_venues,
        "unique_venues_after": len(set(r["venue"] for r in cleaned_rows)),
        "unique_cities_after": len(set(r["city"] for r in cleaned_rows if r["city"])),
        "unique_teams_after": len(
            {r[c] for r in cleaned_rows for c in ("team1", "team2", "toss_winner", "winner") if r[c]}
        ),
        "changes": dict(sorted(changes.items())),
        "detail_counts": dict(sorted(detail_counts.items())),
    }
    return match_order


def clean_deliveries(match_order: dict, stats: dict):
    in_path = os.path.join(RAW_DIR, "deliveries.csv")
    out_path = os.path.join(CLEAN_DIR, "deliveries_cleaned.csv")
    changes = Counter()
    detail_counts = Counter()

    with open(in_path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        rows = list(reader)

    before_rows = len(rows)
    seen_rows = set()
    cleaned_rows = []

    for row in rows:
        # Step A: trim/collapse whitespace
        for col in fieldnames:
            new_val, changed = clean_text(row[col])
            if changed:
                changes[f"whitespace:{col}"] += 1
            row[col] = new_val

        # Step B: standardize team names
        for tcol in ("batting_team", "bowling_team"):
            if row[tcol] in TEAM_MAP:
                old_t = row[tcol]
                row[tcol] = TEAM_MAP[old_t]
                changes[f"team_standardized:{tcol}"] += 1
                detail_counts[f"team:{old_t}->{row[tcol]}"] += 1

        # Step C: standardize verified duplicate player names
        for pcol in ("batter", "bowler", "non_striker", "player_dismissed", "fielder"):
            if row[pcol] in PLAYER_MAP:
                old_p = row[pcol]
                row[pcol] = PLAYER_MAP[old_p]
                changes[f"player_standardized:{pcol}"] += 1
                detail_counts[f"player:{old_p}->{row[pcol]}"] += 1

        # Step D: normalize literal null tokens ('NA', etc.) to empty CSV null ""
        for col in fieldnames:
            old_val = row[col]
            new_val, changed = normalize_null(old_val)
            if changed:
                changes[f"null_normalized:{col}"] += 1
            row[col] = new_val

        # Exact duplicate guard
        key = tuple(row[c] for c in fieldnames)
        if key in seen_rows:
            changes["exact_duplicate_removed"] += 1
            continue
        seen_rows.add(key)
        cleaned_rows.append(row)

    # Sort deterministically in match chronological & ball order
    cleaned_rows.sort(
        key=lambda r: (
            match_order.get(r["match_id"], 999999),
            int(r["inning"]),
            int(r["over"]),
            int(r["ball"]),
        )
    )

    with open(out_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(cleaned_rows)

    stats["deliveries"] = {
        "rows_before": before_rows,
        "rows_after": len(cleaned_rows),
        "rows_removed": before_rows - len(cleaned_rows),
        "unique_teams_after": len(
            {r[c] for r in cleaned_rows for c in ("batting_team", "bowling_team")}
        ),
        "unique_batters_after": len({r["batter"] for r in cleaned_rows}),
        "unique_bowlers_after": len({r["bowler"] for r in cleaned_rows}),
        "unique_non_strikers_after": len({r["non_striker"] for r in cleaned_rows}),
        "unique_dismissed_after": len({r["player_dismissed"] for r in cleaned_rows if r["player_dismissed"]}),
        "unique_fielders_after": len({r["fielder"] for r in cleaned_rows if r["fielder"]}),
        "changes": dict(sorted(changes.items())),
        "detail_counts": dict(sorted(detail_counts.items())),
    }


def main():
    stats = {}
    match_order = clean_matches(stats)
    clean_deliveries(match_order, stats)
    with open(SUMMARY_PATH, "w", encoding="utf-8") as f:
        json.dump(stats, f, indent=2)
    print("Cleaning complete!")
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
