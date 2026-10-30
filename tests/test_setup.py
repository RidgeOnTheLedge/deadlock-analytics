import duckdb
import polars
import sklearn


def test_required_packages_import() -> None:
    assert polars.__version__
    assert sklearn.__version__
    assert duckdb.__version__