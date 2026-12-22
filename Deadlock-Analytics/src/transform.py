from datetime import datetime, timedelta, timezone

import duckdb

from schemas import ARRAY_TABLES, SCHEMAS

# Settings
# Issue: I can only go back 36 hours and I don't understand why lol.
# HOURS_BACK: How many hours of game data do you want from now
HOURS_BACK = 8
CHUNK_HOURS = 1  # lower this if a chunk uses too much memory
RESET = (
    False # set True once to drop the 7 pg tables, since the columns changed
)

def setup_database(con: duckdb.DuckDBPyConnection) -> None:
    """Set up the database nothing else to it.

    :param con:
    :return: None
    """
    (
        con.sql("""
        INSTALL httpfs;
        LOAD httpfs;
        INSTALL ducklake; 
        LOAD ducklake;
        INSTALL postgres;
        LOAD postgres;

       ATTACH 'ducklake:https://data.deadlock-api.com/v1/catalog.ducklake'
       AS lake (
        READ_ONLY,
        DATA_PATH 'https://data.deadlock-api.com/v1/',
        OVERRIDE_DATA_PATH TRUE
    );
        ATTACH
        'dbname=postgres user=postgres
        password=postgres host=localhost port=5432'
            AS pg (TYPE postgres);
    """)
    )

def create_table(con: duckdb.DuckDBPyConnection, table_name, cols) -> None:
    column_definitions = []

    for col_name, col_type in cols.items():
        column_definitions.append(f'"{col_name}" {col_type}')

    table_body = ",\n ".join(column_definitions)
    con.sql(f"""
        CREATE TABLE IF NOT EXISTS pg.{table_name} (
            {table_body}
        )
    """)

def lake_cols(con, prefix: str) -> dict[str, str]:
    """Find all columns matching a prefix (e.g., 'stats')
    and map them to Postgres types."""
    query = f"""
        SELECT column_name, column_type
        FROM (DESCRIBE lake.match_player)
        WHERE column_name LIKE '{prefix}.%'
    """
    rows = con.sql(query).fetchall()

    columns = {}
    for full_name, duck_type in rows:
        # Strip the prefix: 'stats.kills' -> 'kills'
        _, short_name = full_name.split(".", maxsplit=1)

        # Map text/enum types to VARCHAR, and everything else to BIGINT
        is_text = "ENUM" in duck_type or "VARCHAR" in duck_type
        pg_type = "VARCHAR" if is_text else "BIGINT"

        columns[short_name] = pg_type

    return columns


def select_list(table_name, cols):
    prefix, plain = ARRAY_TABLES.get(table_name, (None, set(cols)))
    parts = []
    for col in cols:
        if col in plain:
            parts.append(f'src."{col}"')
        else:
            parts.append(f'UNNEST(src."{prefix}.{col}") AS "{col}"')
    return ", ".join(parts)

def query_data(con, table_name, cols, start, end) -> None:
    src_cols = select_list(table_name, cols)
    distinct = "" if table_name in ARRAY_TABLES else "DISTINCT "

    con.sql(f"""
        INSERT INTO pg.{table_name}
        SELECT {distinct}{src_cols}
        FROM lake.match_player src
        WHERE src.start_time >= TIMESTAMP '{start:%Y-%m-%d %H:%M:%S}'
            AND src.start_time < TIMESTAMP '{end:%Y-%m-%d %H:%M:%S}'
            AND NOT EXISTS (
                SELECT 1
                FROM pg.{table_name} dest
                WHERE dest.match_id = src.match_id
            )
            AND src.match_mode = 'Ranked'
    """)


def load_recent(con, table_name, cols) -> None:
    newest = con.sql("SELECT max(start_time) FROM lake.match_player").fetchall()[0][0]
    print(f"Newest match in lake: {newest} UTC", flush=True)

    end = newest + timedelta(seconds=1)  # end is exclusive
    start = end - timedelta(hours=HOURS_BACK)
    while start < end:
        stop = min(start + timedelta(hours=CHUNK_HOURS), end)
        print(f"{table_name}: {start} -> {stop}", flush=True)
        query_data(con, table_name, cols, start, stop)
        start = stop


def preview_table(tb_name: str, con: duckdb.DuckDBPyConnection) -> None:
    preview = con.sql(f"""
        SELECT * FROM pg.{tb_name}
        LIMIT 5
    """)
    print("Table Preview: ")
    preview.show()

MY_ID = 1125942733          # your account_id
PATCH_START = "2026-12-19" # UTC date of the patch


def patch_start_match_id(con) -> int:
    """A match_id from the first hour of the patch, used to prune files."""
    lo = con.sql(f"""
        SELECT min(match_id) FROM lake.match_player
        WHERE start_time >= TIMESTAMP '{PATCH_START} 00:00:00'
          AND start_time <  TIMESTAMP '{PATCH_START} 01:00:00'
    """).fetchall()[0][0]
    if lo is None:
        raise RuntimeError("No matches found in that hour; try another hour")
    return lo


def load_my_matches(con, table_name, cols, lo) -> None:
    src_cols = select_list(table_name, cols)
    distinct = "" if table_name in ARRAY_TABLES else "DISTINCT "

    con.sql(f"""
        INSERT INTO pg.{table_name}
        SELECT {distinct}{src_cols}
        FROM (
            SELECT *
            FROM lake.match_player
            WHERE account_id = {MY_ID}
              AND match_id >= {lo}
            QUALIFY row_number() OVER (
                PARTITION BY match_id ORDER BY created_at DESC
            ) = 1
        ) src
        WHERE NOT EXISTS (
            SELECT 1
            FROM pg.{table_name} dest
            WHERE dest.match_id = src.match_id
              AND dest.account_id = src.account_id
        )
    """)


def main() -> None:
    print("Running SQL Setup", flush=True)
    con = duckdb.connect()
    setup_database(con)

    # CAUTION: This code should not be here in latter development!
    # We do not want to wipe our DB!!!!!!!!!!!!!
    if RESET:
        print("Resetting database tables")
        for table_name, cols in SCHEMAS.items():
            con.sql(f"DROP TABLE IF EXISTS pg.{table_name};")


    lo = patch_start_match_id(con)

    print(f"Creating Tables {SCHEMAS.keys()}", flush=True)
    for table_name, cols in SCHEMAS.items():
        create_table(con, table_name, cols)
        # load_recent(con, table_name, cols)
        load_my_matches(con, table_name, cols, lo)
        preview_table(table_name, con)


if __name__ == "__main__":
    main()
