import duckdb
import pandas
import sklearn


def test_required_packages_import() -> None:
    assert pandas.__version__
    assert sklearn.__version__
    assert duckdb.__version__