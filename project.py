import requests
from fake_useragent import UserAgent
from rich.console import Console
from rich.table import Table
from rich.text import Text
from rich import print
from rich.prompt import Prompt
import argparse
import csv
import sys


def csv_loader(file):
    with open(file) as f:
        reader = csv.DictReader(f)
        csv_list = [row for row in reader]
        total_lines = len(csv_list)
        return csv_list, total_lines


def fetch_symbol(symbol):
    # Fetch given symbol data from PSX website
    try:
        url = f"https://dps.psx.com.pk/company/{symbol}"
        session = requests.session()
        headers = {
            "UserAgent": UserAgent().random,
            "Accept-Languge": "en-US,en;q=0.9",
            "Accept-Encoding": "gzip, deflate, br, zstd",
            "Connection": "keep-alive",
            "Referer": "https://google.com",
        }
        return session.get(url, headers=headers)
    except requests.exceptions.RequestException:
        print()
        print("[bold red]:warning: Couldn't fetch your data!!! Try again later.")
        sys.exit()


def force_fetch_symbol(symbol):
    try:
        if not symbol.strip():
            print()
            print(f"[red]:cross_mark: Empty --force-fetch string not allowed![/red]")
            sys.exit()
        if len(symbol) > 12:
            raise ValueError()
        return fetch_symbol(symbol)
    except requests.exceptions.RequestException:
        print()
        print("[bold red]:warning: Couldn't fetch your data!!! Try again later.")
        sys.exit()
    except ValueError:
        print()
        print(
            f"[red]:warning: Invalid symbol [bold underline]{symbol}[/bold underline] name! The symbol length should not exceed more than 12 characters!\n[dim](Checks only for length of the given symbol string to avoid any long and useless/malicious inputs)[/dim]",
        )
        sys.exit()


def is_symbol_valid(symbol):
    # Exit the program, if symbol is not present in "psx_listings.CSV" file
    print()
    print(
        f"[dim italic cyan]:magnifying_glass_tilted_left: Validating input symbol [bold underline]{symbol}[/bold underline] against PSX official listings..."
    )
    with open("psx_listings.csv") as f:
        reader = csv.DictReader(f)
        validation_list = [row["symbol"] for row in reader]
        if symbol not in validation_list:
            print()
            print(
                f"[red]:warning: Invalid symbol input [bold underline]{symbol}[/bold underline] for PSX Stock Ticker.[/red][yellow]\n\nPlease use [bold underline]python project.py --show_listings 10[/bold underline] to list down first 10 valid PSX listed companies."
            )
            sys.exit()
        else:
            print()
            print(
                f"[italic green]:white_heavy_check_mark: Validation Successful. The ticker [bold underline]{symbol}[/bold underline] is valid."
            )


def find_symbols(s):
    # Search PSX listings from CLI
    query = s.split()
    if not query:
        print()
        print("[red]:warning: FLAGE EEROR: Search string is empty![/red]")
        sys.exit()
    matched = []
    count = 0
    # print("query:", query)
    with open("psx_listings.csv") as f:
        reader = csv.DictReader(f)
        for row in reader:
            database = (
                row["name"].lower()
                + " "
                + row["symbol"].lower()
                + " "
                + row["sector"].lower()
            )
            # for q in query: # Partial word match
            #     if q not in database:
            #         break
            #     if q in database:
            #         print("matched row:", row)
            #         break
            if all(
                q in database for q in query
            ):  # Only returns true if all items in an iterable are true
                matched.append(row)
                count += 1
        return matched, count
    sys.exit()


def command_parser():
    # Flags to print PSX listings from CSV
    parser = argparse.ArgumentParser(
        description="PSX Tracker is a CLI program to fetch latest tickers about stock listings of Pakistan Stock Exchange"
    )
    parser.add_argument(
        "-f",
        "--force-fetch",
        metavar="<symbol>",
        help="force fetch symbol data from PSX website, without performing any validation. Helpful if the program doesn't have the updated PSX listings, and you want to bypass the failing validation checks.",
    )
    parser.add_argument(
        "-s",
        "--search-symbols",
        metavar='<keyword> | <"search string">',
        help="search through our psx_listings to know about a company details or using a symbol to know which company it belongs to. Search term could be a single keyword or bunch of words inside single or double quotes",
    )
    parser.add_argument(
        "-sl",
        "--show-listings",
        # default=10,
        metavar="N | all",
        help="print N number/all of the listed companies in the Pakistan Stock Exchange. N only accepts natural numbers(e.g., 1,2,3...)",
    )
    args = parser.parse_args()
    return (args.show_listings, args.force_fetch, args.search_symbols)


def show_stock_info():
    # TODO:
    pass


def main():
    # TODO: At least 3 custom functions, not counting classes
    """Parser CLI flags"""
    show_listings, force_fetch, search_symbols = command_parser()
    symbol = force_fetch
    csv_list, total_lines = csv_loader("psx_listings.csv")

    try:
        """Print PSX Listings: Only Run the logic if flag is given"""
        if search_symbols is not None:  # Custom title for –-search-symbols flag
            normalized = search_symbols.lower()
            matched, match_count = find_symbols(normalized)
            table = Table(
                title=f'Pakistan Stock Exchange --- Search results for "{search_symbols}"',
                caption=f' Showing "{match_count} of {total_lines}" matching entries',
                expand=True,
                show_lines=True,
                header_style="bold #5aba47",
            )
        else:
            table = Table(
                title="Pakistan Stock Exchange --- Listings",
                caption=f' Showing "{show_listings} of {total_lines}" entries',
                expand=True,
                show_lines=True,
                header_style="bold #5aba47",
            )
        table.add_column("No.", justify="center", style="grey42")
        table.add_column("Symbol", justify="center", style="bold grey7")
        table.add_column("Name", justify="center", style="grey11")
        table.add_column("Sector", justify="center", style="grey30")
        if search_symbols is not None:  # Print all matched searched terms
            normalized = search_symbols.lower()
            matched, match_count = find_symbols(normalized)
            i = 1
            for m in matched:
                table.add_row(str(i), m["symbol"], m["name"], m["sector"])
                i += 1
            console = Console()
            console.print(table)
            sys.exit()
        if show_listings in ("all", "ALL", "All"):  # show all listings
            with open("psx_listings.csv") as f:
                reader = csv.DictReader(f)
                i = 1
                for row in reader:
                    table.add_row(str(i), row["symbol"], row["name"], row["sector"])
                    i += 1
            console = Console()
            console.print(table)
            sys.exit()
        elif show_listings is not None:
            if show_listings.isnumeric() and int(show_listings) > 0:  # show N listings
                if int(show_listings) > total_lines:
                    print()
                    print(
                        f"[yellow]:warning: You asked for {show_listings} listings, but only {total_lines} are available.[/yellow]\n\n[cyan]Use a number between 1 and {total_lines}.[/cyan]"
                    )
                    sys.exit()
                with open("psx_listings.csv") as f:
                    reader = csv.DictReader(f)
                    i = 0
                    for row in reader:
                        if i == int(show_listings):
                            break
                        else:
                            table.add_row(
                                str(i + 1), row["symbol"], row["name"], row["sector"]
                            )
                        i += 1
                console = Console()
                console.print(table)
                sys.exit()
            else:
                print()
                print(
                    f"[red]:warning: FLAG ERROR [bold underline]{show_listings}[/bold underline], only positive integers are allowed![/red]\n\n[yellow]Please use [bold underline]python project.py --help[/bold underline] flag for more supported options[/yellow]"
                )
                sys.exit()

        """Prompt for symbol, and fetch data from PSX website"""
        if force_fetch is None:  # When the program is run without `––force-fetch` flag
            symbol = (
                Prompt.ask(
                    "[bold cyan]Please Enter the Company Name [dim](SYMBOL: MEBL, HBL etc.)[/dim]"
                )
                .upper()
                .strip()
            )
            is_symbol_valid(symbol)
            print()
            print(
                f"[dim cyan]:hourglass_flowing_sand: Please hold on, fetching stock information for [bold underline]{symbol}[/bold underline] from PSX..."
            )
            r = fetch_symbol(symbol)
        else:  # When the program runs with the `––force-fetch` flag
            print()
            print(
                f"[dim orange_red1]:warning: Bypassing symbol [bold underline]{symbol}[/bold underline] validation and error checkings!!!\n\n[bold dark_red]:cross_mark: Not recommended for general use, as it might corrupt extracted data. The program might not behave as intended![/bold dark_red]"
            )
            r = force_fetch_symbol(symbol)

        """Save fetched data in an HTML file"""
        with open(f"{symbol}.html", "w") as f:
            print()
            print(
                f"[dim cyan]:floppy_disk: Wait, writing data to [bold underline]{symbol}.html[/bold underline] file..."
            )
            f.write(r.text)
            print()
            print(
                f"[italic green]:white_check_mark: Finished writing [bold underline]{symbol}.html[/bold underline] file to the disk."
            )
    except (KeyboardInterrupt, EOFError):
        print()
        print("[bold italic blue]Closing the program. Goodbye!")
        sys.exit()


if __name__ == "__main__":
    main()
