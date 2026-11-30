# Cleans 2025 BTS flight data. Reads zip files from data/raw_bts and makes data/flights_2025_clean.csv.gz.

import glob
import zipfile
import pandas as pd

columns = ['Month', 'DayOfWeek', 'FlightDate', 'Reporting_Airline',
           'Flight_Number_Reporting_Airline', 'Origin', 'OriginCityName', 'OriginState',
           'CRSDepTime', 'DepDelay', 'DepDel15', 'ArrDel15', 'Cancelled',
           'CarrierDelay', 'WeatherDelay', 'NASDelay', 'SecurityDelay', 'LateAircraftDelay']

# Loads the data
months = []
for path in glob.glob('data/raw_bts/*.zip'):
    zip_file = zipfile.ZipFile(path)
    for name in zip_file.namelist():
        if name.endswith('.csv'):
            months.append(pd.read_csv(zip_file.open(name), usecols=columns))
flights = pd.concat(months)
print(f'Loaded {len(flights)} flights from {len(months)} files')

# Cleans the rows
flights = flights.drop_duplicates()
flights = flights.dropna(subset=['FlightDate', 'Reporting_Airline', 'Origin', 'CRSDepTime'])

# Removes invalid rows
flights = flights[flights['CRSDepTime'] % 100 < 60]
flights = flights[(flights['Cancelled'] == 1) | (flights['DepDelay'].notnull())]
print(f'{len(flights)} flights left after cleaning')

# Adds chart columns
airline_names = {
    'AA': 'American Airlines', 'AS': 'Alaska Airlines', 'B6': 'JetBlue Airways',
    'DL': 'Delta Air Lines', 'F9': 'Frontier Airlines', 'G4': 'Allegiant Air',
    'HA': 'Hawaiian Airlines', 'MQ': 'Envoy Air', 'NK': 'Spirit Airlines',
    'OH': 'PSA Airlines', 'OO': 'SkyWest Airlines', 'UA': 'United Airlines',
    'WN': 'Southwest Airlines', 'YX': 'Republic Airways', '9E': 'Endeavor Air'
}
day_names = {1: 'Mon', 2: 'Tue', 3: 'Wed', 4: 'Thu', 5: 'Fri', 6: 'Sat', 7: 'Sun'}
flights['Airline'] = flights['Reporting_Airline'].map(airline_names)
flights['DayName'] = flights['DayOfWeek'].map(day_names)
flights['DepHour'] = flights['CRSDepTime'] // 100 % 24

# Saves the file
flights.to_csv('data/flights_2025_clean.csv.gz', index=False)