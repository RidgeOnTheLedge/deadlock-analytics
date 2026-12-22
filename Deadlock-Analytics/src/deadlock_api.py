import time
from pathlib import Path

import pandas as pd
import requests

ACCOUNT_ID = 1125942733
BASE_URL = "https://api.deadlock-api.com/v1"

COLS = [
    "match_id",
    "account_id",
    "hero_id",
    "player_slot",
    "team",
    "party",
    "kills",
    "deaths",
    "assists",
    "net_worth",
    "last_hits",
    "denies",
    "ability_points",
    "assigned_lane",
    "player_level",
    "hero_xp",
    "mvp_rank",
    "won",
    "rewards_eligible",
    "player_match_outcome",
    "abandon_match_time_s",
    "hero_build_id",
    "pregame_hero_id",
    "player_rank_initial_display_rank",
    "player_rank_initial_flat_progress",
    "player_rank_final_flat_progress",
    "player_rank_desired_progress_change",
    "player_rank_initial_calibration_games",
    "player_rank_initial_demotion_protection_games",
    "player_rank_consumed_demotion_protection",
    "player_rank_initial_win_streak",
]

# 1. Get your match history and filter to Ranked
hist_resp = requests.get(
    f"{BASE_URL}/players/{ACCOUNT_ID}/match-history",
    params={"only_stored_history": "true"},
)
hist_resp.raise_for_status()

ranked_match_ids = [
    m["match_id"]
    for m in hist_resp.json()
    if m.get("match_mode") in ("Ranked", 4)
]

# 2. Fetch metadata per match and extract your player row
rows = []
for match_id in ranked_match_ids:
    meta_resp = requests.get(f"{BASE_URL}/matches/{match_id}/metadata")
    if meta_resp.status_code != 200:
        continue

    match_info = meta_resp.json().get("match_info", {})
    for player in match_info.get("players", []):
        if player.get("account_id") == ACCOUNT_ID:
            player["match_id"] = match_id
            rows.append({col: player.get(col) for col in COLS})
            break

    time.sleep(0.15)  # Avoid hitting rate limits on uncached requests

df = pd.DataFrame(rows, columns=COLS)
print(f"Pulled {len(df)} ranked matches")


# Resolves to .../Deadlock-Analytics/data/ranked_matches.parquet
data_dir = Path(__file__).resolve().parent.parent / "data"
data_dir.mkdir(parents=True, exist_ok=True)  # Creates the folder if it doesn't exist yet

output_path = data_dir / "ranked_matches.parquet"

df = df.convert_dtypes()
df.to_parquet(output_path, index=False)
print(f"Saved {len(df)} rows to {output_path}")
