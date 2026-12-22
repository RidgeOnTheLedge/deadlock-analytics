# Table schemas for the Deadlock pipeline.

# Match-level columns
SILVER_MATCHES_COLS = {
    "match_id": "BIGINT PRIMARY KEY",
    "start_time": "TIMESTAMP",
    "winning_team": "VARCHAR",
    "duration_s": "BIGINT",
    "match_outcome": "VARCHAR",
    "average_badge": "BIGINT",
}

# Player-level columns

BRONZE_PLAYERS_COLS = {
    "match_id": "BIGINT",
    "account_id": "BIGINT",
    "hero_id": "SMALLINT",
    "player_slot": "BIGINT",
    "team": "VARCHAR",
    "party": "BIGINT",
    "kills": "BIGINT",
    "deaths": "BIGINT",
    "assists": "BIGINT",
    "net_worth": "BIGINT",
    "last_hits": "BIGINT",
    "denies": "BIGINT",
    "ability_points": "BIGINT",
    "assigned_lane": "BIGINT",
    "player_level": "BIGINT",
    "hero_xp": "BIGINT",
    "mvp_rank": "BIGINT",
    "won": "BOOLEAN",
    "rewards_eligible": "BOOLEAN",
    "player_match_outcome": "VARCHAR",
    "abandon_match_time_s": "BIGINT",
    "hero_build_id": "BIGINT",
    "pregame_hero_id": "BIGINT",
    "player_rank_initial_display_rank": "BIGINT",
    "player_rank_initial_flat_progress": "BIGINT",
    "player_rank_final_flat_progress": "BIGINT",
    "player_rank_desired_progress_change": "BIGINT",
    "player_rank_initial_calibration_games": "BIGINT",
    "player_rank_initial_demotion_protection_games": "BIGINT",
    "player_rank_consumed_demotion_protection": "BOOLEAN",
    "player_rank_initial_win_streak": "BIGINT",
}

BRONZE_STATS_COLS = {
    "match_id": "BIGINT",
    "account_id": "BIGINT",
    "hero_id": "SMALLINT",
    "player_match_outcome": "VARCHAR",
    "time_stamp_s": "BIGINT",
    "net_worth": "BIGINT",
    "level": "BIGINT",
    "kills": "BIGINT",
    "deaths": "BIGINT",
    "assists": "BIGINT",
    "creep_kills": "BIGINT",
    "neutral_kills": "BIGINT",
    "denies": "BIGINT",
    "player_damage": "BIGINT",
    "player_damage_taken": "BIGINT",
    "player_healing": "BIGINT",
    "boss_damage": "BIGINT",
    "shots_hit": "BIGINT",
    "shots_missed": "BIGINT",
}

# Nested fields in the raw data that get flattened/split out
NESTED_PREFIXES = [
    "objectives",
    "mid_boss",
    "street_brawl_rounds",
    "book_reward",
    "death_details",
    "items",
    "stats",
    "power_up_buffs",
    "accolades",
    "hero_xp_rewards",
    "hero_release_votes",
]


ARRAY_TABLES = {
    "bronze_stats": ("stats", {"match_id", "account_id", "hero_id",
                               "player_match_outcome"}),
}

SCHEMAS = {
    # "silver_matches": SILVER_MATCHES_COLS,
    # "bronze_players": BRONZE_PLAYERS_COLS,
    # "bronze_stats" : BRONZE_STATS_COLS,
    "my_players" : BRONZE_PLAYERS_COLS
}
