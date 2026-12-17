#!/usr/bin/env python3
"""Like mudhead.se/lt but updated. Can be run locally."""

import argparse
from datetime import datetime, timezone

from src.Restaurant import DAYS, Restaurant

_restaurants = {
    'Bricks' : Restaurant('Bricks Eatery', 'https://brickseatery.se/lunch', r'.*lunch_desc">(.+)</div>|lunch_title">(Pizza|Äppelpaj)</span>'),
    'Bryggan' : Restaurant('Bryggan', 'https://mersmak.me/vara-stallen/bryggan/', r'<p><i><span style="font-weight: 400;">(.+)</span>'),
    'Edison' : Restaurant('Edison', 'https://restaurangedison.se/lunch/', r'.*lunch_desc">(.+)</div>|lunch_title">(Pizza|Äppelpaj)</span>'),
    'Höjdpunkten' : Restaurant('Höjdpunkten', 'https://www.smakapakina.se/meny', r''),
    'Kantin': Restaurant('Kantin', 'https://www.kantinlund.se/', r'oneComWebmail-size">(\w.+?)</span>'),
    'Medicon Village': Restaurant('Medicon Village', 'https://restauranginspira.se/', r'.*lunch_desc">(.+)</div>|lunch_title">.* \| (.*)</span>'),
}


def show_menu(*, days: list[str] | None=None, restaurants: list[str] | None=None, width: int=80):

    if days is None:
        days = DAYS
    else:
        if 'Idag' in days:
            days[days.index('Idag')] = DAYS[int(datetime.now(tz=timezone.utc).strftime('%u'))-1]
        days = [d for d in DAYS if d in days]

    if restaurants is None:
        restaurants = list(_restaurants)

    max_name_len = 0
    for r in restaurants:
        max_name_len = max(max_name_len, len(_restaurants[r].name))
        _restaurants[r].get_menu()

    for day in days:
        print(day)
        print('-' * width)
        for r in restaurants:
            row = _restaurants[r].get_row(day, (max_name_len, width))
            print('\n'.join(row))
            print()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument(
        '-r', '--restaurants', help='Restaurants to show',
        choices=list(_restaurants), nargs='*', default=None, type=str,
    )
    parser.add_argument(
        '-nr', '--not-restaurants', help='Restaurants to hide',
        choices=list(_restaurants), nargs='*', default=None, type=str,
    )
    # parser.add_argument(
    #     '-y', '--year', help='Year, defaults to current year',
    #     default=-1, type=int
    # )
    # parser.add_argument(
    #     '-w', '--week', help='Week, defaults to current week',
    #     default=-1, type=int
    # )
    parser.add_argument(
        '-d', '--days', help='Days to show, defaults to all weekdays',
        choices=DAYS + ['Idag'], nargs='*', default=None, type=str,
    )
    parser.add_argument(
        '-tw', '--terminal-width', help='Width of the terminal and the printed table, defaults to 80',
        default=80, type=int,
    )

    args = parser.parse_args()

    if args.restaurants:
        restaurants = set(args.restaurants)
    else:
        restaurants = set(_restaurants)
    if args.not_restaurants:
        restaurants -= set(args.not_restaurants)

    show_menu(days=args.days, restaurants=sorted(restaurants), width=args.terminal_width)
