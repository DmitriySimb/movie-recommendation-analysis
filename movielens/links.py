import re
from collections import Counter

import requests
from bs4 import BeautifulSoup


class Links:
    USERAGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36\
    (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

    ACCEPT = "text/html"

    ALL_FIELDS = [
        "Director",
        "Release date",
        "Country of origin",
        "Runtime",
        "Sound mix",
        "Aspect ratio",
        "Budget",
        "Gross US & Canada",
        "Opening weekend US & Canada",
        "Cumulative Worldwide Gross",
    ]

    CURRENCY_DICT = {
        "$": 1,
        "NZ$": 0.5918,
        "RUR": 1.515,
        "CHF": 1.1703,
        "HK$": 0.1294,
        "ISK": 0.007938,
        "€": 1.1045,
        "¥": 0.01,
        "A$": 0.6511,
        "DEM": 1.55,
        "FRF": 0.179,
        "£": 1.56,
        "CA$": 0.7322,
    }

    def __init__(
        self, path_to_the_file, index_size, result_filename=None, movie_file_path=None
    ):
        self.file_path = path_to_the_file
        self.index_size = index_size
        self.result_filename = result_filename
        self.movie_file_path = movie_file_path

        self.imdb_info = None
        self.field_list = None
        self.__movie_index = None
        self.__links_index = None

        self._build_index()

    @staticmethod
    def safe_execute(func):
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                print(e)

        return wrapper

    @property
    def links_index(self):
        return self.__links_index

    @property
    def movie_index(self):
        return self.__movie_index

    @safe_execute
    def get_imdb(self, list_of_movies=None, list_of_fields=None, save_data=False):
        if not list_of_movies:
            list_of_movies = list(self.__links_index.keys())

        if not list_of_fields:
            list_of_fields = self.ALL_FIELDS

        invalid_fields = set(list_of_fields) - set(self.ALL_FIELDS)
        if invalid_fields:
            raise ValueError(f"Invalid fields: {invalid_fields}")

        headers = {
            "User-Agent": self.USERAGENT,
            "Accept": self.ACCEPT,
        }

        list_of_movies_imdb = self.search_index(list_of_movies)

        imdb_info = []

        if save_data:
            file = open(self.result_filename, "w", encoding="utf-8")
            file.write("\t".join(["movieId"] + list_of_fields) + "\n")

        try:
            for idx, imdb_id in enumerate(list_of_movies_imdb):
                url = f"https://www.imdb.com/title/tt{imdb_id}/"
                page = requests.get(url, headers=headers, timeout=10)
                page.raise_for_status()
                soup = BeautifulSoup(page.text, "html.parser")

                movie_fields = []
                for field in list_of_fields:
                    field_value = self._parse_field(soup, field)
                    movie_fields.append(field_value)

                movie_item = [list_of_movies[idx]] + movie_fields
                imdb_info.append(movie_item)

                if save_data:
                    file.write("\t".join(movie_item) + "\n")

            if save_data:
                file.close()

            else:
                self.imdb_info = imdb_info
                self.field_list = ["movieId"] + list_of_fields

        except requests.RequestException as e:
            raise ConnectionError(f"Error in request: {e}")

        return imdb_info

    @safe_execute
    def _build_index(self, movie_flag=False):
        if movie_flag and not self.movie_file_path:
            raise ValueError("The path to movies filewas not entered")

        file_path = self.file_path if not movie_flag else self.movie_file_path

        with open(file_path, "r", encoding="utf-8") as file:
            index = {}
            header = file.readline()

            if len(header.split(",")) != 3:
                raise ValueError("Wrong csv structure!")

            for _ in range(self.index_size):
                pos = file.tell()
                row = file.readline()

                if not row:
                    break

                movie_id = row.split(",")[0]
                index[movie_id] = pos

            if movie_flag:
                self.__movie_index = index
            else:
                self.__links_index = index

        return index

    @safe_execute
    def search_index(self, movie_id_lst, movie_flag=False):
        file_path = self.file_path if not movie_flag else self.movie_file_path
        with open(file_path, "r", encoding="utf-8") as file:
            list_of_second_field = []

            for mvlens_id in movie_id_lst:
                if movie_flag:
                    file.seek(self.__movie_index[mvlens_id])
                    line = file.readline().rstrip("\n")
                    field_list = line.split(",")

                    if len(field_list) != 3:
                        second_field = ",".join(field_list[1:-1])

                    else:
                        second_field = field_list[1]

                else:
                    file.seek(self.__links_index[mvlens_id])
                    line = file.readline().rstrip("\n")
                    second_field = line.split(",")[1]

                list_of_second_field.append(second_field)

        return list_of_second_field

    @safe_execute
    def _parse_field(self, soup, field):
        if field == "Director":
            field = re.compile(r"^Director(s)?$")
        elif field == "Cumulative Worldwide Gross":
            field = "Gross worldwide"

        element = soup.find(["span", "a"], string=field)

        if element:
            item_lst = element.find_next_sibling().find_all(["span", "a"])
            val_lst = [item.text for item in item_lst]
            value = ",".join(val_lst)

        else:
            value = "-"

        return value

    @safe_execute
    def read_imdb_info_file(self):
        with open(self.result_filename, "r", encoding="utf-8") as file:
            data = file.readlines()

        data = list(map(lambda s: s.rstrip("\n").split("\t"), data))
        self.field_list, self.imdb_info = data[0], data[1:]

    @safe_execute
    def _ensure_data_loaded(self):
        if self.result_filename and not self.imdb_info:
            self.read_imdb_info_file()
        elif not self.imdb_info:
            raise ValueError(
                "IMDB data not loaded. Call get_imdb() first or provide result_filename."
            )

    @safe_execute
    def _get_field_index(self, field_name):
        return self.field_list.index(field_name)

    def _require_data(func):
        def wrapper(self, *args, **kwargs):
            if not self.imdb_info:
                self._ensure_data_loaded()
            if not self.movie_index:
                self._build_index(movie_flag=True)
            return func(self, *args, **kwargs)

        return wrapper

    def _parse_money_field(self, money_str, open_gross_flag=False):
        if not money_str or money_str == "-":
            return 0

        numb_idx = re.search(r"\d", money_str).start()
        currency = money_str[:numb_idx].strip()
        if not open_gross_flag:
            val = int(money_str[numb_idx:].split(" ")[0].replace(",", ""))
        else:
            val = int("".join(money_str[numb_idx:].split(",")[:-2]).replace(",", ""))

        val = self.CURRENCY_DICT[currency] * val
        return val

    def _parse_runtime(self, runtime_str):
        if runtime_str == "-":
            return 0

        runtime_formats = runtime_str.split(",")
        if len(runtime_formats) == 2:
            time_min = runtime_formats[1].split(" ")[0][1:]
        else:
            time_min = runtime_str[:-1]

        return int(time_min)

    def _parse_release_date(self, date_string):
        if date_string == "-":
            return None, None

        date_fields = date_string.split(",")
        if len(date_fields) == 1:
            y_m_fields = date_fields[0].split(" ")
            if y_m_fields[0].startswith("1"):
                year = y_m_fields[0]
                month = None
            else:
                year = y_m_fields[1]
                month = y_m_fields[0]

        else:
            year = date_fields[1].split(" ")[1]
            month = date_fields[0].split(" ")[0]
        return month, year

    @safe_execute
    def top_directors(self, n):
        self._ensure_data_loaded()

        directors_idx = self._get_field_index("Director")
        movie_directors_lst = list(map(lambda x: x[directors_idx], self.imdb_info))
        directors_lst = []

        for directors in movie_directors_lst:
            movie_directors = directors.split(",")
            if len(movie_directors) != 1:
                directors_lst.extend(movie_directors)
            else:
                directors_lst.append(movie_directors[0])

        return dict(Counter(directors_lst).most_common(n))

    @safe_execute
    def _get_top_n_by_field(self, field_name, n, parse_function, opening_flag=False):
        movie_id_idx = self._get_field_index("movieId")
        movie_id_list = list(map(lambda x: x[movie_id_idx], self.imdb_info))
        movie_title_lst = self.search_index(movie_id_list, True)

        field_idx = self._get_field_index(field_name)

        if parse_function.__name__ == "_parse_money_field":
            movie_field_lst = [
                parse_function(item[field_idx], opening_flag) for item in self.imdb_info
            ]
        else:
            movie_field_lst = [
                parse_function(item[field_idx]) for item in self.imdb_info
            ]

        movie_dict = dict(zip(movie_title_lst, movie_field_lst))
        return dict(
            sorted(movie_dict.items(), key=lambda item: item[1], reverse=True)[:n]
        )

    @safe_execute
    @_require_data
    def most_expensive(self, n):
        budgets = self._get_top_n_by_field("Budget", n, self._parse_money_field)
        return budgets

    @safe_execute
    @_require_data
    def most_profitable(self, n):
        budgets_dict = self._get_top_n_by_field(
            "Budget", self.index_size, self._parse_money_field
        )
        world_gross_dict = self._get_top_n_by_field(
            "Cumulative Worldwide Gross", self.index_size, self._parse_money_field
        )

        profit_dict = {
            k: world_gross_dict[k] - budgets_dict[k]
            if (world_gross_dict[k] != "-" and budgets_dict[k] != "-")
            else 0
            for k in world_gross_dict
            if k in budgets_dict
        }
        profits = dict(
            sorted(profit_dict.items(), key=lambda item: item[1], reverse=True)[:n]
        )
        return profits

    @safe_execute
    @_require_data
    def longest(self, n):
        runtimes = self._get_top_n_by_field("Runtime", n, self._parse_runtime)
        return runtimes

    @safe_execute
    @_require_data
    def top_cost_per_minute(self, n):
        budgets_dict = self._get_top_n_by_field(
            "Budget", self.index_size, self._parse_money_field
        )
        runtime_dict = self._get_top_n_by_field(
            "Runtime", self.index_size, self._parse_runtime
        )

        costs_dict = {
            k: round(budgets_dict[k] / runtime_dict[k], 2)
            if runtime_dict[k] != 0
            else 0
            for k in runtime_dict
        }
        costs = dict(
            sorted(costs_dict.items(), key=lambda item: item[1], reverse=True)[:n]
        )
        return costs

    @safe_execute
    def date_analysis(self, n):
        self._ensure_data_loaded()

        date_idx = self._get_field_index("Release date")
        month_lst, year_lst = zip(
            *[self._parse_release_date(item[date_idx]) for item in self.imdb_info]
        )
        return dict(Counter(year_lst).most_common(n)), dict(Counter(month_lst))

    @safe_execute
    def top_n_by_any_field_without_parse(self, n, fieldname):
        self._ensure_data_loaded()

        field_idx = self._get_field_index(fieldname)
        field_list = list(map(lambda x: x[field_idx], self.imdb_info))

        return dict(Counter(field_list).most_common(n))

    @_require_data
    def success_of_opening(self, n):
        opening_gross_dict = self._get_top_n_by_field(
            "Opening weekend US & Canada",
            self.index_size,
            self._parse_money_field,
            True,
        )

        full_gross_dict = self._get_top_n_by_field(
            "Gross US & Canada",
            self.index_size,
            self._parse_money_field,
        )

        success_opening_dict = {
            k: round(opening_gross_dict[k] / full_gross_dict[k], 2)
            if full_gross_dict[k] != 0
            else 0
            for k in full_gross_dict
        }

        success_opening = dict(
            sorted(
                success_opening_dict.items(), key=lambda item: item[1], reverse=True
            )[:n]
        )
        return success_opening
