import pytest

from recommender import (
    MOVIES,
    get_all_directors,
    get_all_genres,
    search_by_director,
    search_by_title,
)


class TestSearchByTitle:
    def test_search_by_title_exact(self):
        result = search_by_title("Inception")
        titles = [m["title"] for m in result["results"]]
        assert "Inception" in titles

    def test_search_by_title_partial(self):
        result = search_by_title("the")
        assert len(result["results"]) > 1

    def test_search_by_title_case_insensitive(self):
        result = search_by_title("inception")
        titles = [m["title"] for m in result["results"]]
        assert "Inception" in titles


class TestSearchByDirector:
    def test_search_by_director(self):
        result = search_by_director("Nolan")
        titles = [m["title"] for m in result["results"]]
        assert "Inception" in titles
        assert "The Dark Knight" in titles
        assert len(result["results"]) >= 5

    def test_search_by_director_case_insensitive(self):
        result = search_by_director("spielberg")
        titles = [m["title"] for m in result["results"]]
        assert "Jurassic Park" in titles
        assert "Schindler's List" in titles
        assert len(result["results"]) >= 5


class TestRecommendations:
    def test_recommendations_share_genres(self):
        result = search_by_title("Inception")
        assert len(result["recommendations"]) > 0
        # Inception is Sci-Fi/Action/Thriller - recommendations should share at least one genre
        inception_genres = set()
        for m in result["results"]:
            if m["title"] == "Inception":
                inception_genres = set(m["genres"])
                break
        for rec in result["recommendations"]:
            shared = set(rec["genres"]) & inception_genres
            assert len(shared) > 0, f"Recommendation '{rec['title']}' shares no genres with Inception"

    def test_recommendations_exclude_search_results(self):
        result = search_by_title("Inception")
        result_titles = {m["title"] for m in result["results"]}
        rec_titles = {m["title"] for m in result["recommendations"]}
        assert result_titles.isdisjoint(rec_titles)

    def test_director_recommendations_exclude_same_director(self):
        result = search_by_director("Nolan")
        matched_directors = {m["director"] for m in result["results"]}
        for rec in result["recommendations"]:
            assert rec["director"] not in matched_directors


class TestEdgeCases:
    def test_empty_query(self):
        result = search_by_title("")
        assert result["results"] == []
        assert result["recommendations"] == []

        result = search_by_director("")
        assert result["results"] == []
        assert result["recommendations"] == []

    def test_no_match(self):
        result = search_by_title("xyznonexistent123")
        assert result["results"] == []
        assert result["recommendations"] == []


class TestMetadata:
    def test_get_all_genres(self):
        genres = get_all_genres()
        assert len(genres) > 0
        assert genres == sorted(genres)

    def test_get_all_directors(self):
        directors = get_all_directors()
        assert len(directors) > 0
        assert directors == sorted(directors)

    def test_movie_count(self):
        assert len(MOVIES) >= 50
