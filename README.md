# Fly Early, Fly Smart: 2025 U.S. Flight Delays

CSCE 567 final project by Farid Tavakoli, University of South Carolina, Fall 2026.

**Live site:** https://faridtav.github.io/flight-delays/

**Charts:** https://public.tableau.com/app/profile/farid.tavakoli/viz/FlightDelays2025/AirlineReliability

## Data
- Flights: BTS Reporting Carrier On-Time Performance, all of 2025 (7,001,619 flights)
- Airports: Wikipedia, List of the busiest airports in the United States (scraped)

## Code
Run from the project folder, in order:
1. `python code/scrape_airports.py`: scrapes the airport tables
2. `python code/clean_flights.py`: cleans the 12 monthly BTS zip files in `data/raw_bts/`
3. `python code/merge_data.py`: joins the two datasets and makes the tables for Tableau

Requires: `pip install requests beautifulsoup4 pandas`
