"""HTML rendering module for the Movie Recommender web application.

Uses Python f-strings to produce styled HTML. All user-provided text
is escaped with html.escape() to prevent XSS.
"""

import html

import i18n


def _escape(text):
    """Escape text for safe HTML rendering."""
    if text is None:
        return ""
    return html.escape(str(text))


def _movie_card(movie, compact=False, lang='en'):
    """Render a single movie card as an HTML string.

    Parameters
    ----------
    movie : dict
        A movie dict with keys: title, director, year, genres, rating,
        description.
    compact : bool
        If True, render a smaller card suitable for the recommendations
        section.
    lang : str
        Language code for translations.
    """
    t = i18n.get_translations(lang)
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

    directed_by_text = t['directed_by'].format(director=director)

    if compact:
        return (
            f'<div class="movie-card compact">'
            f'<h4 class="movie-title">{title} <span class="movie-year">({year})</span></h4>'
            f'<p class="movie-director">{directed_by_text}</p>'
            f'<div class="genre-list">{genre_badges}</div>'
            f'{star_display}'
            f'</div>'
        )

    return (
        f'<div class="movie-card">'
        f'<h3 class="movie-title">{title} <span class="movie-year">({year})</span></h3>'
        f'<p class="movie-director">{directed_by_text}</p>'
        f'<div class="genre-list">{genre_badges}</div>'
        f'{star_display}'
        f'<p class="movie-desc">{description}</p>'
        f'</div>'
    )


def render_layout(title, content, lang='en'):
    """Wrap *content* in a full HTML page with navigation, CSS, and footer.

    Parameters
    ----------
    title : str
        The page <title>.
    content : str
        Raw HTML to place inside the <main> element.
    lang : str
        Language code for translations.
    """
    t = i18n.get_translations(lang)
    safe_title = _escape(title)
    brand = _escape(t['site_title'])
    nav_home = _escape(t['nav_home'])
    nav_about = _escape(t['nav_about'])
    footer = t['footer_text']

    lang_switcher_parts = []
    for code, name in i18n.SUPPORTED_LANGUAGES.items():
        label = code.upper()
        lang_switcher_parts.append(
            f'<a href="?lang={code}" class="lang-link">{label}</a>'
        )
    lang_switcher = ' | '.join(lang_switcher_parts)

    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{safe_title} - {brand}</title>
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
nav .lang-switcher {{
    margin-left: auto;
    font-size: 0.85rem;
}}
nav .lang-switcher a {{
    color: #e0e0e0;
}}
nav .lang-switcher a:hover {{ color: #e94560; }}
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
    <span class="brand">&#127902; {brand}</span>
    <div class="nav-links">
        <a href="/?lang={lang}">{nav_home}</a>
        <a href="/about?lang={lang}">{nav_about}</a>
    </div>
    <div class="lang-switcher">{lang_switcher}</div>
</nav>
<main>
{content}
</main>
<footer>{footer}</footer>
</body>
</html>"""


def render_home(query=None, search_type=None, results=None,
                recommendations=None, error=None, lang='en'):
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
    lang : str
        Language code for translations.
    """
    t = i18n.get_translations(lang)

    if search_type is None:
        search_type = "title"

    safe_query = _escape(query) if query else ""
    title_checked = "checked" if search_type != "director" else ""
    director_checked = "checked" if search_type == "director" else ""

    site_title = _escape(t['site_title'])
    placeholder = _escape(t['search_placeholder'])
    type_title = _escape(t['search_type_title'])
    type_director = _escape(t['search_type_director'])
    search_button = _escape(t['search_button'])

    parts = []

    parts.append(f'<h1 style="text-align:center; margin-bottom:1.5rem;">&#127916; {site_title}</h1>')

    # Search form -- include hidden lang field so language persists through search
    parts.append(
        f'<form class="search-form" action="/recommend" method="get">'
        f'<input type="hidden" name="lang" value="{lang}">'
        f'<input type="text" name="query" placeholder="{placeholder}" value="{safe_query}">'
        f'<div class="radio-group">'
        f'<label><input type="radio" name="search_type" value="title" {title_checked}> {type_title}</label>'
        f'<label><input type="radio" name="search_type" value="director" {director_checked}> {type_director}</label>'
        f'</div>'
        f'<button type="submit">{search_button}</button>'
        f'</form>'
    )

    if error:
        parts.append(f'<div class="error-msg">{_escape(error)}</div>')

    if results:
        heading = _escape(t['search_results'].format(count=len(results)))
        parts.append(f'<h2 class="section-heading">{heading}</h2>')
        for movie in results:
            parts.append(_movie_card(movie, lang=lang))

    if recommendations:
        rec_heading = _escape(t['recommendations_heading'])
        parts.append(f'<h2 class="section-heading">{rec_heading}</h2>')
        for movie in recommendations:
            parts.append(_movie_card(movie, compact=True, lang=lang))

    if not query and not error:
        welcome = _escape(t['welcome_message'])
        parts.append(
            f'<p class="welcome">{welcome}</p>'
        )

    content = "\n".join(parts)
    return render_layout(t['nav_home'], content, lang=lang)


def render_about(lang='en'):
    """Render the About page."""
    t = i18n.get_translations(lang)
    about_title = _escape(t['about_title'])
    what_title = _escape(t['about_what_title'])
    what_desc = _escape(t['about_what_desc'])
    how_title = _escape(t['about_how_title'])
    how_desc = _escape(t['about_how_desc'])
    dataset_title = _escape(t['about_dataset_title'])
    dataset_desc = _escape(t['about_dataset_desc'])

    content = f"""
<h1 style="margin-bottom:1rem;">{about_title}</h1>
<div class="movie-card">
<h3 class="movie-title">{what_title}</h3>
<p class="movie-desc">
{what_desc}
</p>
</div>
<div class="movie-card">
<h3 class="movie-title">{how_title}</h3>
<p class="movie-desc">
{how_desc}
</p>
</div>
<div class="movie-card">
<h3 class="movie-title">{dataset_title}</h3>
<p class="movie-desc">
{dataset_desc}
</p>
</div>
"""
    return render_layout(t['nav_about'], content, lang=lang)
