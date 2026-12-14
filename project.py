from typing import Iterator
import requests
from bs4 import BeautifulSoup, Tag
from fake_useragent import UserAgent
from rich.console import Console
from rich.table import Table
from rich.text import Text
from rich import print, style, box
from rich.prompt import Prompt
import argparse
import difflib
import csv
import sys
import os


def load_csv_rows(filepath: str) -> Iterator[dict[str, str]]:
    # Load 'PSX_LISTINGS.CSV' file rows once, using generator function
    try:
        with open(filepath) as f:
            reader = csv.DictReader(f)
            for row in reader:
                yield row
    except FileNotFoundError:
        print()
        print(
            "[red]:warning: PSX listings database is missing!\n\n[yellow]The CLI flags [bold underline]--fetch | --search-symbols | --show-listings | --show-info[/bold underline] will not be available[/yellow]\n\n[bright_green]:information:  Please see help section for relevant bypass (force) flags![/bright_green]"
        )
        sys.exit()


def count_csv_rows(filepath: str) -> int:
    # Count in the 'PSX_LISTINGS.CSV', number of rows
    rows = load_csv_rows(filepath)
    count_rows = 0
    for row in rows:
        count_rows += 1
    return count_rows


def fetch_symbol(symbol: str) -> requests.Response:
    # Fetch given symbol data from PSX website after validation check
    try:
        if symbol == "TOP":
            print()
            print(
                f"[dim cyan]:hourglass_flowing_sand: Please hold on, fetching [bold]Top PSX Market Indices[/bold] summary from PSX Data Portal..."
            )
            url = f"https://dps.psx.com.pk"
        else:
            print()
            print(
                f"[dim cyan]:hourglass_flowing_sand: Please hold on, fetching stock information for [bold underline]{symbol}[/bold underline] from PSX Data Portal..."
            )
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
        print(
            "[bold red]:cross_mark: Couldn't fetch your data!!![/bold red]\n\n[yellow]Make sure you're connected to the Internet. Try again later![/yellow]"
        )
        sys.exit()


def force_fetch_symbol(symbol: str):
    # Fetch SYMBOL from PSX website without validation check
    try:
        if len(symbol) > 12:
            raise ValueError()
        return fetch_symbol(symbol)
    except requests.exceptions.RequestException:
        print()
        print(
            "[bold red]:cross_mark: Couldn't fetch your data!!![/bold red]\n\n[yellow]Make sure you're connected to the Internet. Try again later![/yellow]"
        )
        sys.exit()
    except ValueError:
        print()
        print(
            f"[red]:warning: Invalid symbol [bold underline]{symbol}[/bold underline] name! The symbol length should not exceed more than 12 characters!\n[dim](Checks only for length of the given symbol string to avoid any long and useless/malicious inputs)[/dim]",
        )
        sys.exit()


def save_html_file(filepath: str, symbol: str, response: requests.Response) -> None:
    # Save fetched data in an HTML file
    os.makedirs(filepath, exist_ok=True)
    html_file_path = f"{filepath}{symbol}.html"
    with open(html_file_path, "w") as f:
        print()
        print(
            f"[dim cyan]:floppy_disk: Wait, writing data to [bold underline]{symbol}.html[/bold underline] file in the [bold]/data[/bold] folder..."
        )
        f.write(response.text)
        print()
        print(
            f"[italic green]:white_check_mark: Finished writing [bold underline]{symbol}.html[/bold underline] file to the disk."
        )


def validate_html_file(symbol: str, soup: BeautifulSoup) -> None:
    # Validate HTML data
    normalize = symbol.strip().upper()
    if soup.h2 is not None:
        print()
        print(
            f"[cyan dim]:magnifying_glass_tilted_left: Validating [bold underline]{normalize}.html[/bold underline] file, for extractable stock information..."
        )
        heading_2 = soup.h2.text
        if all(
            (q in heading_2) for q in ["404", "Not", "Found"]
        ):  # Only returns true if whole string '404 Not Found' matches
            print()
            print(
                f"[red]:cross_mark: Found invalid data in [bold underline]{normalize}.html[/bold underline] file\n\n[yellow]Please check your SYMBOL spellings and make sure it's a valid PSX symbol, if you have fetched it with [bold underline]--force-fetch[/bold underline] flag"
            )
            sys.exit()
        else:
            print()
            print(
                f"[green]:white_check_mark: Validation Successful. The file [bold underline]{normalize}.html[/bold underline] contains valid HTML extraction data."
            )


def is_symbol_valid(symbol: str, source: str) -> None:
    # Exit the program, if symbol is not present in 'PSX_LISTINGS.CSV' file
    normalize = symbol.strip().upper()
    print()
    print(
        f"[dim italic cyan]:magnifying_glass_tilted_left: Validating input symbol [bold underline]{normalize}[/bold underline] against PSX official listings..."
    )
    rows = load_csv_rows(source)
    validation_list = [row["symbol"] for row in rows]
    if normalize not in validation_list:
        # Get close matches for wrongly typed symbol name
        matches = difflib.get_close_matches(normalize, validation_list, cutoff=0.55)
        matches = " or ".join(match for match in matches)
        if not matches:
            matches = "__"
        print()
        print(
            f"[red]:cross_mark: Validation failed! Invalid symbol input [bold underline]{symbol}[/bold underline] for PSX Stock listings.[/red][yellow]\n\n[bright_green]:information:  Did you mean [bold underline]{matches}[/bold underline]?[/bright_green]\n\n[pale_green3]:information:  Please use [bold underline]python project.py --show-listings 10[/bold underline] to list down first 10 valid PSX listed companies.[/pale_green3]"
        )
        sys.exit()
    else:
        print()
        print(
            f"[italic green]:white_heavy_check_mark: Validation Successful. The ticker [bold underline]{normalize}[/bold underline] is valid."
        )


def is_flag_input_empty(s: str):
    if not s.strip():
        print()
        print(
            f"[red]:cross_mark: [bold]FLAG ERROR:[/bold] Empty string is not allowed![/red]\n\n[bright_green]:information:  Please check the usage section with [bold underline]--help[/bold underline] flag.[/bright_green]"
        )
        sys.exit()


def find_symbols(q, source):
    # Search PSX listings from CLI using ––search-symbols flag
    is_flag_input_empty(q)
    query = q.strip().split()
    matched = []
    rows = load_csv_rows(source)
    for row in rows:
        name_list = row["name"].lower().split()
        sector_list = row["sector"].lower().split()
        symbols = row["symbol"].lower()
        match_database = [symbols] + name_list + sector_list
        if all(
            difflib.get_close_matches(q, match_database, n=1, cutoff=0.8) for q in query
        ):
            matched.append(row)
    if not matched:
        print()
        print(
            f"[yellow]No listing match for query [bold underline]{q.strip()}[/bold underline][/yellow]"
        )
        sys.exit()
    return matched
    sys.exit()


def command_parser():
    # Flags to print PSX listings from CSV
    parser = argparse.ArgumentParser(
        prog="PSX Tracker",
        description="PSX Tracker is a CLI program to fetch and show latest ticker information about stock listings, summary of top market indices of Pakistan Stock Exchange",
    )
    parser.add_argument(
        "-f",
        "--fetch",
        metavar="<symbol> | <top>",
        help="fetch symbol (MEBL, HBL, PTC etc.) data from PSX Data Portal, validates the symbol, and doesn't run if symbol isn't in the database. The <top> fetches PSX TOP INDICES market summary",
    )
    parser.add_argument(
        "-ff",
        "--force-fetch",
        metavar="<symbol>",
        help="force fetch symbol data from PSX Data Portal, without performing any validation. Helpful if the program doesn't have the updated PSX listings, and you want to bypass the failing validation checks",
    )
    parser.add_argument(
        "-s",
        "--search-symbols",
        metavar='<keyword> | <"search string">',
        help="search through our PSX Listings Database to know about a company details or using a symbol to know which company it belongs to. Search term could be a single keyword or bunch of words inside single or double quotes",
    )
    parser.add_argument(
        "-sl",
        "--show-listings",
        metavar="<N> | <all>",
        help="print N number/all of the listed companies in the Pakistan Stock Exchange. N only accepts natural numbers(e.g., 1,2,3...)",
    )
    parser.add_argument(
        "-o",
        "--market-overview",
        metavar="<kse100> | <kmi30>",
        help="prints market summary for given index name (All top PSX market indices are supported)",
    )
    parser.add_argument(
        "-i",
        "--show-info",
        metavar="<symobl>",
        help="<symbol> print stock info for given SYMBOL",
    )
    parser.add_argument(
        "-fi",
        "--force-show-info",
        metavar="<symobl>",
        help="print stock info for SYMBOL, this flag doesn't validate any symbol input and compliments --force-fetch flag, by allowing printing the stock information if the program doesn't have the updated PSX listings",
    )
    return parser


def create_listings_table(title, caption):
    # Create a table for showing SEARCH results or SYMBOL listings
    table = Table(
        title=title,
        caption=caption,
        expand=True,
        show_lines=True,
        header_style="bold #5aba47",
    )
    table.add_column("No.", justify="center", style="grey42")
    table.add_column("Symbol", justify="center", style="bold grey7")
    table.add_column("Name", justify="center", style="grey11")
    table.add_column("Sector", justify="center", style="grey30")
    return table


def show_stock_info(symbol):
    # Check if <SYMBOL>.HTML file is present
    normalize = symbol.upper().strip()
    is_flag_input_empty(normalize)
    filepath = f"data/{normalize}.html"
    try:
        with open(filepath, "r") as f:
            return f.read()
    except FileNotFoundError:
        print()
        print(
            f"[red]:cross_mark: No data found for [bold underline]{normalize}[/bold underline] (The [bold underline]data/[/bold underline] folder should contain valid [bold underline]{normalize}.html[/bold underline] data file)[/red]\n\n[bright_green]:information:  Fetch it first with: (to retrieve stock information data for extraction)\n    [bold underline]python project.py --fetch {normalize}[/bold underline]"
        )
        sys.exit()


def force_show_stock_info(symbol):
    # Force print stock information bypassing SYMBOL validation check
    normalize = symbol.upper().strip()
    is_flag_input_empty(normalize)
    filepath = f"data/{normalize}.html"
    print()
    print(
        f"[orange_red1]:warning: Bypassing symbol [bold underline]{normalize}[/bold underline] validation and error checkings!!![/orange_red1]"
    )
    try:
        with open(filepath, "r") as f:
            return f.read()
    except FileNotFoundError:
        print()
        print(
            f"[red]:cross_mark: No data found for [bold underline]{normalize}[/bold underline] (The [bold underline]data/[/bold underline] folder should contain valid [bold underline]{normalize}.html[/bold underline] data file)[/red]\n\n[bright_green]:information:  Fetch it first with: (to retrieve stock information data for extraction)\n    [bold underline]python project.py --force-fetch {normalize}[/bold underline]"
        )
        sys.exit()


def create_stock_overview_table(title, caption, **cols):
    # Create a table for stock overview information
    table = Table(
        title=f"[bold]{title}[/bold]",
        caption=caption,
        expand=True,
        show_lines=True,
        header_style="bold grey0",
    )
    table.add_column("Retrieval Time", justify="center", style="grey42")
    table.add_column(cols["first"], justify="center", style="grey19")
    table.add_column(cols["second"], justify="center", style="grey19")
    table.add_column(cols["third"], justify="center", style="grey19")
    table.add_column(cols["fourth"], justify="center", style="grey19")
    return table


def create_bidding_info_table(title, caption, **cols):
    # Create a table for bidding information
    table = Table(
        title=f"[bold]{title}[/bold]",
        caption=caption,
        expand=True,
        show_lines=True,
        header_style="bold grey0",
    )
    table.add_column("Current Price", justify="center", style="grey19")
    table.add_column("LDCP", justify="center", style="grey42")
    table.add_column("Ask Price", justify="center", style="cyan")
    return table


def create_top_indices_table(
    column_names, row_values, style="grey19", box=box.HEAVY_HEAD
):
    table = Table(expand=True, box=box, header_style="bold grey0")
    for col in column_names:
        # TODO: add ability to style each column individually
        table.add_column(col, justify="center", style=style, ratio=1)
    table.add_row(*row_values)
    return table


def validate_top_indices(name):
    top_market_indices = (
        "KSE100",
        "KSE100PR",
        "ALLSHR",
        "KSE30",
        "KMI30",
        "BKTI",
        "OGTI",
        "KMIALLSHR",
        "PSXDIV20",
        "UPP9",
        "NITPGI",
        "NBPPGI",
        "MZNPI",
        "JSMFI",
        "ACI",
        "JSGBKTI",
        "HBLTTI",
        "MII30",
    )
    if name in top_market_indices:
        return name
    else:
        # Get close matches for wrongly typed index name
        matches = difflib.get_close_matches(name, top_market_indices, cutoff=0.5)
        matches = " or ".join(match for match in matches)
        if not matches:
            matches = "__"
        print()
        print(
            f"[red]:cross_mark: Unknown index [bold underline]{name}[/bold underline]. Please type a correct PSX index name![/red]\n\n[bright_green]:information:  Did you mean [bold underline]{matches}[/bold underline]?[/bright_green]"
        )
        sys.exit()


def get_element_text(
    container: Tag | BeautifulSoup,
    class_name: str,
    tag_name="div",
    index: int | None = None,
) -> str:
    """
    Extract text for given element inside a tag container or BeautifulSoup object.
    """
    element = container.find(tag_name, class_=class_name)
    if element is None:
        raise LookupError(f"No match found for '{tag_name, class_name}'")
    if index is None:
        return element.get_text(strip=True)
    if not (0 <= index < len(element)):
        raise IndexError(
            f"The given index {index}, is out of range with total length {len(element)} for tag '{element}'"
        )
    else:
        return element.contents[index].get_text(strip=True)


def get_sibling_text(
    container: Tag,
    label: str,
    tag_name="div",
    class_name="stats_label",
) -> str:
    """
    Get the sibling tag's text inside the given container, which only contains the label once
    """
    label_tag = container.find(tag_name, class_=class_name, string=label)
    if label_tag is None:
        raise LookupError(f"Error finding the {label}")
    else:
        value_tag = label_tag.find_next_sibling()
    if value_tag is None:
        raise LookupError(f"Couldn't extract text from the given {label}'s value tag")
    else:
        return value_tag.get_text(strip=True)


def get_stats_value(soup, label):
    # TODO: maybe get rid of it, and use get_element_text()
    # Get text string for sibling tag
    stats_block = soup.find("div", class_="stats")
    if stats_block is not None:
        stats_item = stats_block.find_next(class_="stats_label", string=label)
    else:
        raise LookupError()
    if stats_item is not None:
        stats_value = stats_item.find_next_sibling("div", class_="stats_value")
    else:
        raise LookupError()
    if stats_value is not None:
        return stats_value.get_text(strip=True)
    else:
        raise LookupError()


def get_labeled_value(soup, tag_name, label, container_class, label_class):
    # TODO: maybe get rid of it, only used to get session state
    container = soup.find(tag_name, class_=container_class)
    if container is not None:
        label_element = container.find(tag_name, class_=label_class, string=label)
    else:
        raise LookupError()
    if label_element is not None:
        value_element = label_element.find_next_sibling(tag_name)
    else:
        raise LookupError()
    if value_element is not None:
        return value_element.get_text(strip=True)
    else:
        raise LookupError()


def main():
    """Parser CLI flags"""
    parser = command_parser()
    args = parser.parse_args()

    """Print help message if no CLI flag is given and exit"""
    if len(sys.argv) == 1:
        parser.print_help()
        sys.exit()

    """Print/Search PSX Listings: Only Run the logic if flag is given"""
    if (
        args.search_symbols is not None
    ):  # Print all matched searched terms for ––search-symbols flag
        count_rows = count_csv_rows(filepath="data/psx_listings.csv")
        matched = find_symbols(
            q=args.search_symbols.lower().strip(), source="data/psx_listings.csv"
        )
        table = create_listings_table(
            title=f'Pakistan Stock Exchange --- Search results for "{args.search_symbols}"',
            caption=f' Showing "{len(matched)} of {count_rows}" matching entries',
        )
        i = 1
        for m in matched:
            table.add_row(str(i), m["symbol"], m["name"], m["sector"])
            i += 1
        console = Console()
        console.print(table)
        sys.exit()
    if args.show_listings is not None:
        is_flag_input_empty(args.show_listings)
        count_rows = count_csv_rows(filepath="data/psx_listings.csv")
        table = create_listings_table(
            title="Pakistan Stock Exchange --- Listings",
            caption=f' showing "{args.show_listings.upper().strip()} of {count_rows}" entries',
        )
        if args.show_listings.lower().strip() == "all":  # show all listings
            rows = load_csv_rows("data/psx_listings.csv")
            i = 1
            for row in rows:
                table.add_row(str(i), row["symbol"], row["name"], row["sector"])
                i += 1
            console = Console()
            console.print(table)
            sys.exit()
        if (
            args.show_listings.strip().isnumeric()
            and int(args.show_listings.strip()) > 0
        ):  # show N listings
            if int(args.show_listings) > count_rows:
                print()
                print(
                    f"[yellow]:warning: You asked for {args.show_listings} listings, but only {count_rows} are available.[/yellow]\n\n[cyan]Use a number between 1 and {count_rows}.[/cyan]"
                )
                sys.exit()
            rows = load_csv_rows("data/psx_listings.csv")
            i = 0
            for row in rows:
                if i == int(args.show_listings):
                    break
                else:
                    table.add_row(str(i + 1), row["symbol"], row["name"], row["sector"])
                i += 1
            console = Console()
            console.print(table)
            sys.exit()
        else:
            print()
            print(
                f"[red]:warning: FLAG ERROR [bold underline]{args.show_listings}[/bold underline], only [bold]non-zero positive integers[/bold] are allowed![/red]\n\n[bright_green]:information:  Please use [bold underline]python project.py --help[/bold underline] flag for more supported options[/bright_green]"
            )
            sys.exit()

    """Fetch and Save SYMBOL data from PSX website"""

    if args.fetch is not None:  # When ––fetch <TOP> is given
        # Fetch top PSX market indices data
        if args.fetch.strip().upper() == "TOP":
            # Remove white spaces, uppercase it. Remove any "-" or "_" character
            normalize = args.fetch.strip().upper()
            r = fetch_symbol(symbol=normalize)
            save_html_file(filepath="./data/", symbol="TOP-INDICES", response=r)
            sys.exit()

    if args.fetch is not None:  # When ––fetch flag is given
        symbol = args.fetch.strip().upper()
        is_flag_input_empty(symbol)
        is_symbol_valid(symbol=symbol, source="data/psx_listings.csv")
        r = fetch_symbol(symbol)
        save_html_file(filepath="./data/", symbol=symbol, response=r)
    elif args.force_fetch is not None:  # When ––force-fetch flag is given
        is_flag_input_empty(args.force_fetch)
        symbol = args.force_fetch.strip().upper()
        print()
        print(
            f"[orange_red1]:warning: Bypassing symbol [bold underline]{symbol}[/bold underline] validation and error checkings!!![/orange_red1]\n\n[bold dark_red]:cross_mark: Not recommended for general use, as it might corrupt extracted data. The program might not behave as intended![/bold dark_red]"
        )
        r = force_fetch_symbol(symbol)
        save_html_file(filepath="./data/", symbol=symbol, response=r)
        sys.exit()

    """Extract and Show TOP MARKET INDICES summary using BeautifulSoup"""
    index_desc = {  # Each top index short description
        "KSE100": "Main benchmark, 100 companies (total return",
        "KSE100PR": "KSE100, price return only (excludes dividends)",
        "ALLSHR": "All-share index",
        "KSE30": "30 most liquid companies",
        "KMI30": "30 Shariah-compliant companies",
        "BKTI": "Banking sector tradable index",
        "OGTI": "Oil and gas sector tradable index",
        "KMIALLSHR": "All Shariah-compliant shares",
        "PSXDIV20": "20 high dividends-paying companies",
        "UPP9": "UBL Pakistan Enterprise ETF index",
        "NITPGI": "NIT Pakistan Gateway ETF index",
        "NBPPGI": "NBP Growth ETF index",
        "MZNPI": "Meezan Pakistan ETF index",
        "JSMFI": "JS Global Banking Sector ETF index",
        "ACI": "Alfalah Consumer ETF index",
        "JSGBKTI": "JS Global Banking Sector ETF index",
        "HBLTTI": "HBL Total Treasury ETF index",
        "MII30": "Mahana Islamic index, 30 companies",
    }

    # Extract top PSX market indices data
    if args.market_overview is not None:
        is_flag_input_empty(args.market_overview)
        # Remove white spaces, uppercase it. Remove any "-" or "_" character
        normalize = (
            args.market_overview.strip()
            .upper()
            .translate(args.market_overview.maketrans("", "", "-_"))
        )

        # Fetch and show SUMMARY of TOP MARKET INDICES
        validate_top_indices(name=normalize)
        html = show_stock_info(symbol="TOP-INDICES")
        soup = BeautifulSoup(html, "html.parser")
        index_block = soup.find(
            "div",
            class_="tabs__panel marketIndices__details",
            attrs={"data-name": f"{normalize}"},
        )
        market_status = get_labeled_value(
            soup=soup,
            tag_name="div",
            label="State",
            container_class="markets__item__stat",
            label_class="markets__item__stat__label",
        )
        print("Session:", market_status)
        if index_block is not None:
            print("Index Name:", normalize)
            index_price = get_element_text(
                container=index_block,
                class_name="marketIndices__price",
                tag_name="h1",
                index=0,
            )
            print("Index Price:", index_price)

            # Get index price change (value + percent)
            index_change = get_element_text(
                container=index_block,
                tag_name="span",
                class_name="marketIndices__change",
            )
            if "-" in index_change:
                index_value_change = Text(index_price)
                index_change = f'{" ▼" + index_change}'
                index_value_change.append(index_change, style="red")
            else:
                index_value_change = Text(index_price)
                index_change = f'{" ▲" + index_change}'
                index_value_change.append(index_change, style="green")
            print("Index Price Change:", index_change)
            index_date = get_element_text(
                container=index_block, tag_name="div", class_name="marketIndices__date"
            )
            index_date = index_date.lstrip("As of")
            print("Index Date:", index_date)
            index_high = get_sibling_text(container=index_block, label="High")
            print("High:", index_high)
            index_low = get_sibling_text(container=index_block, label="Low")
            print("Low:", index_low)
            index_volume = get_sibling_text(container=index_block, label="Volume")
            print("Volume:", index_volume)
            # TODO: add red and green indicator for yearly and year-to-day changes, maybe use a function using Text() object
            one_year_change = get_sibling_text(
                container=index_block, label="1-Year Change"
            )
            print("1-Year Change:", one_year_change)
            ytd_change = get_sibling_text(container=index_block, label="YTD Change")
            print("YTD Change:", ytd_change)
            index_previous_close = get_sibling_text(
                container=index_block, label="Previous Close"
            )
            print("Previous Close:", index_previous_close)
            day_range = get_sibling_text(container=index_block, label="DAY RANGE")
            print("DAY RANGE:", day_range)
            week_52_range = get_sibling_text(
                container=index_block, label="52-WEEK RANGE"
            )
            print("52-WEEK RANGE:", week_52_range)

            # TOP INDICES table formation
            index_header_table = create_top_indices_table(
                column_names=["Retrieval Time", "Index Value", "Market Status"],
                row_values=[index_date, index_value_change, market_status],
            )

            index_value_table = create_top_indices_table(
                column_names=["High", "Low", "Volume"],
                row_values=[index_high, index_low, index_volume],
            )
            index_change_table = create_top_indices_table(
                column_names=["1-Year Change", "YTD Change", "Previous Close"],
                row_values=[one_year_change, ytd_change, index_previous_close],
            )
            index_range_table = create_top_indices_table(
                column_names=["Day Range", "52-Week Range"],
                row_values=[day_range, week_52_range],
            )

            """ 
            Grid formation: Using TOP INDICES tables
            """

            index_main_grid = Table.grid(expand=True)
            index_body_grid = Table.grid(expand=True)
            index_header_grid = Table.grid(expand=True)
            index_footer_grid = Table.grid(expand=True)

            # Header tables grid
            index_header_grid.add_column(justify="center")
            index_header_grid.add_row(index_header_table)
            index_header_grid.add_row()

            # Middle tables grid
            index_body_grid.add_column(justify="left", ratio=1)
            index_body_grid.add_column(justify="right", ratio=1)
            index_body_grid.add_row(index_value_table, index_change_table)
            index_body_grid.add_row()

            # Bottom tables grid
            index_footer_grid.add_column(justify="full")
            index_footer_grid.add_row(index_range_table)

            # Main/Outer Grid, holding all other grids
            index_main_grid.add_column(justify="center")
            index_main_grid.add_row(index_header_grid)
            index_main_grid.add_row(index_body_grid)
            index_main_grid.add_row(index_footer_grid)
            index_main_grid.title = (
                f"[bold] PSX: [bold]{normalize}[/bold] Index Overview"
            )
            index_main_grid.caption = f"*[bold]{normalize}[/bold]: {index_desc.get(normalize, "Unknown")}. High, Low and Volume are for today's session."
            print(index_main_grid)

            sys.exit()

    """Extract and Show Stock SYMBOL Info using BeautifulSoup"""

    # Bypass validation for printing stock information using '––force-show-info' flag
    if args.force_show_info is not None:
        html = force_show_stock_info(args.force_show_info)
        soup = BeautifulSoup(html, "html.parser")
        validate_html_file(symbol=args.force_show_info, soup=soup)
        args.show_info = args.force_show_info  # To print validated HTML info

    if args.show_info is not None:
        if (
            args.force_show_info is None
        ):  # Only performing symbol validation if '––force-show-info' flag is not given

            is_symbol_valid(symbol=args.show_info, source="data/psx_listings.csv")
        html = show_stock_info(args.show_info)
        soup = BeautifulSoup(html, "html.parser")
        if (
            args.force_show_info is None
        ):  # Only performing HTML validation if '––force-show-info' flag is not given
            validate_html_file(symbol=args.show_info, soup=soup)

        quote_date = get_element_text(
            container=soup, tag_name="div", class_name="quote__date"
        )  # Get SYMBOL data retrieval time
        _, retrieval_time = quote_date.split("^ As of")

        # SYMBOL Overview
        open_price = get_stats_value(soup=soup, label="Open")  # Open price
        high_price = get_stats_value(soup=soup, label="High")  # High price
        low_price = get_stats_value(soup=soup, label="Low")  # Low price
        total_volume = get_stats_value(soup=soup, label="Volume")  # Total symbol Volume

        # Create stock overview info table
        if soup.title is not None:  # Get title
            title = soup.title.text
            table = create_stock_overview_table(
                title=title,
                caption=f"Showing stock overview for {args.show_info.strip().upper()}",
                first="Open",
                second="High",
                third="Low",
                fourth="Volume",
            )
            table.add_row(
                retrieval_time, open_price, high_price, low_price, total_volume
            )
            console = Console()
            print()
            console.print(table)

        # Bidding information
        current_price = get_element_text(
            container=soup, tag_name="div", class_name="quote__close"
        )  # Get the current price
        change_value = get_element_text(
            container=soup, tag_name="div", class_name="change__value"
        )  # Get the change value/percent of a current price change percent
        change_percent = get_element_text(
            container=soup, tag_name="div", class_name="change__percent"
        )
        if "-" in change_value:
            change_value = "▼" + change_value
            change_price = Text(current_price)
            change_price.append(f" {change_value}{change_percent}", style="red")
        else:
            change_value = "▲" + change_value
            change_price = Text(current_price)
            change_price.append(f" {change_value}{change_percent}", style="green")

        last_day_closing_price = get_stats_value(
            soup=soup, label="LDCP"
        )  # Get last day closing price
        ask_price = get_stats_value(soup=soup, label="Ask Price")  # Get ask Price
        if "0.00" in ask_price:
            ask_price = Text("Market Closed", style="bright_yellow")

        # Create bidding info table
        table = create_bidding_info_table(
            title="Bidding Information",
            caption=f"Bidding overview for {args.show_info.strip().upper()}\n\n*LDCP = Last Day Closing Price",
        )
        table.add_row(change_price, last_day_closing_price, ask_price)
        console = Console()
        print()
        console.print(table)
        sys.exit()


if __name__ == "__main__":
    main()
