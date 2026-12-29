# Checks movies.json, so a mistake in a new entry is found early.
from main import movies


def test_every_movie_has_all_its_details():
    for movie in movies:
        assert set(movie) == {"title", "year", "industry", "description", "wikipedia", "poster"}
        assert movie["industry"] in ("Bollywood", "Hollywood")


def test_no_movie_is_listed_twice():
    for detail in ("title", "poster"):
        values = [movie[detail] for movie in movies]
        assert len(values) == len(set(values))
