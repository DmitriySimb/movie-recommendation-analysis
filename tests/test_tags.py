from pathlib import Path

from movielens import Tags


def test_read_tags_data(tmp_path: Path) -> None:
    path = tmp_path / "tags.csv"
    path.write_text(
        "userId,movieId,tag,timestamp\n"
        "1,10,funny,100\n"
        "2,10,funny,101\n"
        "3,20,very long tag,102\n",
        encoding="utf-8",
    )

    tags = Tags(str(path), data_size=3)

    assert tags.tag_data == [
        {"user_id": "1", "movie_id": "10", "tag": "funny", "timestamp": "100"},
        {"user_id": "2", "movie_id": "10", "tag": "funny", "timestamp": "101"},
        {"user_id": "3", "movie_id": "20", "tag": "very long tag", "timestamp": "102"},
    ]


def test_most_words(tmp_path: Path) -> None:
    path = tmp_path / "tags.csv"
    path.write_text(
        "userId,movieId,tag,timestamp\n"
        "1,10,short,100\n"
        "2,20,very long tag,101\n"
        "3,30,the longest tag here,102\n",
        encoding="utf-8",
    )

    tags = Tags(str(path), data_size=3)

    assert tags.most_words(2) == {
        "the longest tag here": 4,
        "very long tag": 3,
    }


def test_longest(tmp_path: Path) -> None:
    path = tmp_path / "tags.csv"
    path.write_text(
        "userId,movieId,tag,timestamp\n"
        "1,10,short,100\n"
        "2,20,medium tag,101\n"
        "3,30,the longest tag,102\n",
        encoding="utf-8",
    )

    tags = Tags(str(path), data_size=3)

    assert tags.longest(2) == [
        "the longest tag",
        "medium tag",
    ]


def test_most_words_and_longest(tmp_path: Path) -> None:
    path = tmp_path / "tags.csv"
    path.write_text(
        "userId,movieId,tag,timestamp\n"
        "1,10,short,100\n"
        "2,20,very long tag,101\n"
        "3,30,the longest tag here,102\n",
        encoding="utf-8",
    )

    tags = Tags(str(path), data_size=3)

    assert tags.most_words_and_longest(2) == [
        "the longest tag here",
        "very long tag",
    ] or tags.most_words_and_longest(2) == [
        "very long tag",
        "the longest tag here",
    ]


def test_most_popular(tmp_path: Path) -> None:
    path = tmp_path / "tags.csv"
    path.write_text(
        "userId,movieId,tag,timestamp\n"
        "1,10,funny,100\n"
        "2,10,funny,101\n"
        "3,20,funny,102\n"
        "4,20,dark,103\n",
        encoding="utf-8",
    )

    tags = Tags(str(path), data_size=4)

    assert tags.most_popular(2) == {
        "funny": 3,
        "dark": 1,
    }


def test_tags_with(tmp_path: Path) -> None:
    path = tmp_path / "tags.csv"
    path.write_text(
        "userId,movieId,tag,timestamp\n"
        "1,10,space movie,100\n"
        "2,20,space opera,101\n"
        "3,30,romantic comedy,102\n",
        encoding="utf-8",
    )

    tags = Tags(str(path), data_size=3)

    assert tags.tags_with("space") == [
        "space movie",
        "space opera",
    ]


def test_most_active_users(tmp_path: Path) -> None:
    path = tmp_path / "tags.csv"
    path.write_text(
        "userId,movieId,tag,timestamp\n1,10,funny,100\n1,20,dark,101\n2,30,space,102\n",
        encoding="utf-8",
    )

    tags = Tags(str(path), data_size=3)

    assert tags.most_active_users(2) == {
        "1": 2,
        "2": 1,
    }


def test_jaccard_users_by_movies(tmp_path: Path) -> None:
    path = tmp_path / "tags.csv"
    path.write_text(
        "userId,movieId,tag,timestamp\n"
        "1,10,funny,100\n"
        "1,20,dark,101\n"
        "2,20,space,102\n"
        "2,30,classic,103\n",
        encoding="utf-8",
    )

    tags = Tags(str(path), data_size=4)

    assert tags.jaccard_users_by_movies("1", "2") == 1 / 3


def test_jaccard_users_by_movies_returns_zero_for_missing_user(tmp_path: Path) -> None:
    path = tmp_path / "tags.csv"
    path.write_text(
        "userId,movieId,tag,timestamp\n1,10,funny,100\n",
        encoding="utf-8",
    )

    tags = Tags(str(path), data_size=1)

    assert tags.jaccard_users_by_movies("1", "999") == 0


def test_max_jaccard_pair(tmp_path: Path) -> None:
    path = tmp_path / "tags.csv"
    path.write_text(
        "userId,movieId,tag,timestamp\n"
        "1,10,a,100\n"
        "1,20,b,101\n"
        "2,10,c,102\n"
        "2,20,d,103\n"
        "3,30,e,104\n",
        encoding="utf-8",
    )

    tags = Tags(str(path), data_size=5)

    assert tags.max_jaccard_pair() == ("1", "2", 1.0)


def test_data_size_limits_rows(tmp_path: Path) -> None:
    path = tmp_path / "tags.csv"
    path.write_text(
        "userId,movieId,tag,timestamp\n1,10,a,100\n2,20,b,101\n3,30,c,102\n",
        encoding="utf-8",
    )

    tags = Tags(str(path), data_size=2)

    assert len(tags.tag_data) == 2
