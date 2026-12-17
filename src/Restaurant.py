"""Base restaurant class"""


import html
import re
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

import requests

DAYS = ['Måndag', 'Tisdag', 'Onsdag', 'Torsdag', 'Fredag']

class Restaurant:
    """Base restaurant class.

    name and url are simple strings.
    pattern is a regex pattern for finding the lunch info.
       The lunch data should be in the first catching group.
       Optional lunch category should be in the second.
    """
    _today = datetime.now(tz=timezone.utc)
    # base_cache_path = Path.home() / '.cache/lunch' / _today.strftime('')
    base_cache_path = Path.cwd() / '.cache/lunch' / _today.strftime('%Y/%V')

    def __init__(self, name: str, url: str, pattern: str):
        self.name = name
        self._url = url
        self._pattern = re.compile(f'.*>({"|".join(DAYS)})|{pattern}')

        self.menu = {d:[] for d in DAYS}

    def _fetch(self, force: bool = False) -> str:
        cache_path = self.base_cache_path / self.name.lower().replace(' ', '_')
        if force or not cache_path.exists():
            try:
                data = requests.get(self._url).text
            except requests.exceptions.RequestException as err:
                print(err)
                return ''
            self.base_cache_path.mkdir(exist_ok=True, parents=True)
            cache_path.write_text(data)
        else:
            data = cache_path.read_text()
        return data

    def _populate_menu(self, data: str) -> None:
        if not data:
            self.menu = {d:['Ingen meny hittad'] for d in DAYS}
            return

        matches = self._pattern.findall(data)
        print(matches)

        if matches[0][0]:
            # If the days are first, loop and save
            current_day = matches[0][0]
            _title = ''
            for day, food, *title in matches:
                if len(title) and len(title[0]):
                    _title = title[0]
                if day:
                    current_day = day
                if food:
                    if _title:
                        food = f'{_title}: {food}'
                        _title = ''
                    self.menu[current_day].append(html.unescape(unicodedata.normalize("NFC", food)).strip())
        else:
            # If the days are not first, save food until a day is found.
            foods_of_the_day = []
            for day, food in matches:
                if day:
                    self.menu[day] = foods_of_the_day
                    foods_of_the_day = []
                if food:
                    foods_of_the_day.append(html.unescape(unicodedata.normalize("NFC", food)).strip())

    def get_menu(self, force: bool = False) -> dict[str, list[str]]:
        self._populate_menu(self._fetch(force))
        return self.menu

    def get_row(self, day: str, columns: tuple[int, int]) -> list[str]:
        """Get the table row to print for a day.

        columns is a tuple with cumulative column widths.
        """
        name_field_width, terminal_width = columns
        name_field = f'{self.name: <{name_field_width}}' if name_field_width else ''
        lines = []
        for food in self.menu[day]:
            lines.append(f'{name_field} * {food}')
            name_field = ' ' * name_field_width

            while len(lines[-1]) > terminal_width:
                best_split = lines[-1][:terminal_width+1].rindex(' ')
                lines[-1], _line = lines[-1][:best_split], lines[-1][best_split+1:]
                lines.append(f'{name_field}   {_line}')

        return lines
