# PSX Tracker

Pakistan Stock Exchange (PSX) Tracker is a command-line (CLI) based tool, to programmatically fetch stock prices and their historical data using ticker symbol (e.g., MEBL, HBL etc.)

> [!TIP]
> Due to limited scope of the project, you will need to manually fetch (`python project.py --fetch <symbol>`) information and verify if the data is out-of-date (by looking at `Retrieval Time` header).

#### Video Demo: <URL HERE>

#### Description

:TODO:

## Future Improvements

I'm pretty enjoying this project. But it's get complex for the final project to be submitted for CS50P. That's why I decided to stop for now, and the following improvements will be added in the future if I find the time and motivation:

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

> [!IMPORTANT]
> Futures parent tag may contain multiple entries like **MEBL-NOVB** and **MEBL-DECB** etc., show relevant months. Each of these `attr` will have their own `Open`, `High`, `Low`, `Close` etc. Keep this in mind while writing extraction logic.

- [ ] Add **Market Performers** and **Fixed Income Market Performers** data tables
  - These values (tested for Market Performers) can only be fetched using `requests` module if `X-Req-Id = <id>` header is given. I don't know how it's set, but it does change after sometime. Without it, you get either `404 or 403` HTTP errors.
  - One approach could be to ask the user to get their own id (From browser `Devtools > Network Tab > Fetch/XHR > Performers` and copy your `X-Req-Id` from `Headers > Request headers`)

<details open>
<summary>⚠️ <strong>Disclaimer:</strong></summary>

> This project is intended for proof of work and research purposes only. All the data represented as is, and owned by their respective copyright owners.

</details>
