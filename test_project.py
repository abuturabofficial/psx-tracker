from bs4 import BeautifulSoup
import pytest
from rich.table import Table
import argparse
from project import (
    load_csv_rows,
    count_csv_rows,
    find_symbols,
    is_flag_input_empty,
    is_symbol_valid,
    create_listings_table,
    create_stock_overview_table,
    create_bidding_info_table,
    command_parser,
    save_html_file,
    validate_html_file,
    get_element_text,
    get_stats_value,
)


@pytest.fixture
def sample_csv(tmp_path):
    CSV_SAMPLE_CONTENT = f'symbol,name,sector\n786,"786 Investments Limited","INV. BANKS / INV. COS. / SECURITIES COS."\nAABS,"Al-Abbas Sugar Mills Limited","SUGAR & ALLIED INDUSTRIES"'
    path = tmp_path / "sample.csv"
    path.write_text(CSV_SAMPLE_CONTENT, encoding="utf-8")
    return path


@pytest.fixture
def sample_html(tmp_path):
    HTML_SAMPLE_CONTENT = """
                    <div class="quote__price">
                    <div class="quote__close">Rs.549.00</div>
                    <div class="quote__change change__text--neg">
                        <div class="change__direction"><i class="icon-down-dir"></i> </div>
                        <div class="change__value">-2.67</div>
                        <div class="change__percent">  (-0.48%)</div>
                        </div>
                    </div>
                  <div class="quote__date">^ As of Fri, Nov 27, 2026 12:01 PM</div>
                  <div class="stats stats--noborder">
                    <div class="stats_item">
                      <div class="stats_label">Open</div>
                      <div class="stats_value">551.00</div>
                    </div>
                    <div class="stats_item">
                      <div class="stats_label">High</div>
                      <div class="stats_value">552.70</div>
                    </div>
                    <div class="stats_item">
                      <div class="stats_label">Low</div>
                      <div class="stats_value">548.90</div>
                    </div>
                    <div class="stats_item">
                      <div class="stats_label">Volume</div>
                      <div class="stats_value">146,937</div>
                    </div>
                  </div>
                    <div>
                    <h2 style="text-align:center; margin: 2em auto;">404 Not Found</h2>
                    </div>
                        """
    path = tmp_path / "sample.html"
    path.write_text(HTML_SAMPLE_CONTENT, encoding="utf-8")
    with open(path, "r") as f:
        html = f.read()
    sample_soup = BeautifulSoup(html, "html.parser")
    return sample_soup


def test_load_csv_rows(sample_csv):
    csv_list = [row for row in load_csv_rows(sample_csv)]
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


def test_count_csv_rows(sample_csv):
    assert count_csv_rows(sample_csv) == 2


def test_invalid_file_load_csv_rows():
    with pytest.raises(SystemExit):
        csv_list = [row for row in load_csv_rows("data/not_sample.csv")]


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


def test_create_stock_overiew_table():
    table = create_stock_overview_table(
        title="Testing stock overview table",
        caption="Using pytest",
        first="one",
        second="two",
        third="three",
        fourth="four",
    )
    assert isinstance(
        table, Table
    )  # Returns `True` if table is part of the Table object
    assert table.title == "[bold]Testing stock overview table[/bold]"
    assert table.caption == "Using pytest"


def test_create_bidding_info_table():
    table = create_bidding_info_table(
        title="Testing bidding info table",
        caption="Using pytest",
    )
    assert isinstance(
        table, Table
    )  # Returns `True` if table is part of the Table object
    assert table.title == "[bold]Testing bidding info table[/bold]"
    assert table.caption == "Using pytest"


def test_command_parser():
    parser = command_parser()

    args = parser.parse_args(["-sl", "5"])
    assert args.show_listings == "5"

    args = parser.parse_args(["-f", "HBL"])
    assert args.fetch == "HBL"

    args = parser.parse_args(["-i", "MEBL"])
    assert args.show_info == "MEBL"


def test_save_html_file(
    sample_html, tmp_path
):  # Will only add text (no HTML tags) because SAMPLE_HTML is not an actual requests.Response
    assert (
        save_html_file(filepath=tmp_path, symbol="SAMPLE", response=sample_html) == None
    )


def test_validate_html_file(sample_html):
    with pytest.raises(
        SystemExit
    ):  # It will Exit with invalid data MSG, due to h2 heading (404 Not Found), which is return when invalid SYMBOL data is fetched
        validate_html_file(symbol="SAMPLE", soup=sample_html)


def test_get_element_text(sample_html):
    assert (
        get_element_text(
            container=sample_html, tag_name="div", class_name="quote__close"
        )
        == "Rs.549.00"
    )
    assert (
        get_element_text(
            container=sample_html, tag_name="div", class_name="quote__date"
        )
        == "^ As of Fri, Nov 27, 2026 12:01 PM"
    )


def test_get_stats_value(sample_html):
    assert get_stats_value(soup=sample_html, label="Open") == "551.00"
    assert get_stats_value(soup=sample_html, label="Low") == "548.90"
