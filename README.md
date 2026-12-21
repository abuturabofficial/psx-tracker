# PSX Tracker

<!--toc:start-->

- [PSX Tracker](#psx-tracker)
  - [Features](#features)
  - [Video Demo](#video-demo)
  - [Installation](#installation)
  - [Usage](#usage)
    - [Help Flag](#help-flag)
    - [Fetch Market Data](#fetch-market-data)
    - [Search Information](#search-information)
    - [Show PSX Listed Companies](#show-psx-listed-companies)
    - [Market Overview](#market-overview)
    - [Symbol Stock Market Info](#symbol-stock-market-info)
  - [Project Structure](#project-structure)
  - [Testing](#testing)
  - [Known Limitations](#known-limitations)
  - [Future Improvements](#future-improvements)
  - [Contributions](#contributions)
  - [Disclaimer](#disclaimer)

<!--toc:end-->

Pakistan Stock Exchange (PSX) Tracker is a command-line (CLI) based tool, to programmatically fetch stock prices and their bidding information for symbols (e.g., MEBL, HBL etc.), top indices summaries (e.g., KSE100, KMI30, ACI etc.). It also shows overview summary for MAIN, GEM, and DEBT boards.

![Thumbnail](assets/psx_tracker_demo_thumbnail.webp)

<!-- ![](assets/psx-tracker-symbol-info-demo.webp) ![](assets/psx-tracker-index-overview-demo.webp) -->

> [!TIP]
> Due to limited scope of the project, you will need to manually fetch (`python project.py --fetch <symbol> | <top>`) information and verify if the data is out-of-date (by looking at `Retrieval Time` header).

## Features

- The case-insensitive flag arguments.
- Search the PSX's listed companies either by their symbol or name.
- Fetch market/symbol info using dedicated CLI flags.
- Ability to print all or specified number of PSX's listed companies with their symbol, full name and sector info.
- Market overview for top indices and MAIN, GEM, and DEBT boards.
- Feature flag to nicely show symbol market overview and bidding information.
- The validation checks for wrongly typed inputs with close match suggestions.
- Force flags to bypass symbol validation for newly listed companies that are not in the local database.

## Video Demo

Check out the psx-tracker video demo:

<div align="center">
  <video src="https://github.com/user-attachments/assets/5e29963a-029c-406b-8b30-4c82a4c376d9" width="80%" controls></video>
</div>

## Installation

Fork or Clone the repo to your local development environment:

```bash
git clone https://github.com/abuturabofficial/psx-tracker.git
```

Then `cd` inside the `psx-tracker` directory, and install the required dependencies using `pip`:

```bash
pip install --requirements requirements.txt
```

## Usage

> [!TIP]
> All flag arguments are case-insensitive.

### Help Flag

Run program without any argument to print help information or use `--help` flag

Inside the project folder:

```bash
python project.py
#OR
python project.py --help
```

It prints short description and usage of all the feature flags

### Fetch Market Data

The `--fetch/-f` flag helps to extract latest symbol(ticker) information or overall market summary from the PSX's website.

To fetch symbol information:

```bash
python project.py --fetch PTC
#OR
python project.py --force-fetch <newly_listed_company_symobl>
```

The `--force-fetch` flag helps extract symbol information if local PSX-Listings information is not updated thus far with newly listed companies. You can skip the **symbol validation** step.

To fetch market overview:

```bash
python project.py --fetch top
```

The market overview extraction has some limitations due to how PSX data portal serve the data. Please see [Limitations](#limitations) and [Future Improvements](#future-improvements) sections for details.

### Search Information

The `--search-symbols/-s` flag helps to search through `PSX_LISTINGS.CSV` to find about full company information. Or if you know the company name but don't know what's their PSX's symbol. This flag will list company symbol, full name, sector information based on provided query and their close matches.

To use "search string", surround it with single/double quotes.

```bash
python project.py --search-symbols <keyword> | <"search string">
```

It will show closely matching companies according to your query, you don't need to put/remember exactly the right term to use the search flag. Your matching results will have the company symbol, full name, and the sector name it belongs too.

### Show PSX Listed Companies

The `--show-listings/-sl` flag will print the specified number or all the listed companies with symbol, full name, and sector information.

```bash
python project.py --show-listings 5
```

It will print top 5 listed companies (alphabetically)

To print all the stock listed companies:

```bash
python project --show-listings ALL
```

### Market Overview

The `--market-overview/-o` flag will print the summary for MAIN, GEM, DEBT boards

```bash
python project.py --market-overview
```

The `--market-overview` doesn't need any extra arguments.

The `--index-overview/-io` flag will print the specified PSX's index summary and bidding information.

```bash
python project.py --index-overview KMI30
```

### Symbol Stock Market Info

The `--show-info/-i` flag will print the market summary and bidding information for the given symbol.

```bash
python project.py --show-info HBL
```

The `--force-show-info/-fi` will print the information without local symbol name validation, if that symbol info is fetched with `--force-fetch` flag and local database doesn't have it included yet to pass the validation check.

> [!TIP]
> You can use either longer flag or its respective short version. The both `--fetch` or `-f` flags serve the same purpose.

## Project Structure

- The `assets/` folder contains demo screenshots and videos.
- The `data/` folder holds all the extraction data for symbols and market overview information as `*.HTML` files. It also contains PSX Listings file for validation and searching.
  - The HTML files are not commited upstream. (`.gitignore` rule)
- The file `project.py` contains all the logic for the program to extract and present data on the screen.
- The project's `LICENSE` file contains licensing and use information according to **AGPL 3.0**.
- The `requirements.txt` contains all the required pip modules names
- The `test_project.py` contains unit tests.

```text
psx-tracker
├── assets
│   ├── psx-tracker-index-overview-demo.webp
│   └── psx-tracker-symbol-info-demo.webp
├── data
│   ├── psx_listings.csv
├── LICENSE
├── project.py
├── README.md
├── requirements.txt
└── test_project.py
```

## Testing

The test can be run with:

```bash
pytest test_project.py
```

Currently only limited unit tests are included (see [Future Improvements](#future-improvements) section).

## Known Limitations

> [!IMPORTANT]
> The `psx-tracker` project is my first sizable hand-written program in any language. It might contain jank code, lackluster structure and implementations which might be too obvious for the seasoned coders. Please go easy on me.

The flags like `--show-info <symbol`, `--market-overview` and `--index-overview <index-name>` don't have the ability (yet) to fetch latest information own their own. Or check already fetched information for old timestamps and fetch the latest information automatically before printing those information on the screen.

Due to the current scope of the project, you will need to look at the `Retrieval Time` timestamp. Then decide whether you want to fetch the latest market information manually with the flag `--fetch <symbol> | <top>` to extract fresh data about PSX's symbols or latest Market Summary respectively.

Currently `--fetch TOP` only extract Boards Summary, and TOP Indices data. Due to how portal serve the network requests, it requires unique `X-Req-Id` for other information presented on the main page of PSX Data Portal. This id changes for the session after sometime.

According to CS50P requirements, I needed only 3 custom functions. But naive of me, went ahead and created every implementation as a function. Later, I realized, classes would have been relatively better approach after fulfilling the final project requirements.

> [!WARNING]
> Some design choices might feel stupid or incoherent according to the rest of the code. The few of them are intentional (in my haste to submit the final project) and rest of them are due to my lack of knowledge or clear understanding.

**This project is mainly my attempt to learn Python. I don't care If practically it makes sense or not. As [PSX Data Portal](https://dps.psx.com.pk/) (The same website I extracted data for my program) provides more detailed market information, arguably in the more user friendly manner.**

## Future Improvements

I'm pretty enjoying this project. But it's getting complex for the final project to be submitted for CS50P. That's why I decided to stop for now, and the following improvements will be added in the future if I find the time and motivation:

- [ ] All custom functions should have a docstring and type hints
- [ ] Add unit tests for all custom functions
  - [ ] Refactor some functions for better modularity and testing
  - [ ] Figure out mock testing for `requests.get()` using `unittest.mock` module.
- [ ] Check if symbol data is already fetched, and show appropriate message if overwriting
- [ ] Check if the market is already closed, or it's holiday today. And based on that information, decide to fetch symbol data.
- [ ] If market is in session, the data should be fetch every time user asks for it, regardless of already present file
- [ ] Add `--refresh/-r` flag to allow user to fetch data anyway regardless the market is closed or on holiday
- [ ] Add live display using `rich` module's `Live()` object. (Would need major restructure across the project to fetch live updates every few seconds; maybe will get rate limited too)
- [ ] Enhance `--show-info <symbol>` with **REG** and **FUT** tabs using [`rich`](https://rich.readthedocs.io/en/stable/index.html)(for tabular data) and [`textual`](https://textual.textualize.io/) (for tabs support) modules
  - [ ] A tab for **Company Profile** (Short Description, Key peoples, website etc.)
  - [ ] A tab for **Equity Profile** (All data)
  - [ ] A tab for **Announcements** (Financial Results, Board Meetings, Others, with/without links)
  - [ ] A tab for **Financials** (Annual and Quarterly data)
  - [ ] A tab for **Payouts** (All data)
- [ ] Add **Market Performers** and **Fixed Income Market Performers** data tables info (maybe) using live tabs.

> [!TIP]
> Docstring labels on LSP hover (LazyVim: <kbd>Shift</kbd>+ <kbd>K</kbd>), provide docstring info as short description for the custom functions with type hints as variable and return types.

> [!IMPORTANT]
> Futures parent tag may contain multiple entries like **MEBL-NOVB** and **MEBL-DECB** etc., show relevant months. Each of these `attr` will have their own `Open`, `High`, `Low`, `Close` etc. Keep this in mind while writing extraction logic.

> [!NOTE]
> Market Performers and Fixed Income Market Performers values (tested for Market Performers) can only be fetched using `requests` module if `X-Req-Id = <id>` header is given. I don't know how it's set, but it does change after sometime. Without it, you get either `404 or 403` HTTP errors.
>
> One approach could be to ask the user to get their own id (From browser `Devtools > Network Tab > Fetch/XHR > Performers` and copy your `X-Req-Id` from `Headers > Request headers`)

## Contributions

All kinds of code/docs contributions are more than welcomed. Feel free to fork and modify according to your need or preference.

## Disclaimer

> [!WARNING] This project is intended for proof of work and research purposes only. All the data represented as is, and owned by their respective copyright holders.
