import pytest
from project import (
    csv_load_rows,
    find_symbols,
    is_flag_input_empty,
    is_symbol_valid,
    create_listings_table,
)
from rich.table import Table


@pytest.fixture
def sample_csv(tmp_path):
    CSV_SAMPLE_CONTENT = f'symbol,name,sector\n786,"786 Investments Limited","INV. BANKS / INV. COS. / SECURITIES COS."\nAABS,"Al-Abbas Sugar Mills Limited","SUGAR & ALLIED INDUSTRIES"'
    path = tmp_path / "sample.csv"
    path.write_text(CSV_SAMPLE_CONTENT, encoding="utf-8")
    return path


def test_csv_load_rows(sample_csv):
    csv_list = [row for row in csv_load_rows(sample_csv)]
    assert len(csv_list) == 2
    assert csv_list[0] == {
        "symbol": "786",
        "name": "786 Investments Limited",
        "sector": "INV. BANKS / INV. COS. / SECURITIES COS.",
    }
    assert csv_list[1] == {
        "symbol": "AABS",
        "name": "Al-Abbas Sugar Mills Limited",
        "sector": "SUGAR & ALLIED INDUSTRIES",
    }


def test_invalid_file_csv_load_rows():
    with pytest.raises(FileNotFoundError):
        csv_list = [row for row in csv_load_rows("data/not_sample.csv")]


def test_find_symbols(sample_csv):
    assert find_symbols(q="786", source=sample_csv) == [
        {
            "symbol": "786",
            "name": "786 Investments Limited",
            "sector": "INV. BANKS / INV. COS. / SECURITIES COS.",
        }
    ]


def test_nonexistent_find_symbols(sample_csv):
    with pytest.raises(SystemExit):  # The program exits using SYS.EXIT() with message
        find_symbols(q="hbl", source=sample_csv)


def test_is_flag_input_empty():
    with pytest.raises(
        SystemExit
    ):  # The program exits with message for empty flag input (Confirm message with `pytest ––capture=no` run)
        is_flag_input_empty("")
        is_flag_input_empty("     ")
    assert (
        is_flag_input_empty("hbl") == None
    )  # For nonempty string, the function doesn't return anything


def test_is_symbol_valid(sample_csv):
    with pytest.raises(SystemExit):
        is_symbol_valid(
            symbol="hbl", source=sample_csv
        )  # Exit for invalid symbol (from SAMPLE.CSV) with message
    assert (
        is_symbol_valid(symbol="786", source=sample_csv) == None
    )  # Returns nothing for valid symbol(from SAMPLE.CSV)


def test_create_listings_table():
    table = create_listings_table(title="Unit Test", caption="Using pytest")
    assert isinstance(
        table, Table
    )  # Returns `True` if table is part of the Table object
    assert table.title == "Unit Test"
    assert table.caption == "Using pytest"
