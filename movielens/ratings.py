import csv
import os
from typing import Any

from .rating_movies import RatingMovies
from .rating_users import RatingUsers


class Ratings:
    EXPECTED_RATINGS_HEADER = ["userId", "movieId", "rating", "timestamp"]
    EXPECTED_MOVIES_HEADER = ["movieId", "title", "genres"]

    def __init__(
        self,
        ratings_path: str,
        movies_path: str,
        limit: int | None = None,
    ) -> None:
        self.ratings_path = ratings_path
        self.movies_path = movies_path
        self.limit = limit

        self.data = self.load_all_data()

        self.movies = RatingMovies(
            data=self.data,
            average_func=self.average,
            median_func=self.median,
            variance_func=self.variance,
        )

        self.users = RatingUsers(
            data=self.data,
            average_func=self.average,
            median_func=self.median,
            variance_func=self.variance,
        )

    @staticmethod
    def validate_header(header: list[str], expected: list[str]) -> None:
        if header != expected:
            raise ValueError("Invalid file structure")

    def load_movies(self) -> dict[int, dict[str, Any]]:
        if not os.path.isfile(self.movies_path):
            raise FileNotFoundError(f"File not found: {self.movies_path}")

        movies: dict[int, dict[str, Any]] = {}

        with open(self.movies_path, "r", encoding="utf-8", newline="") as file:
            reader = csv.reader(file)
            header = next(reader, None)

            if header is None:
                raise ValueError("Movies file is empty")

            self.validate_header(header, self.EXPECTED_MOVIES_HEADER)

            for row in reader:
                if self.limit is not None and len(movies) >= self.limit:
                    break

                if len(row) != 3:
                    continue

                movie_id_raw, title, genres_raw = row

                if not movie_id_raw.isdigit():
                    continue

                movies[int(movie_id_raw)] = {
                    "title": title,
                    "genres": genres_raw.split("|"),
                }

        return movies

    def load_all_data(self) -> list[dict[str, Any]]:
        if not os.path.isfile(self.ratings_path):
            raise FileNotFoundError(f"File not found: {self.ratings_path}")

        movies = self.load_movies()
        ratings: list[dict[str, Any]] = []

        with open(self.ratings_path, "r", encoding="utf-8", newline="") as file:
            reader = csv.reader(file)
            header = next(reader, None)

            if header is None:
                raise ValueError("Ratings file is empty")

            self.validate_header(header, self.EXPECTED_RATINGS_HEADER)

            for row in reader:
                if self.limit is not None and len(ratings) >= self.limit:
                    break

                if len(row) != 4:
                    continue

                try:
                    user_id = int(row[0])
                    movie_id = int(row[1])
                    rating = float(row[2])
                    timestamp = int(row[3])
                except ValueError:
                    continue

                if not 0.5 <= rating <= 5.0:
                    continue

                movie_info = movies.get(movie_id)

                if movie_info is None:
                    continue

                ratings.append(
                    {
                        "userId": user_id,
                        "movieId": movie_id,
                        "rating": rating,
                        "timestamp": timestamp,
                        "title": movie_info["title"],
                        "genres": movie_info["genres"],
                    }
                )

        return ratings

    @staticmethod
    def average(values: list[float]) -> float:
        if not values:
            raise ValueError("Cannot calculate average for empty values")

        return sum(values) / len(values)

    @staticmethod
    def median(values: list[float]) -> float:
        if not values:
            raise ValueError("Cannot calculate median for empty values")

        sorted_values = sorted(values)
        length = len(sorted_values)
        middle = length // 2

        if length % 2 == 1:
            return sorted_values[middle]

        return (sorted_values[middle - 1] + sorted_values[middle]) / 2

    @staticmethod
    def variance(values: list[float]) -> float:
        if not values:
            raise ValueError("Cannot calculate variance for empty values")

        avg = Ratings.average(values)

        return Ratings.average([(value - avg) ** 2 for value in values])
