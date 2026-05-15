from pathlib import Path

import pytest

from movielens import Ratings


@pytest.fixture
def movies_csv(tmp_path: Path) -> Path:
    path = tmp_path / "movies.csv"
    path.write_text(
        "movieId,title,genres\n"
        "1,Toy Story (1995),Adventure|Animation|Children|Comedy|Fantasy\n"
        "6,Heat (1995),Action|Crime|Thriller\n"
        '50,"Usual Suspects, The (1995)",Crime|Mystery|Thriller\n'
        "296,Pulp Fiction (1994),Comedy|Crime|Drama|Thriller\n"
        '318,"Shawshank Redemption, The (1994)",Crime|Drama\n'
        "356,Forrest Gump (1994),Comedy|Drama|Romance\n",
        encoding="utf-8",
    )
    return path


@pytest.fixture
def ratings_csv(tmp_path: Path) -> Path:
    path = tmp_path / "ratings.csv"
    path.write_text(
        "userId,movieId,rating,timestamp\n"
        "1,1,4.0,964982703\n"
        "2,1,5.0,964982704\n"
        "3,1,3.0,964982705\n"
        "1,296,5.0,964982710\n"
        "2,296,4.0,964982711\n"
        "3,296,4.0,964982712\n"
        "4,296,5.0,964982713\n"
        "1,318,5.0,964982720\n"
        "2,318,5.0,964982721\n"
        "3,318,4.0,964982722\n"
        "1,356,4.0,964982730\n"
        "2,356,5.0,964982731\n"
        "1,50,5.0,964982740\n"
        "2,50,4.0,964982741\n"
        "3,50,5.0,964982742\n"
        "1,6,4.0,964982750\n"
        "2,6,3.0,964982751\n"
        "3,6,2.0,964982752\n",
        encoding="utf-8",
    )
    return path


@pytest.fixture
def ratings(ratings_csv: Path, movies_csv: Path) -> Ratings:
    return Ratings(
        ratings_path=str(ratings_csv),
        movies_path=str(movies_csv),
        limit=None,
    )


def test_load_all_data_joins_movies_and_ratings(ratings: Ratings) -> None:
    first = ratings.data[0]

    assert first["userId"] == 1
    assert first["movieId"] == 1
    assert first["rating"] == 4.0
    assert first["title"] == "Toy Story (1995)"
    assert first["genres"] == [
        "Adventure",
        "Animation",
        "Children",
        "Comedy",
        "Fantasy",
    ]


def test_ratings_limit_is_configurable(
    ratings_csv: Path,
    movies_csv: Path,
) -> None:
    ratings = Ratings(
        ratings_path=str(ratings_csv),
        movies_path=str(movies_csv),
        limit=3,
    )

    assert len(ratings.data) == 3
    assert {row["movieId"] for row in ratings.data} == {1}


def test_average_median_variance() -> None:
    assert Ratings.average([1.0, 2.0, 3.0]) == 2.0
    assert Ratings.median([1.0, 3.0, 2.0]) == 2.0
    assert Ratings.median([1.0, 2.0, 3.0, 4.0]) == 2.5
    assert Ratings.variance([2.0, 4.0]) == 1.0


def test_empty_statistics_raise_value_error() -> None:
    with pytest.raises(ValueError):
        Ratings.average([])

    with pytest.raises(ValueError):
        Ratings.median([])

    with pytest.raises(ValueError):
        Ratings.variance([])


def test_movie_rating_distributions(ratings: Ratings) -> None:
    assert ratings.movies.dist_by_year() == {2000: 18}

    assert ratings.movies.dist_by_rating() == {
        2.0: 1,
        3.0: 2,
        4.0: 7,
        5.0: 8,
    }

    assert ratings.movies.ratings_by_month() == {7: 18}


def test_top_movies_by_number_of_ratings(ratings: Ratings) -> None:
    result = ratings.movies.top_by_num_of_ratings(1)

    assert result == {"Pulp Fiction (1994)": 4}


def test_top_movies_by_average_rating(ratings: Ratings) -> None:
    result = ratings.movies.top_by_ratings(2, metric="average")

    assert result == {
        "Shawshank Redemption, The (1994)": 4.67,
        "Usual Suspects, The (1995)": 4.67,
    }


def test_top_movies_by_median_rating(ratings: Ratings) -> None:
    result = ratings.movies.top_by_ratings(2, metric="median")

    assert result == {
        "Shawshank Redemption, The (1994)": 5.0,
        "Usual Suspects, The (1995)": 5.0,
    }


def test_top_controversial_movies(ratings: Ratings) -> None:
    result = ratings.movies.top_controversial(2)

    assert result == {
        "Heat (1995)": 0.67,
        "Toy Story (1995)": 0.67,
    }


def test_user_metrics(ratings: Ratings) -> None:
    assert ratings.users.dist_by_num_of_ratings() == {
        1: 6,
        2: 6,
        3: 5,
        4: 1,
    }

    assert ratings.users.users_activity() == {
        "low": [4],
        "medium": [3],
        "high": [1, 2],
    }


def test_users_by_average_rating(ratings: Ratings) -> None:
    result = ratings.users.dist_users_by_rating("average")

    assert result == {
        4: 5.0,
        1: 4.5,
        2: 4.33,
        3: 3.6,
    }


def test_top_users_by_controversial(ratings: Ratings) -> None:
    result = ratings.users.top_users_by_controversial(2)

    assert result == {
        3: 1.04,
        2: 0.56,
    }


def test_invalid_metric_raises_value_error(ratings: Ratings) -> None:
    with pytest.raises(ValueError):
        ratings.movies.top_by_ratings(3, metric="mode")

    with pytest.raises(ValueError):
        ratings.users.dist_users_by_rating(metric="mode")


def test_invalid_ratings_header_raises_value_error(
    tmp_path: Path,
    movies_csv: Path,
) -> None:
    path = tmp_path / "ratings.csv"
    path.write_text(
        "userId;movieId;rating;timestamp\n1,1,4.0,964982703\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError):
        Ratings(str(path), str(movies_csv))


def test_missing_ratings_file_raises_file_not_found_error(
    movies_csv: Path,
) -> None:
    with pytest.raises(FileNotFoundError):
        Ratings("not_existing_file.csv", str(movies_csv))
