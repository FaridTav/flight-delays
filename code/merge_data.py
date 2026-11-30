# Cleans airport and flight data. Reads flight and airport CSV files and makes cleaned and Tableau tables.

import os
import pandas as pd

# Cleans the airports
# Removes footnotes and turns passenger counts into numbers.
airports = pd.read_csv('data/airports_scraped.csv', dtype=str)
for col in airports.columns:
    airports[col] = airports[col].str.split('[').str[0].str.strip()
    if col.startswith('Passengers'):
        airports[col] = pd.to_numeric(airports[col].str.replace(',', ''), errors='coerce')
airports = airports[airports['IATA'].str.len() == 3].drop_duplicates(subset='IATA')
airports['Passenger Change Since 2019'] = airports['Passengers 2025'] / airports['Passengers 2019'] - 1
airports.to_csv('data/airports_clean.csv', index=False)

# Loads the flights
flights = pd.read_csv('data/flights_2025_clean.csv.gz')
# Marks a flight if it was late or cancelled.
flights['LateOrCancelled'] = ((flights['DepDel15'] == 1) | (flights['Cancelled'] == 1)).astype(int)

# Summarizes the flights
def summarize(data, group_by):
    """Summarize flight counts and delay rates for each group."""
    groups = data.groupby(group_by)
    summary = pd.DataFrame()
    summary['Flights'] = groups['Cancelled'].count()
    summary['Late Departure Rate'] = groups['DepDel15'].mean()
    summary['Late Arrival Rate'] = groups['ArrDel15'].mean()
    summary['Cancellation Rate'] = groups['Cancelled'].mean()
    summary['Late or Cancelled Rate'] = groups['LateOrCancelled'].mean()
    summary['Median Departure Delay'] = groups['DepDelay'].median()
    summary['On-Time Arrival Rate'] = 1 - summary['Late Arrival Rate']
    return summary.reset_index()


# Joins the airport data
# Adds flight summaries and scraped details to each airport.
airports = airports.rename(columns={'IATA': 'Origin'})
names = flights[['Origin', 'OriginCityName', 'OriginState']].drop_duplicates(subset='Origin')
merged = names.merge(summarize(flights, 'Origin')).merge(airports, how='left')
print(f'{merged["Airport"].notnull().sum()} of {len(airports)} scraped airports matched the flight data')
merged['Hub Size'] = merged['Hub Size'].fillna('Small / Other')

# Saves chart tables
os.makedirs('data/tableau', exist_ok=True)
merged.to_csv('data/tableau/airports_merged.csv', index=False)
summarize(flights, 'Airline').to_csv('data/tableau/airlines.csv', index=False)
summarize(flights, ['DayOfWeek', 'DayName', 'DepHour']).to_csv('data/tableau/day_hour.csv', index=False)

# Makes the state table
states = flights[~flights['OriginState'].isin(['PR', 'VI', 'TT'])]
summarize(states, 'OriginState').to_csv('data/tableau/states.csv', index=False)

# Makes the monthly table
national = summarize(flights, 'Month')
national['Airline'] = 'All airlines'
pd.concat([summarize(flights, ['Month', 'Airline']), national]).to_csv('data/tableau/monthly.csv', index=False)

# Makes the delay cause table
# Calculates the share of each delay cause.
causes = {'CarrierDelay': 'Airline problems', 'LateAircraftDelay': 'Late-arriving aircraft',
          'NASDelay': 'National Air System', 'WeatherDelay': 'Weather', 'SecurityDelay': 'Security'}
minutes = flights.groupby('Airline')[list(causes.keys())].sum()
minutes.loc['All airlines'] = minutes.sum()
cause_rows = []
for airline in minutes.index:
    for col, cause in causes.items():
        cause_rows.append({'Airline': airline, 'Cause': cause,
                           'Delay Minutes': minutes.loc[airline, col],
                           'Share of Delay Minutes': minutes.loc[airline, col] / minutes.loc[airline].sum()})
pd.DataFrame(cause_rows).to_csv('data/tableau/delay_causes.csv', index=False)