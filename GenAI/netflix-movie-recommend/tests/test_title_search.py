# Checks that typing a movie's name finds the right movie.
# Run all the tests with:  uv run pytest
import pytest

from main import find_by_title, movies, simplify


def titles(found):
    return [movie["title"] for movie in found]


def test_simplify_removes_capitals_and_symbols():
    assert simplify("Chak De! India") == "chak de india"
    assert simplify("Kapoor & Sons") == "kapoor and sons"


def test_every_full_name_finds_only_that_movie():
    for movie in movies:
        assert titles(find_by_title(movie["title"].upper())) == [movie["title"]]


# Each line is one test: what you type, and the movies it should find
@pytest.mark.parametrize("typed, expected", [
    ("munna bhai", ["Munna Bhai M.B.B.S.", "Lage Raho Munna Bhai"]),   # part of a name
    ("bhag milka bhag", ["Bhaag Milkha Bhaag"]),                       # spelling mistakes
    ("sholey", ["Sholay"]),
    ("kapoor and sons", ["Kapoor & Sons"]),                            # "and" instead of "&"
])
def test_part_of_a_name_and_spelling_mistakes(typed, expected):
    assert titles(find_by_title(typed)) == expected


@pytest.mark.parametrize("mood", [
    "lost in space",
    "a love story that makes me cry",
    "a queen who goes to war",        # has the word "queen", but it is not the movie Queen
])
def test_a_mood_is_not_a_movie_name(mood):
    assert find_by_title(mood) == []
