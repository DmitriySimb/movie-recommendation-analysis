from pathlib import Path

import pytest

from movielens import Movies


@pytest.fixture
def movies_csv(tmp_path: Path) -> Path:
    path = tmp_path / "movies.csv"
    path.write_text(
        "movieId,title,genres\n"
        "1,Toy Story (1995),Adventure|Animation|Children|Comedy|Fantasy\n"
        '50,"Usual Suspects, The (1995)",Crime|Mystery|Thriller\n'
        "260,Star Wars: Episode IV - A New Hope (1977),Action|Adventure|Sci-Fi\n"
        "296,Pulp Fiction (1994),Comedy|Crime|Drama|Thriller\n"
        "480,Jurassic Park (1993),Action|Adventure|Sci-Fi|Thriller\n"
        "589,Terminator 2: Judgment Day (1991),Action|Sci-Fi\n",
        encoding="utf-8",
    )
    return path


def test_load_movies_parses_csv_correctly(movies_csv: Path) -> None:
    movies = Movies(str(movies_csv), limit=None)

    assert len(movies.data) == 6
    assert movies.data[0]["movieId"] == 1
    assert movies.data[0]["title"] == "Toy Story (1995)"
    assert movies.data[0]["genres"] == [
        "Adventure",
        "Animation",
        "Children",
        "Comedy",
        "Fantasy",
    ]


def test_load_movies_parses_quoted_title_with_comma(movies_csv: Path) -> None:
    movies = Movies(str(movies_csv), limit=None)

    assert movies.data[1]["title"] == "Usual Suspects, The (1995)"
    assert movies.data[1]["genres"] == ["Crime", "Mystery", "Thriller"]


def test_load_movies_respects_limit(movies_csv: Path) -> None:
    movies = Movies(str(movies_csv), limit=2)

    assert len(movies.data) == 2
    assert [movie["movieId"] for movie in movies.data] == [1, 50]


def test_dist_by_release(movies_csv: Path) -> None:
    result = Movies(str(movies_csv), limit=None).dist_by_release()

    assert result == {
        1995: 2,
        1994: 1,
        1977: 1,
        1993: 1,
        1991: 1,
    }


def test_dist_by_genres(movies_csv: Path) -> None:
    result = Movies(str(movies_csv), limit=None).dist_by_genres()

    assert result["Adventure"] == 3
    assert result["Action"] == 3
    assert result["Sci-Fi"] == 3
    assert result["Crime"] == 2
    assert list(result.values()) == sorted(result.values(), reverse=True)


def test_most_genres(movies_csv: Path) -> None:
    result = Movies(str(movies_csv), limit=None).most_genres(2)

    assert result == {
        "Toy Story (1995)": 5,
        "Jurassic Park (1993)": 4,
    }


def test_genres_by_release_year(movies_csv: Path) -> None:
    result = Movies(str(movies_csv), limit=None).genres_by_release_year()

    assert list(result.keys()) == [1977, 1991, 1993, 1994, 1995]
    assert result[1995]["Adventure"] == 1
    assert result[1995]["Crime"] == 1
    assert result[1994] == {
        "Comedy": 1,
        "Crime": 1,
        "Drama": 1,
        "Thriller": 1,
    }


def test_invalid_header_raises_value_error(tmp_path: Path) -> None:
    path = tmp_path / "movies.csv"
    path.write_text(
        "movieId;title;genres\n1,Toy Story (1995),Adventure\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError):
        Movies(str(path))


def test_missing_file_raises_file_not_found_error() -> None:
    with pytest.raises(FileNotFoundError):
        Movies("not_existing_file.csv")
