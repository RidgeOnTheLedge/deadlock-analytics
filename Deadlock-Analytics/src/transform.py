import duckdb
import pandas as pd

con = duckdb.connect()

con.sql("""
    INSTALL ducklake; LOAD ducklake;
    INSTALL httpfs; LOAD httpfs;
    INSTALL postgres; LOAD postgres;
    ATTACH 'dbname=postgres@localhost user=postgres@localhost password=postgres host=localhost port=5432' AS pg_db (TYPE postgres);
    ATTACH 'ducklake:https://data.deadlock-api.com/v1/catalog.ducklake' AS lake (
        READ_ONLY,
        DATA_PATH 'https://data.deadlock-api.com/v1/',
        OVERRIDE_DATA_PATH true
    );
""")

print(con.sql("""
    SELECT min(start_time), max(start_time), count(*)
    FROM lake.match_player
    WHERE start_time >= TIMESTAMP '2026-11-29 00:00:00'
""").df())

silver_matches_df = con.sql("""
    SELECT DISTINCT 
        match_id,
        start_time,
        winning_team,
        duration_s,
        match_outcome,
        average_badge,
        rewards_eligible
        -- , banned_hero_ids
    FROM lake.match_player
    WHERE start_time >= TIMESTAMP '2026-11-29 20:00:00'
    ORDER BY match_id DESC
    LIMIT 100
""").df()

# 1. Print the total number of rows and columns
print(f"Rows returned: {len(silver_matches_df)}")

# 2. Print the first 10 rows as a clean text table (avoids "..." truncation)
print(silver_matches_df.head(10).to_string())

# columns = [
#     "match_id",
#     "start_time",
#     "winning_team",
#     "duration_s",
#     "match_outcome",
#     "average_badge",
#     "rewards_eligible"
# ]  # possibly add "banned_hero_ids"
