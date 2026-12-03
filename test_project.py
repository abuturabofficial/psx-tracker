import pytest
from project import csv_load_rows

# Content of SAMPLE.CSV file
CSV_SAMPLE_CONTENT = f'symbol,name,sector\n786,"786 Investments Limited","INV. BANKS / INV. COS. / SECURITIES COS."\nAABS,"Al-Abbas Sugar Mills Limited","SUGAR & ALLIED INDUSTRIES"'


def test_csv_load_rows(tmp_path):
    d = tmp_path / "sub"
    d.mkdir()
    p = d / "sample.csv"
    p.write_text(CSV_SAMPLE_CONTENT, encoding="utf-8")
    assert p.read_text(encoding="utf-8") == CSV_SAMPLE_CONTENT
    csv_list = [row for row in csv_load_rows(p)]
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


def test_csv_file_not_found():
    with pytest.raises(FileNotFoundError):
        csv_list = [row for row in csv_load_rows("d/not_sample.csv")]
