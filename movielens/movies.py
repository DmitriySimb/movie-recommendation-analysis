import csv
import os
import re
from collections import Counter, defaultdict
from typing import Any


class Movies:
    EXPECTED_HEADER = ["movieId", "title", "genres"]
    YEAR_PATTERN = re.compile(r"\((\d{4})\)\s*$")

    def __init__(self, path_to_the_file: str, limit: int | None = None) -> None:
        self.path = path_to_the_file
        self.limit = limit
        self.data = self.load_movies()

    def validate_movies_header(self, header: list[str]) -> None:
        if header != self.EXPECTED_HEADER:
            raise ValueError("Invalid movies file structure")

    def load_movies(self) -> list[dict[str, Any]]:
        if not os.path.isfile(self.path):
            raise FileNotFoundError(f"File not found: {self.path}")

        movies: list[dict[str, Any]] = []

        with open(self.path, "r", encoding="utf-8", newline="") as file:
            reader = csv.reader(file)
            header = next(reader, None)

            if header is None:
                raise ValueError("Movies file is empty")

            self.validate_movies_header(header)

            for row in reader:
                if self.limit is not None and len(movies) >= self.limit:
                    break

                if len(row) != 3:
                    continue

                movie_id, title, genres = row

                if not movie_id.isdigit():
                    continue

                movies.append(
                    {
                        "movieId": int(movie_id),
                        "title": title,
                        "genres": [genre for genre in genres.split("|") if genre],
                    }
                )

        return movies

    def _extract_year(self, title: str) -> int | None:
        match = self.YEAR_PATTERN.search(title)

        if match is None:
            return None

        return int(match.group(1))

    def dist_by_release(self) -> dict[int, int]:
        years = [
            year
            for movie in self.data
            if (year := self._extract_year(movie["title"])) is not None
        ]

        return dict(Counter(years).most_common())

    def dist_by_genres(self) -> dict[str, int]:
        genres = [genre for movie in self.data for genre in movie["genres"]]

        return dict(Counter(genres).most_common())

    def most_genres(self, n: int) -> dict[str, int]:
        movies = sorted(
            ((movie["title"], len(movie["genres"])) for movie in self.data),
            key=lambda item: (-item[1], item[0]),
        )

        return dict(movies[:n])

    def genres_by_release_year(self) -> dict[int, dict[str, int]]:
        genres_by_year: dict[int, list[str]] = defaultdict(list)

        for movie in self.data:
            year = self._extract_year(movie["title"])

            if year is not None:
                genres_by_year[year].extend(movie["genres"])

        return {
            year: dict(Counter(genres).most_common())
            for year, genres in sorted(genres_by_year.items())
        }
