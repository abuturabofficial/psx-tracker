# PSX Tracker

Pakistan Stock Exchange (PSX) Tracker is a command-line (CLI) based tool, to programmatically fetch stock prices and their historical data using ticker symbol (e.g., MEBL, HBL etc.)

#### Video Demo: <URL HERE>

#### Description

:TODO:

## Future Improvements

I'm pretty enjoying this project. But it's get complex for the final project to be submitted for CS50P. That's why I decided to stop for now, and the following improvements will be added in the future if I find the time and motivation:

- [ ] Check if symbol data is already fetched, and show appropriate message if overwriting
- [ ] Check if the market is already closed, or it's holiday today. And based on that information, decide to fetch symbol data.
- [ ] If market is in session, the data should be fetch every time user asks for it, regardless of already present file
- [ ] Add `--refresh/-r` flag to allow user to fetch data anyway regardless the market is closed or on holiday

> [!WARNING]
> This project is intended for proof of work and research purposes only. All the data represented is owned by their respective copyright owners.
