import json
import urllib.request

import duckdb
import streamlit as st

st.set_page_config(page_title="Deadlock stats", layout="wide")

STATS = ["net_worth", "level", "kills", "deaths", "assists", "creep_kills",
         "neutral_kills", "denies", "player_damage", "player_damage_taken",
         "player_healing", "boss_damage", "accuracy"]

@st.cache_data
def load_data():
    con = duckdb.connect()
    con.sql("INSTALL postgres; LOAD postgres;")
    con.sql("""
        ATTACH 'dbname=postgres user=postgres password=postgres
                host=localhost port=5432' AS pg (TYPE postgres, READ_ONLY)
    """)
    df = con.sql("""
        SELECT * FROM pg.bronze_stats
        WHERE player_match_outcome IN ('Win', 'Loss')
    """).df()
    con.close()
    df["won"] = (df.player_match_outcome == "Win").astype(int)
    shots = df.shots_hit + df.shots_missed
    df["accuracy"] = df.shots_hit / shots.where(shots > 0)
    return df

@st.cache_data
def fetch_hero_names():
    req = urllib.request.Request(
        "https://api.deadlock-api.com/v1/assets/heroes",
        headers={"User-Agent": "deadlock-dashboard"},
    )
    with urllib.request.urlopen(req, timeout=10) as r:
        return {h["id"]: h["name"] for h in json.load(r)}

df = load_data()
try:
    names = fetch_hero_names()
except Exception:
    names = {}
    st.sidebar.caption("Couldn't load hero names, showing IDs.")

def label(h):
    return names.get(h, f"Hero {h}")

# Filters
counts = df.time_stamp_s.value_counts()
times = sorted(counts[counts >= 100].index) or sorted(counts.index)
hero = st.sidebar.selectbox("Hero", sorted(df.hero_id.unique(), key=label), format_func=label)
time_s = st.sidebar.select_slider(
    "Time", options=times,
    value=600 if 600 in times else times[0],
    format_func=lambda s: f"{s // 60}:{s % 60:02d}",
)
min_games = st.sidebar.number_input("Minimum games", 1, 10000, 30)

now = df[df.time_stamp_s == time_s]
snap = now[now.hero_id == hero]
hero_all = df[df.hero_id == hero]

st.title(f"{label(hero)}")

tab1, tab2, tab3 = st.tabs(["Winners vs losers", "Over time", "All heroes"])

with tab1:
    if len(snap) < min_games:
        st.warning(f"Only {len(snap)} games here. Results may be noisy.")
    if not snap.empty:
        a, b = st.columns(2)
        a.metric("Games", f"{len(snap):,}")
        b.metric("Win rate", f"{snap.won.mean():.1%}")

        table = snap.groupby("player_match_outcome")[STATS].mean().T
        table = table.reindex(columns=["Win", "Loss"])
        table["Winners ahead by"] = (table.Win - table.Loss) / table.Loss.where(table.Loss != 0)
        st.dataframe(
            table.sort_values("Winners ahead by", key=abs, ascending=False),
            column_config={"Winners ahead by": st.column_config.NumberColumn(format="percent")},
            width="stretch",
        )

with tab2:
    stat = st.selectbox("Stat", STATS)
    grouped = hero_all.groupby(["time_stamp_s", "player_match_outcome"])[stat]
    trend = grouped.mean().where(grouped.size() >= min_games).unstack()
    trend.index = trend.index / 60
    st.line_chart(trend, x_label="Minute", y_label=stat)

with tab3:
    ranking = now.groupby("hero_id").won.agg(Games="size", Win_rate="mean")
    ranking = ranking[ranking.Games >= min_games].sort_values("Win_rate", ascending=False)
    ranking.index = ranking.index.map(label)
    st.dataframe(
        ranking,
        column_config={"Win_rate": st.column_config.NumberColumn("Win rate", format="percent")},
        width="stretch",
    )