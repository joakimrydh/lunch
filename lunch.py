#!/usr/bin/env python3
"""mudhead lt but updated. Can also be run locally."""

import html
import pprint
import re
import unicodedata

import requests

DAYS = ['Måndag', 'Tisdag', 'Onsdag', 'Torsdag', 'Fredag']
menu = {}

urls = {
    'Bryggan':'https://mersmak.me/vara-stallen/bryggan/',
    'Bricks Eatery':'https://brickseatery.se/lunch',
    # 'Eatery':'https://menu.pej.io/ea/menus/lund',
    'Edison':'https://restaurangedison.se/lunch/',
}

identifiers = {
    'Bryggan':'<p><i><span style="font-weight: 400;">',
    'Bricks Eatery':'<div class="lunch_desc">',
    # 'Eatery':'',
    'Edison':'<div class="lunch_desc">',
}


def bryggan_parser(line: str) -> str:
    return re.split(r'[<>]', line)[6]


def bricks_eatery_parser(line: str) -> str:
    return re.split(r'[<>]', line)[2]


def eatery_parser(line: str) -> str:
    return ''


def edison_parser(line: str) -> str:
    return re.split(r'[<>]', line)[2]


for restaurant, url in urls.items():
    data = requests.get(url)
    parser = locals()[f'{restaurant.lower().replace(' ', '_')}_parser']

    # print(data.text)


    lunch = {d:[] for d in DAYS}

    found_day = DAYS[0]
    next_day_index = 0
    for line in data.text.splitlines():
        if DAYS[next_day_index] in line:
            found_day = DAYS[next_day_index]
            next_day_index = (next_day_index + 1)%5
            continue

        if identifiers[restaurant] in line:
            print(f'Found lunch for {restaurant}, {found_day} in {line}')
            # There is a lot of silly stuff in the strings. Clean it up a bit before storing.
            lunch[found_day].append(html.unescape(unicodedata.normalize("NFKD", parser(line))))

    # print(lunch)
    menu[restaurant] = lunch

pprint.pp(menu, width=120)
