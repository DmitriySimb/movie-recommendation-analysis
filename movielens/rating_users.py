from typing import Any, Callable


class RatingUsers:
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

    def dist_by_num_of_ratings(self) -> dict[int, int]:
        user_ratings = self._group_ratings_by_user()

        result = {user_id: len(ratings) for user_id, ratings in user_ratings.items()}

        return dict(
            sorted(
                result.items(),
                key=lambda item: (-item[1], item[0]),
            )
        )

    def dist_users_by_rating(self, metric: str = "average") -> dict[int, float]:
        metric_func = self._get_metric_function(metric)
        user_ratings = self._group_ratings_by_user()

        result = {
            user_id: round(metric_func(ratings), 2)
            for user_id, ratings in user_ratings.items()
        }

        return dict(
            sorted(
                result.items(),
                key=lambda item: (-item[1], item[0]),
            )
        )

    def top_users_by_controversial(self, n: int) -> dict[int, float]:
        user_ratings = self._group_ratings_by_user()

        result = {
            user_id: round(self.variance(ratings), 2)
            for user_id, ratings in user_ratings.items()
        }

        return dict(
            sorted(
                result.items(),
                key=lambda item: (-item[1], item[0]),
            )[:n]
        )

    def users_activity(self) -> dict[str, list[int]]:
        activity = {
            "low": [],
            "medium": [],
            "high": [],
        }

        user_ratings = self._group_ratings_by_user()

        for user_id, ratings in user_ratings.items():
            count = len(ratings)

            if count <= 2:
                activity["low"].append(user_id)
            elif count <= 5:
                activity["medium"].append(user_id)
            else:
                activity["high"].append(user_id)

        for group in activity:
            activity[group].sort()

        return activity

    def _group_ratings_by_user(self) -> dict[int, list[float]]:
        user_ratings: dict[int, list[float]] = {}

        for row in self.data:
            user_id = row["userId"]

            if user_id not in user_ratings:
                user_ratings[user_id] = []

            user_ratings[user_id].append(row["rating"])

        return user_ratings

    def _get_metric_function(self, metric: str) -> Callable[[list[float]], float]:
        metrics = {
            "average": self.average,
            "median": self.median,
        }

        if metric not in metrics:
            raise ValueError("Metric must be 'average' or 'median'")

        return metrics[metric]
