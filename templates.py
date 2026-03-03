"""HTML rendering module for the Movie Recommender web application.

Uses Python f-strings to produce styled HTML. All user-provided text
is escaped with html.escape() to prevent XSS.
"""

import html


def _escape(text):
    """Escape text for safe HTML rendering."""
    if text is None:
        return ""
    return html.escape(str(text))


def _movie_card(movie, compact=False):
    """Render a single movie card as an HTML string.

    Parameters
    ----------
    movie : dict
        A movie dict with keys: title, director, year, genres, rating,
        description.
    compact : bool
        If True, render a smaller card suitable for the recommendations
        section.
    """
    title = _escape(movie.get("title", ""))
    director = _escape(movie.get("director", ""))
    year = _escape(str(movie.get("year", "")))
    rating = movie.get("rating", 0)
    description = _escape(movie.get("description", ""))
    genres = movie.get("genres", [])

    genre_badges = " ".join(
        f'<span class="genre-badge">{_escape(g)}</span>' for g in genres
    )

    star_display = f'<span class="rating">&#9733; {rating}/10</span>'

    if compact:
        return (
            f'<div class="movie-card compact">'
            f'<h4 class="movie-title">{title} <span class="movie-year">({year})</span></h4>'
            f'<p class="movie-director">Directed by {director}</p>'
            f'<div class="genre-list">{genre_badges}</div>'
            f'{star_display}'
            f'</div>'
        )

    return (
        f'<div class="movie-card">'
        f'<h3 class="movie-title">{title} <span class="movie-year">({year})</span></h3>'
        f'<p class="movie-director">Directed by {director}</p>'
        f'<div class="genre-list">{genre_badges}</div>'
        f'{star_display}'
        f'<p class="movie-desc">{description}</p>'
        f'</div>'
    )


def render_layout(title, content):
    """Wrap *content* in a full HTML page with navigation, CSS, and footer.

    Parameters
    ----------
    title : str
        The page <title>.
    content : str
        Raw HTML to place inside the <main> element.
    """
    safe_title = _escape(title)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{safe_title} - Movie Recommender</title>
<style>
*, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto,
                 Oxygen, Ubuntu, Cantarell, 'Helvetica Neue', sans-serif;
    background: #0f0f23;
    color: #e0e0e0;
    min-height: 100vh;
    display: flex;
    flex-direction: column;
}}
a {{ color: #e94560; text-decoration: none; }}
a:hover {{ text-decoration: underline; }}
nav {{
    background: #1a1a2e;
    padding: 1rem 2rem;
    display: flex;
    align-items: center;
    gap: 2rem;
    border-bottom: 2px solid #e94560;
}}
nav .brand {{
    font-size: 1.3rem;
    font-weight: bold;
    color: #e94560;
}}
nav .nav-links a {{
    color: #e0e0e0;
    margin-right: 1.5rem;
    font-size: 0.95rem;
}}
nav .nav-links a:hover {{ color: #e94560; }}
main {{
    flex: 1;
    max-width: 960px;
    width: 100%;
    margin: 2rem auto;
    padding: 0 1rem;
}}
footer {{
    text-align: center;
    padding: 1.5rem;
    font-size: 0.85rem;
    color: #666;
    border-top: 1px solid #1a1a2e;
}}
.movie-card {{
    background: #16213e;
    border-radius: 8px;
    padding: 1.25rem;
    margin-bottom: 1rem;
    border-left: 4px solid #e94560;
}}
.movie-card.compact {{
    padding: 1rem;
    border-left-color: goldenrod;
}}
.movie-title {{
    color: #fff;
    margin-bottom: 0.3rem;
}}
.movie-year {{
    color: #888;
    font-weight: normal;
    font-size: 0.9em;
}}
.movie-director {{
    color: #aaa;
    margin-bottom: 0.5rem;
    font-size: 0.95rem;
}}
.genre-list {{
    display: flex;
    flex-wrap: wrap;
    gap: 0.4rem;
    margin-bottom: 0.5rem;
}}
.genre-badge {{
    background: #0f3460;
    color: #e0e0e0;
    padding: 0.2rem 0.6rem;
    border-radius: 12px;
    font-size: 0.8rem;
}}
.rating {{
    color: goldenrod;
    font-weight: bold;
    font-size: 0.95rem;
}}
.movie-desc {{
    margin-top: 0.5rem;
    color: #bbb;
    font-size: 0.92rem;
    line-height: 1.5;
}}
.search-form {{
    background: #16213e;
    padding: 1.5rem;
    border-radius: 8px;
    margin-bottom: 2rem;
}}
.search-form input[type="text"] {{
    width: 100%;
    padding: 0.75rem;
    border: 1px solid #333;
    border-radius: 4px;
    background: #0f0f23;
    color: #e0e0e0;
    font-size: 1rem;
    margin-bottom: 0.75rem;
}}
.search-form input[type="text"]::placeholder {{ color: #666; }}
.radio-group {{
    display: flex;
    gap: 1.5rem;
    margin-bottom: 1rem;
}}
.radio-group label {{
    cursor: pointer;
    color: #ccc;
}}
.search-form button {{
    background: #e94560;
    color: #fff;
    border: none;
    padding: 0.75rem 2rem;
    border-radius: 4px;
    font-size: 1rem;
    cursor: pointer;
}}
.search-form button:hover {{ background: #c73a52; }}
.error-msg {{
    background: #2a1a1a;
    border-left: 4px solid #e94560;
    padding: 1rem;
    margin-bottom: 1.5rem;
    border-radius: 4px;
    color: #e0e0e0;
}}
.section-heading {{
    color: goldenrod;
    margin: 2rem 0 1rem 0;
    font-size: 1.3rem;
}}
.welcome {{
    text-align: center;
    padding: 2rem 0;
    color: #888;
    font-size: 1.1rem;
}}
</style>
</head>
<body>
<nav>
    <span class="brand">&#127902; Movie Recommender</span>
    <div class="nav-links">
        <a href="/">Home</a>
        <a href="/about">About</a>
    </div>
</nav>
<main>
{content}
</main>
<footer>Movie Recommender &copy; 2024</footer>
</body>
</html>"""


def render_home(query=None, search_type=None, results=None,
                recommendations=None, error=None):
    """Render the home page with an optional search form and results.

    Parameters
    ----------
    query : str or None
        The current search query (displayed back in the input).
    search_type : str or None
        ``'title'`` or ``'director'``.
    results : list or None
        List of movie dicts matching the search.
    recommendations : list or None
        List of recommended movie dicts.
    error : str or None
        An error/info message to display.
    """
    if search_type is None:
        search_type = "title"

    safe_query = _escape(query) if query else ""
    title_checked = "checked" if search_type != "director" else ""
    director_checked = "checked" if search_type == "director" else ""

    parts = []

    parts.append('<h1 style="text-align:center; margin-bottom:1.5rem;">&#127916; Movie Recommender</h1>')

    # Search form
    parts.append(
        f'<form class="search-form" action="/recommend" method="get">'
        f'<input type="text" name="query" placeholder="Enter a movie title or director name..." value="{safe_query}">'
        f'<div class="radio-group">'
        f'<label><input type="radio" name="search_type" value="title" {title_checked}> Movie Title</label>'
        f'<label><input type="radio" name="search_type" value="director" {director_checked}> Director Name</label>'
        f'</div>'
        f'<button type="submit">Search</button>'
        f'</form>'
    )

    if error:
        parts.append(f'<div class="error-msg">{_escape(error)}</div>')

    if results:
        parts.append(f'<h2 class="section-heading">Search Results ({len(results)})</h2>')
        for movie in results:
            parts.append(_movie_card(movie))

    if recommendations:
        parts.append('<h2 class="section-heading">You might also enjoy</h2>')
        for movie in recommendations:
            parts.append(_movie_card(movie, compact=True))

    if not query and not error:
        parts.append(
            '<p class="welcome">Search for a movie by title or find films '
            'by your favorite director.</p>'
        )

    content = "\n".join(parts)
    return render_layout("Home", content)


def render_about():
    """Render the About page."""
    content = """
<h1 style="margin-bottom:1rem;">About Movie Recommender</h1>
<div class="movie-card">
<h3 class="movie-title">What is this?</h3>
<p class="movie-desc">
Movie Recommender is a lightweight web application that helps you discover
films you might enjoy. Search by movie title to find matching movies and
get recommendations for similar films, or search by director name to explore
a director's filmography along with suggestions from other filmmakers who
work in similar genres.
</p>
</div>
<div class="movie-card">
<h3 class="movie-title">How do recommendations work?</h3>
<p class="movie-desc">
Recommendations are generated by analyzing the genres of your search results.
Movies that share the most genres with your results are ranked highest.
For director searches, recommendations come from other directors who work in
similar genres, so you always discover something new.
</p>
</div>
<div class="movie-card">
<h3 class="movie-title">The dataset</h3>
<p class="movie-desc">
The application includes a curated, built-in dataset of 55 movies spanning
multiple genres, decades, and acclaimed directors. No external API calls or
database connections are needed -- everything runs locally using only the
Python standard library.
</p>
</div>
"""
    return render_layout("About", content)
