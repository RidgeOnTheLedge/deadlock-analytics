from api import fetch_matches
from storage import store_json, store_to_parquet
from transformations import (
    bronze_matches,
    bronze_players,
    bronze_stats,
    silver_items,
    silver_matches,
    silver_players,
)


def run_pipeline(match_count: int = 10, hero_id=None) -> None:
    hero_desc = (
        f"for hero ID {hero_id}" if hero_id is not None else "for all heroes"
    )

    print(
        f"Pulling {match_count} games {hero_desc} as a JSON file from https://deadlock-api.com..."
    )

    matches_json = fetch_matches(match_count, hero_id)

    print("Matches Pulled!")
    print("Storing raw matches JSON...")

    store_json(matches_json)

    print("Converting raw data into data frames...")

    df_bronze_matches = bronze_matches(matches_json)
    df_silver_matches = silver_matches(df_bronze_matches)

    df_bronze_players = bronze_players(df_bronze_matches)
    df_silver_players = silver_players(df_bronze_players)

    df_silver_items = silver_items(df_bronze_players)

    df_bronze_stats = bronze_stats(df_bronze_players)

    print("Storing silver data frames into parquet...")

    store_to_parquet(df_silver_matches, "silver_matches")

    store_to_parquet(df_silver_players, "silver_players")
    store_to_parquet(df_bronze_players, "bronze_players")

    store_to_parquet(df_silver_items, "silver_items")

    store_to_parquet(df_bronze_stats, "bronze_stats")

    print("Pipeline Complete")

    # # Incomplete
    # df_objectives = client.silver_objectives(df_bronze_matches)
    #
    # # Incomplete
    # df_stats = client.silver_stats(df_bronze_players)
    # df_items = client.silver_items(df_bronze_players, df_stats)
