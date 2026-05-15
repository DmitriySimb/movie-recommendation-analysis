from pathlib import Path

import pytest

from movielens import Links


@pytest.fixture
def links_csv(tmp_path: Path) -> Path:
    file = tmp_path / "links.csv"

    file.write_text(
        ("movieId,imdbId,tmdbId\n1,0114709,862\n2,0113497,8844\n3,0113228,15602\n"),
        encoding="utf-8",
    )

    return file


@pytest.fixture
def movies_csv(tmp_path: Path) -> Path:
    file = tmp_path / "movies.csv"

    file.write_text(
        (
            "movieId,title,genres\n"
            "1,Toy Story (1995),Adventure|Animation|Children|Comedy|Fantasy\n"
            "2,Jumanji (1995),Adventure|Children|Fantasy\n"
            "3,Grumpier Old Men (1995),Comedy|Romance\n"
        ),
        encoding="utf-8",
    )

    return file


def test_build_links_index(links_csv: Path) -> None:
    links = Links(str(links_csv), index_size=10)

    assert set(links.links_index.keys()) == {"1", "2", "3"}


def test_search_index_returns_imdb_ids(links_csv: Path) -> None:
    links = Links(str(links_csv), index_size=10)

    result = links.search_index(["1", "3"])

    assert result == ["0114709", "0113228"]


def test_build_movie_index(
    links_csv: Path,
    movies_csv: Path,
) -> None:
    links = Links(
        str(links_csv),
        index_size=10,
        movie_file_path=str(movies_csv),
    )

    links._build_index(movie_flag=True)

    assert set(links.movie_index.keys()) == {"1", "2", "3"}


def test_search_movie_index_returns_titles(
    links_csv: Path,
    movies_csv: Path,
) -> None:
    links = Links(
        str(links_csv),
        index_size=10,
        movie_file_path=str(movies_csv),
    )

    links._build_index(movie_flag=True)

    result = links.search_index(["1", "2"], movie_flag=True)

    assert result == [
        "Toy Story (1995)",
        "Jumanji (1995)",
    ]


def test_parse_runtime() -> None:
    links = Links.__new__(Links)

    assert links._parse_runtime("1h 22m,(82 min)") == 82
    assert links._parse_runtime("-") == 0


def test_parse_release_date() -> None:
    links = Links.__new__(Links)

    month, year = links._parse_release_date("October 14, 1994")

    assert month == "October"
    assert year == "1994"


def test_parse_release_date_with_only_year() -> None:
    links = Links.__new__(Links)

    month, year = links._parse_release_date("1995")

    assert month is None
    assert year == "1995"


def test_parse_money_field() -> None:
    links = Links.__new__(Links)

    result = links._parse_money_field("$1,000")

    assert result == 1000


def test_parse_empty_money_field() -> None:
    links = Links.__new__(Links)

    assert links._parse_money_field("-") == 0


def test_invalid_csv_structure_raises_value_error(tmp_path: Path) -> None:
    file = tmp_path / "broken.csv"

    file.write_text(
        ("wrong,header\n1,0114709\n"),
        encoding="utf-8",
    )

    links = Links(str(file), index_size=10)

    result = links.links_index

    assert result is None


def test_missing_movie_file_returns_none(
    links_csv: Path,
) -> None:
    links = Links(
        str(links_csv),
        index_size=10,
        movie_file_path="missing.csv",
    )

    result = links._build_index(movie_flag=True)

    assert result is None


def test_top_directors() -> None:
    links = Links.__new__(Links)

    links.imdb_info = [
        ["1", "Christopher Nolan"],
        ["2", "Christopher Nolan"],
        ["3", "Steven Spielberg"],
    ]

    links.field_list = ["movieId", "Director"]

    result = links.top_directors(2)

    assert result == {
        "Christopher Nolan": 2,
        "Steven Spielberg": 1,
    }


def test_get_field_index() -> None:
    links = Links.__new__(Links)

    links.field_list = ["movieId", "Director", "Budget"]

    assert links._get_field_index("Budget") == 2
