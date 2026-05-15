from collections import Counter
from datetime import datetime
from typing import Any, Callable


class RatingMovies:
    def __init__(
        self,
        data: list[dict[str, Any]],
        average_func: Callable[[list[float]], float],
        median_func: Callable[[list[float]], float],
        variance_func: Callable[[list[float]], float],
    ) -> None:
        self.data = data
        self.average = average_func
        self.median = median_func
        self.variance = variance_func

    def dist_by_year(self) -> dict[int, int]:
        ratings_by_year = Counter(
            datetime.fromtimestamp(row["timestamp"]).year for row in self.data
        )

        return dict(sorted(ratings_by_year.items()))

    def dist_by_rating(self) -> dict[float, int]:
        ratings_distribution = Counter(row["rating"] for row in self.data)

        return dict(sorted(ratings_distribution.items()))

    def top_by_num_of_ratings(self, n: int) -> dict[str, int]:
        counts = Counter(row["title"] for row in self.data)

        return dict(counts.most_common(n))

    def top_by_ratings(self, n: int, metric: str = "average") -> dict[str, float]:
        metric_func = self._get_metric_function(metric)
        movie_ratings = self._group_ratings_by_movie()

        result = {
            title: round(metric_func(ratings), 2)
            for title, ratings in movie_ratings.items()
        }

        return dict(
            sorted(
                result.items(),
                key=lambda item: (-item[1], item[0]),
            )[:n]
        )

    def top_controversial(self, n: int) -> dict[str, float]:
        movie_ratings = self._group_ratings_by_movie()

        result = {
            title: round(self.variance(ratings), 2)
            for title, ratings in movie_ratings.items()
        }

        return dict(
            sorted(
                result.items(),
                key=lambda item: (-item[1], item[0]),
            )[:n]
        )

    def ratings_by_month(self) -> dict[int, int]:
        by_month = Counter(
            datetime.fromtimestamp(row["timestamp"]).month for row in self.data
        )

        return dict(sorted(by_month.items()))

    def _group_ratings_by_movie(self) -> dict[str, list[float]]:
        movie_ratings: dict[str, list[float]] = {}

        for row in self.data:
            title = row["title"]

            if title not in movie_ratings:
                movie_ratings[title] = []

            movie_ratings[title].append(row["rating"])

        return movie_ratings

    def _get_metric_function(self, metric: str) -> Callable[[list[float]], float]:
        metrics = {
            "average": self.average,
            "median": self.median,
        }

        if metric not in metrics:
            raise ValueError("Metric must be 'average' or 'median'")

        return metrics[metric]
