import json
import os


_DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
_MOVIES_PATH = os.path.join(_DATA_DIR, "movies.json")

with open(_MOVIES_PATH, "r") as _f:
    MOVIES = json.load(_f)


def _get_genre_score(movie_genres, reference_genres):
    """Return the number of shared genres between two genre sets."""
    return len(set(movie_genres) & reference_genres)


def _recommend(results, exclude_titles=None):
    """Return up to 5 recommended movies sharing genres with the results.

    Movies are scored by the number of shared genres with the combined
    genre set of all *results*, sorted descending.  Movies whose titles
    appear in *exclude_titles* are omitted.
    """
    if not results:
        return []

    if exclude_titles is None:
        exclude_titles = set()

    # Collect all genres from the result set
    reference_genres = set()
    for movie in results:
        reference_genres.update(movie["genres"])

    scored = []
    for movie in MOVIES:
        if movie["title"] in exclude_titles:
            continue
        score = _get_genre_score(movie["genres"], reference_genres)
        if score > 0:
            scored.append((score, movie))

    # Sort by score descending, then by title for determinism
    scored.sort(key=lambda item: (-item[0], item[1]["title"]))
    return [movie for _, movie in scored[:5]]


def search_by_title(query):
    """Search movies by title (case-insensitive substring match).

    Returns a dict with 'results' (matched movies) and
    'recommendations' (up to 5 similar movies based on shared genres).
    """
    if not query:
        return {"results": [], "recommendations": []}

    query_lower = query.lower()
    results = [m for m in MOVIES if query_lower in m["title"].lower()]

    exclude_titles = {m["title"] for m in results}
    recommendations = _recommend(results, exclude_titles)

    return {"results": results, "recommendations": recommendations}


def search_by_director(query):
    """Search movies by director (case-insensitive substring match).

    Returns a dict with 'results' (all movies by matching directors) and
    'recommendations' (up to 5 movies in similar genres by OTHER directors).
    """
    if not query:
        return {"results": [], "recommendations": []}

    query_lower = query.lower()
    results = [m for m in MOVIES if query_lower in m["director"].lower()]

    exclude_titles = {m["title"] for m in results}
    # For director search, also exclude movies by the same directors
    matched_directors = {m["director"].lower() for m in results}
    filtered_movies_backup = MOVIES[:]

    # Build recommendations excluding all movies by the matched directors
    reference_genres = set()
    for movie in results:
        reference_genres.update(movie["genres"])

    scored = []
    for movie in MOVIES:
        if movie["director"].lower() in matched_directors:
            continue
        score = _get_genre_score(movie["genres"], reference_genres)
        if score > 0:
            scored.append((score, movie))

    scored.sort(key=lambda item: (-item[0], item[1]["title"]))
    recommendations = [movie for _, movie in scored[:5]]

    return {"results": results, "recommendations": recommendations}


def get_all_genres():
    """Return a sorted list of all unique genres across all movies."""
    genres = set()
    for movie in MOVIES:
        genres.update(movie["genres"])
    return sorted(genres)


def get_all_directors():
    """Return a sorted list of all unique directors."""
    directors = {movie["director"] for movie in MOVIES}
    return sorted(directors)
