from typing import Iterator
import requests
from bs4 import BeautifulSoup, Tag
from fake_useragent import UserAgent
from rich.console import Console
from rich.table import Table
from rich.text import Text
from rich import print, style, box
from rich.prompt import Prompt
from rich.align import Align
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
            url = f"https://dps.psx.com.pk/"
        else:
            print()
            print(
                f"[dim cyan]:hourglass_flowing_sand: Please hold on, fetching stock information for [bold underline]{symbol}[/bold underline] from PSX Data Portal..."
            )
            url = f"https://dps.psx.com.pk/company/{symbol}"
        headers = {
            "User-Agent": UserAgent().random,
            "Accept-Language": "en-US,en;q=0.9",
            "Accept-Encoding": "gzip, deflate",
            "Referer": "https://google.com",
        }
        session = requests.session()
        response = session.get(url=url, headers=headers, timeout=5)
        response.raise_for_status()
    except requests.exceptions.ConnectionError as err:
        print()
        print(
            f"[bold red]:cross_mark: Couldn't fetch your data. Please check your internet connection![/bold red]\n\n[dim yellow]:information:  {err}[/dim yellow]"
        )
        sys.exit()
    except requests.exceptions.Timeout as err:
        print()
        print(
            "[bold red]:cross_mark: Request timed out![/bold red]\n\n[dim yellow]:information:  [underline]{err}[/underline][/dim yellow]"
        )
        sys.exit()
    except requests.exceptions.HTTPError as err:
        print()
        print(
            f"[bold red]:cross_mark: Couldn't find data for [underline]{symbol}[/underline]. Please check your spellings, and try again later.[/red bold]\n\n[dim yellow]:information:  [underline]{err}[underline]"
        )
        sys.exit()
    else:
        return response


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
            difflib.get_close_matches(q, match_database, n=1, cutoff=0.75)
            for q in query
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
        description="PSX Tracker is a CLI program to fetch and show latest ticker information about market symbols(tickers), market overview of top PSX's indices, and summary for MAIN, GEM and DEBT Boards.",
    )
    parser.add_argument(
        "-f",
        "--fetch",
        metavar="<symbol> | <top>",
        help="fetch symbol (MEBL, HBL, PTC etc.) data from PSX Data Portal, validates the symbol, and doesn't run if symbol isn't in the database. The <top> fetches PSX TOP INDICES market summary, and MAIN, GEM and DEBT boards summary for market wide stats",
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
        action="store_true",
        help="show market wide state, trades, volume, and value for the MAIN, GEM and DEBT BOARDS",
    )
    parser.add_argument(
        "-io",
        "--index-overview",
        metavar="<kse100> | <kmi30>",
        help="show overview of an index, e.g. KSE100, KMI30 etc.",
    )
    parser.add_argument(
        "-i",
        "--show-info",
        metavar="<symbol>",
        help="<symbol> print stock info for given SYMBOL",
    )
    parser.add_argument(
        "-fi",
        "--force-show-info",
        metavar="<symbol>",
        help="print stock info for SYMBOL, this flag doesn't validate any symbol input and complements --force-fetch flag, by allowing printing the stock information if the program doesn't have the updated PSX listings",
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


def get_styled_text(txt: str) -> Text:
    """
    Stylize the change values(red and green for respective trend) for SYMBOL and TOP indices using rich Text() object
    """
    if "-" in txt and "%" in txt:
        txt = " ▼" + txt
        return Text(text=txt, style="red")
    elif "0.00" in txt:
        return Text(text="Market Closed", style="bright_yellow")
    elif "Open" in txt:
        return Text(text=txt, style="green")
    elif "Pre-Open" in txt:
        return Text(text=txt, style="dim green")
    elif "Ready" in txt:
        return Text(text=txt, style="bright_yellow")
    elif "Break" in txt:
        return Text(text=txt, style="dim bright_yellow")
    elif "Closed" in txt:
        return Text(text=txt, style="red")
    else:
        txt = " ▲" + txt
        return Text(text=txt, style="green")


def create_stock_table(
    column_names, row_values, style="grey19", table_borders=box.HEAVY_HEAD
):
    table = Table(expand=True, box=table_borders, header_style="bold grey0")
    for col in column_names:
        table.add_column(col, justify="center", style=style, ratio=1, no_wrap=True)
    table.add_row(*row_values)
    return table


def create_board_grid(board_dict, title, date=None):
    if title == "DEBT BOARD":
        board_tables_grid = Table.grid(expand=False)
    else:
        board_tables_grid = Table.grid(expand=True)
    board_tables_grid.add_column(justify="center")
    board_tables_list = []
    for d in board_dict:
        board_tables = Table(
            title=d["Title"].title(),
            expand=True,
            min_width=38,
            show_lines=True,
            show_header=False,
        )
        board_tables.add_column(width=8)
        board_tables.add_column(justify="right", width=18)
        board_tables.add_row("[bold]State", get_styled_text(txt=d["State"]))
        board_tables.add_row("[bold]Trades", d["Trades"])
        board_tables.add_row("[bold]Volume", d["Volume"])
        board_tables.add_row("[bold]Value", d["Value"])
        board_tables_list.append(board_tables)
    if date is not None:
        board_tables_grid.title = f"[bold underline]{title.upper()}[/bold underline]\n\n[bold]Retrieval Time:[/bold] [cyan]{date}"
    else:
        board_tables_grid.title = f"[bold underline]{title.upper()}[/bold underline]"
    board_tables_grid.add_row()
    board_tables_grid.add_row(*board_tables_list[:5])
    board_tables_grid.add_row(*board_tables_list[5:9])
    board_tables_grid.add_row()

    return board_tables_grid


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
    print()
    print(
        f"[dim cyan]:magnifying_glass_tilted_left: Validating input index [bold underline]{name}[/bold underline] against available PSX's official Indices..."
    )
    if name in top_market_indices:
        print()
        print(
            f"[bright_green]:white_check_mark: Validation Successful. The index [bold underline]{name}[/bold underline] is valid."
        )
        print()
        return name
    else:
        # Get close matches for wrongly typed index name
        matches = difflib.get_close_matches(name, top_market_indices, cutoff=0.5)
        matches = " or ".join(match for match in matches)
        if not matches:
            matches = "__"
        print()
        print(
            f"[red]:cross_mark: Validation Failed! Unknown index [bold underline]{name}[/bold underline]. Please type a correct PSX index name![/red]\n\n[bright_green]:information:  Did you mean [bold underline]{matches}[/bold underline]?[/bright_green]"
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
        for i, m in enumerate(matched, start=1):
            table.add_row(str(i), m["symbol"], m["name"], m["sector"])
        console = Console()
        console.print(table)
        sys.exit()
    if args.show_listings is not None:
        is_flag_input_empty(args.show_listings)
        count_rows = count_csv_rows(filepath="data/psx_listings.csv")
        table = create_listings_table(
            title="Pakistan Stock Exchange --- Listings",
            caption=f'showing "{args.show_listings.upper().strip()} of {count_rows}" entries',
        )
        if args.show_listings.lower().strip() == "all":  # show all listings
            rows = load_csv_rows("data/psx_listings.csv")
            for i, row in enumerate(rows, start=1):
                table.add_row(str(i), row["symbol"], row["name"], row["sector"])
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
            for i, row in enumerate(rows, start=0):
                if i == int(args.show_listings):
                    break
                else:
                    table.add_row(str(i + 1), row["symbol"], row["name"], row["sector"])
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

    """
    Extract and show MAIN, GEM, DEBT BOARDS Data with ––market-overview flag
    """

    if args.market_overview:
        html = show_stock_info(symbol="TOP-INDICES")
        soup = BeautifulSoup(html, "html.parser")
        # Get Boards Date
        header_tag = soup.find("div", class_="header")
        if header_tag is None:
            raise LookupError("The header_tag is missing for get boards date")
        topbar_status_tag = header_tag.find("div", class_="topbar__status")
        if topbar_status_tag is None:
            raise LookupError("The topbar_status_tag is missing for get boards date")
        boards_date_tag = topbar_status_tag.find("div", class_="topbar__status__label")
        if boards_date_tag is None:
            raise LookupError("The boards_date_tag is misising to get boards date")
        boards_date_value = boards_date_tag.get_text(strip=True)

        # Get Board Block
        boards_block = soup.find("div", class_="glide", id="marketsSlider")
        main_board, gem_board, debt_board = [], [], []
        if boards_block is None:
            raise LookupError("The glider tag for main,gem, and debt boards is missing")
        slides = boards_block.find_all(class_="glide__slide")
        for slide in slides:
            key = str(slide["data-key"])
            title_tag = slide.find(class_="markets__item__title")
            if title_tag is None:
                raise LookupError(
                    "The title tag for 'class = markets__item__title' is missing"
                )
            title = title_tag.get_text(strip=True)
            record = {"Title": title}
            stats = slide.find_all("div", class_="markets__item__stat")
            for stat in stats:
                label, value = stat.stripped_strings
                record[label] = value
            if key.startswith("GEM-"):
                gem_board.append(record)
            elif key == "BNB":
                debt_board.append(record)
            else:
                main_board.append(record)

        """
        Tables MAIN, GEM, DEBT BOARDS
        """
        console = Console()

        main_tables_grid = create_board_grid(
            board_dict=main_board, title="MAIN BOARD", date=boards_date_value
        )
        console.print(Align.center(main_tables_grid))

        # GEM Board GRID
        gem_tables_grid = create_board_grid(board_dict=gem_board, title="GEM BOARD")
        console.print(Align.center(gem_tables_grid))

        # DEBT BOARD GRID
        debt_tables_grid = create_board_grid(board_dict=debt_board, title="DEBT BOARD")
        console.print(Align.center(debt_tables_grid))

    """Extract and Show TOP MARKET INDICES summary using BeautifulSoup"""
    index_desc = {  # Each top index short description
        "KSE100": "Main benchmark, 100 companies (total return)",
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
    if args.index_overview is not None:
        is_flag_input_empty(args.index_overview)
        # Remove white spaces, uppercase it. Remove any "-" or "_" character
        normalize = (
            args.index_overview.strip()
            .upper()
            .translate(args.index_overview.maketrans("", "", "-_"))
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
        # Market Session State
        market_status = get_styled_text(
            txt=get_sibling_text(
                container=soup, class_name="markets__item__stat__label", label="State"
            )
        )
        if index_block is not None:
            index_value = get_element_text(
                container=index_block,
                class_name="marketIndices__price",
                tag_name="h1",
                index=0,
            )

            # Get index price change (value + percent)
            index_change = get_element_text(
                container=index_block,
                tag_name="span",
                class_name="marketIndices__change",
            )
            index_value_change = Text(index_value).append(
                get_styled_text(txt=index_change)
            )
            index_date = get_element_text(
                container=index_block, tag_name="div", class_name="marketIndices__date"
            )
            index_date = Text(text=index_date.lstrip("As of"), style="grey42")
            index_high = get_sibling_text(container=index_block, label="High")
            index_low = get_sibling_text(container=index_block, label="Low")
            index_volume = get_sibling_text(container=index_block, label="Volume")
            one_year_change = get_styled_text(
                txt=get_sibling_text(container=index_block, label="1-Year Change")
            )
            ytd_change = get_styled_text(
                txt=get_sibling_text(container=index_block, label="YTD Change")
            )
            index_previous_close = Text(
                text=get_sibling_text(container=index_block, label="Previous Close"),
                style="dim cyan",
            )
            day_range = get_sibling_text(container=index_block, label="DAY RANGE")
            week_52_range = get_sibling_text(
                container=index_block, label="52-WEEK RANGE"
            )

            # TOP INDICES table formation
            index_header_table = create_stock_table(
                column_names=["Retrieval Time", "Index Value", "Market Status"],
                row_values=[index_date, index_value_change, market_status],
            )

            index_value_table = create_stock_table(
                column_names=["High", "Low", "Volume"],
                row_values=[index_high, index_low, index_volume],
            )
            index_change_table = create_stock_table(
                column_names=["1-Year Change", "YTD Change", "Previous Close"],
                row_values=[one_year_change, ytd_change, index_previous_close],
            )
            index_range_table = create_stock_table(
                column_names=["Day Range", "52-Week Range"],
                row_values=[day_range, week_52_range],
            )

            """ 
            Grid formation: Using TOP INDICES tables
            """

            console = Console()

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
            console.print(index_main_grid)

            sys.exit()

    """Extract and Show Stock SYMBOL Info using BeautifulSoup"""

    # Bypass validation for printing stock information using '––force-show-info' flag
    if args.force_show_info is not None:
        html = force_show_stock_info(args.force_show_info)
        soup = BeautifulSoup(html, "html.parser")
        args.show_info = args.force_show_info  # To print validated HTML info

    if args.show_info is not None:
        if (
            args.force_show_info is None
        ):  # Only performing symbol validation if '––force-show-info' flag is not given

            is_symbol_valid(symbol=args.show_info, source="data/psx_listings.csv")
        html = show_stock_info(args.show_info)
        soup = BeautifulSoup(html, "html.parser")

        quote_date = get_element_text(
            container=soup, tag_name="div", class_name="quote__date"
        )  # Get SYMBOL data retrieval time
        _, retrieval_time = quote_date.split("^ As of")

        # SYMBOL Overview
        current_price = get_element_text(
            container=soup, tag_name="div", class_name="quote__close"
        )  # Get the current price
        change_value = get_element_text(
            container=soup, tag_name="div", class_name="change__value"
        )  # Get the change value/percent of a current price change percent
        change_percent = get_element_text(
            container=soup, tag_name="div", class_name="change__percent"
        )
        current_symbol_price = Text(text=current_price).append(
            get_styled_text(txt=change_value + change_percent)
        )

        # SYMBOL Bidding information
        symbol_reg_block = soup.find(
            "div", class_="tabs__panel", attrs={"data-name": "REG"}
        )
        if symbol_reg_block is not None:
            # Symbol market Overview
            symbol_open_price = get_sibling_text(
                container=symbol_reg_block, label="Open"
            )
            symbol_high_price = get_sibling_text(
                container=symbol_reg_block, label="High"
            )
            symbol_low_price = get_sibling_text(container=symbol_reg_block, label="Low")
            symbol_volume = get_sibling_text(container=symbol_reg_block, label="Volume")
            # Symbol bidding information
            symbol_circuit_breaker = get_sibling_text(
                container=symbol_reg_block, label="CIRCUIT BREAKER"
            )
            symbol_day_range = get_sibling_text(
                container=symbol_reg_block, label="DAY RANGE"
            )
            symbol_52_week_range = get_sibling_text(
                container=symbol_reg_block, label="52-WEEK RANGE ^"
            )
            symbol_ask_price = get_styled_text(
                txt=get_sibling_text(container=symbol_reg_block, label="Ask Price")
            )
            symbol_ask_volume = get_sibling_text(
                container=symbol_reg_block, label="Ask Volume"
            )
            symbol_bid_price = get_sibling_text(
                container=symbol_reg_block, label="Bid Price"
            )
            symbol_bid_volume = get_sibling_text(
                container=symbol_reg_block, label="Bid Volume"
            )
            symbol_ldcp = Text(
                text=get_sibling_text(container=symbol_reg_block, label="LDCP"),
                style="grey42",
            )
            symbol_var = get_sibling_text(container=symbol_reg_block, label="VAR")
            symbol_haircut = get_sibling_text(
                container=symbol_reg_block, label="HAIRCUT"
            )
            symbol_pe_ratio = get_sibling_text(
                container=symbol_reg_block, label="P/E Ratio (TTM) **"
            )
            symbol_1_year_change = get_styled_text(
                txt=get_sibling_text(
                    container=symbol_reg_block, label="1-Year Change * ^"
                )
            )
            symbol_ytd_change = get_styled_text(
                txt=get_sibling_text(container=symbol_reg_block, label="YTD Change * ^")
            )

            """
            SYMBOL Overview and Bidding Info Tables
            """

            symbol_overview_table = create_stock_table(
                column_names=["Retrieval Time", "Current Price"],
                row_values=[retrieval_time, current_symbol_price],
            )
            if soup.title is not None:
                symbol_overview_table.title = (
                    f"[bold]{soup.title.text} - REG (Regular market)"
                )
            symbol_info_table = create_stock_table(
                column_names=["Open", "High", "Low", "Volume"],
                row_values=[
                    symbol_open_price,
                    symbol_high_price,
                    symbol_low_price,
                    symbol_volume,
                ],
            )
            symbol_bidding_info_table_one = create_stock_table(
                column_names=["CIRCUIT BREAKER", "DAY RANGE", "52-WEEK RANGE ^"],
                row_values=[
                    symbol_circuit_breaker,
                    symbol_day_range,
                    symbol_52_week_range,
                ],
            )
            symbol_bidding_info_table_two = create_stock_table(
                column_names=["ASK PRICE", "ASK VOLUME", "BID PRICE", "BID VOLUME"],
                row_values=[
                    symbol_ask_price,
                    symbol_ask_volume,
                    symbol_bid_price,
                    symbol_bid_volume,
                ],
            )
            symbol_bidding_info_table_three = create_stock_table(
                column_names=["LDCP ***", "VAR", "HAIRCUT", "P/E Ratio (TTM) **"],
                row_values=[symbol_ldcp, symbol_var, symbol_haircut, symbol_pe_ratio],
            )
            symbol_bidding_info_table_four = create_stock_table(
                column_names=["1-Year Change * ^", "YTD Change * ^"],
                row_values=[symbol_1_year_change, symbol_ytd_change],
            )
            symbol_bidding_info_table_four.caption = f"Showing stock overview for [bold]{args.show_info.strip().upper()}[/bold]\n\n[bold]***[/bold] Last Day Closing Price\n[bold]**[/bold] Based on unconsolidated financials\n[bold]*[/bold] Returns not adjusted for payouts\n[bold]^[/bold] The historical stock prices have been adjusted to reflect stock splits to ensure comparability over time"

            console = Console()

            print()
            console.print(symbol_overview_table)
            print()
            console.print(symbol_info_table)
            print()
            console.print(symbol_bidding_info_table_one)
            print()
            console.print(symbol_bidding_info_table_two)
            print()
            console.print(symbol_bidding_info_table_three)
            print()
            console.print(symbol_bidding_info_table_four)
            sys.exit()


if __name__ == "__main__":
    main()
