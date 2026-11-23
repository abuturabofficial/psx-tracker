import requests
from fake_useragent import UserAgent
from rich.console import Console
from rich.table import Table
from rich.text import Text
import argparse
import csv
import sys


def show_listings():
    # FIX: Shouldn't run without flag
    parser = argparse.ArgumentParser(
        description="PSX Tracker is a CLI program to fetch latest tickers about stock listings of Pakistan Stock Exchange"
    )
    parser.add_argument(
        "-sl",
        "--show-listings",
        default=2,
        metavar="<NUMBER>",
        help="Print N listed companies in the Pakistan Stock Exchange",
    )
    args = parser.parse_args()

    table = Table(title="Pakistan Stock Exchange --- Listings", min_width=70)
    table.add_column("No.", justify="center", style="grey42")
    table.add_column("Symbol", justify="center", style="grey11")
    table.add_column("Name", justify="center", style="grey11")
    table.add_column("Sector", justify="center", style="grey11")
    print("Args:", args.show_listings)
    with open("psx_listings.csv") as f:
        reader = csv.DictReader(f)
        i = 0
        for row in reader:
            if i == int(args.show_listings):
                break
            else:
                table.add_row(str(i + 1), row["symbol"], row["name"], row["sector"])
            i += 1
    console = Console()
    console.print(table)


def show_stock_info():
    pass


def is_symbol_exist():
    pass


def main():
    # TODO: At least 3 custom functions, not counting classes
    show_listings()
    try:
        # Fetch data from PSX website
        symbol = input(
            "Please Enter the Company Name (SYMBOL: MEBL, HBL etc.): "
        ).upper()
        print()
        print(f"Please hold on, fetching {symbol} stock information from PSX...")
        url = f"https://dps.psx.com.pk/company/{symbol}"
        session = requests.session()
        headers = {
            "UserAgent": UserAgent().random,
            "Accept-Languge": "en-US,en;q=0.9",
            "Accept-Encoding": "gzip, deflate, br, zstd",
            "Connection": "keep-alive",
            "Referer": "https://google.com",
        }
        r = session.get(url, headers=headers)
        with open(f"{symbol}.html", "w") as f:
            print()
            print(f"Wait, writing data to {symbol}.html file...")
            f.write(r.text)
            print()
            print(f"Fnished writing {symbol}.html to the disk.")
    except KeyboardInterrupt, EOFError:
        print()
        sys.exit("Closing the program. Goodbye!")
    except requests.exceptions.RequestException:
        sys.exit("Couldn't fetch your data!!! Try again later.")


if __name__ == "__main__":
    main()
