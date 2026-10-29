#!/usr/bin/enc python3
#program to scrape boxofficemojo weekend chart

import requests
from bs4 import BeautifulSoup

URL = 'https://boxofficemojo.com/weekend/2026W31'

def get_soup(url):
    page = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'})
    return BeautifulSoup(page.text, 'html.parser')

def parse_rows(soup):
    movies = []
    for row in soup.find_all('tr')[1:]:
        cells = [td.get_text(strip=True) for td in row.find_all('td')]
        movies.append({
            'rank': cells[0],
            'last_week': cells[1],
            'title': cells[2],
            'gross': cells[3],
            'total': cells[8],
            'weeks': int(cells[9]),
            'distributor': cells[10],
            'debut': 'mojo-annotation-isNewThisWeek' in (row.get('class') or []),
        })
    return movies

def get_ties(pairs, pick):
    best = pick(number for name, number in pairs)
    return [(name, number) for name, number in pairs if number == best]

def format_ties(ties, unit):
    return','.join(f"{name} ({number} {unit})" for name, number in ties)

def main():
    soup = get_soup(URL)
    date_range = soup.find('h4').get_text(strip=True)
    movies = parse_rows(soup)
    print(f"Movie information for the weekend of {date_range}:\n")
    for movie in movies:
        print(f"{movie['rank']:<4} {movie['last_week']:<4} {movie['title'][:35]:<39}"
              f"{movie['gross']:<15}{movie['total']}")
    print()

    debuts= [movie for movie in movies if movie['debut']]
    print(f"There were {len(debuts)} debuts this week!")
    print(f"Biggest debut was {debuts[0]['title']} ({debuts[0]['rank']})")
    print(f"Weakest debut was {debuts[-1]['title']} ({debuts[-1]['rank']})")

    changes = [(movie['title'], int(movie['last_week']) - int(movie['rank']))
            for movie in movies if movie['last_week'] != '-']
    print(f"Biggest gain this week was {format_ties(get_ties(changes, max), 'places')}")
    print(f"Biggest loss this week was {format_ties(get_ties(changes, min), 'places')}")

    weeks = [(movie['title'], movie['weeks']) for movie in movies]
    print(f"Most weeks released was {format_ties(get_ties(weeks, max), 'weeks')}")

    distributors = {}
    for movie in movies:
        distributors[movie['distributor']] = distributors.get(movie['distributor'], 0) + 1
    print(f"Distributor with the most movies was {format_ties(get_ties(distributors.items(),
        max), 'movies')}")

if __name__ == '__main__':
    main()
