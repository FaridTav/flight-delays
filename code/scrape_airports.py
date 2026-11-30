# Scrapes US airport hub tables. Reads Wikipedia's busiest airports page and makes data/airports_scraped.csv.

import requests
from bs4 import BeautifulSoup
import csv

# Downloads the page
headers = { "User-Agent": "Mozilla/5.0" }
response = requests.get('https://en.wikipedia.org/wiki/List_of_the_busiest_airports_in_the_United_States',
                        headers=headers)
soup = BeautifulSoup(response.content, 'html.parser')

# Finds the airport tables
# The hub tables have 16 columns and an IATA column.
tables = soup.find_all('table', class_='wikitable')
print(f'There are {len(tables)} tables on the page')

airports = []
for table in tables:
    header_row = table.find('tr')
    header_names = [th.text.strip() for th in header_row.find_all('th')]
    if len(header_names) != 16 or not any('IATA' in name for name in header_names):
        continue

    if 'large' in header_names[1].lower():
        hub_size = 'Large'
    else:
        hub_size = 'Medium'

    # Keeps the year and ignores any footnote text.
    years = [name[:4] for name in header_names[6:]]

    # Reads each airport row
    for row in table.find_all('tr')[1:]:
        cells = row.find_all(['th', 'td'])
        if len(cells) == 16:
            airport = {
                'Rank': cells[0].text.strip(),
                'Airport': cells[1].text.strip(),
                'IATA': cells[2].text.strip(),
                'City': cells[3].text.strip(),
                'Metro Area': cells[4].text.strip(),
                'State': cells[5].text.strip(),
                'Hub Size': hub_size
            }
            for i, year in enumerate(years):
                airport[f'Passengers {year}'] = cells[6 + i].text.strip()
            airports.append(airport)

print(f'Found {len(airports)} airports on the page')

# Saves the CSV file
filename = 'data/airports_scraped.csv'
with open(filename, 'w', newline='', encoding='utf-8') as file:
    writer = csv.DictWriter(file, fieldnames=list(airports[0].keys()))
    writer.writeheader()
    for airport in airports:
        writer.writerow(airport)

print(f'Saved {len(airports)} airports to {filename}')
