import sys

import duckdb
import polars
import sklearn


def main() -> None:
    print(f"Python: {sys.version}")
    print(f"Polars: {polars.__version__}")
    print(f"scikit-learn: {sklearn.__version__}")
    print(f"DuckDB: {duckdb.__version__}")


if __name__ == "__main__":
    main()