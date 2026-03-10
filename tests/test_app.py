"""Integration tests for the Movie Recommender HTTP server."""

import threading
import urllib.request
import urllib.error
from http.server import HTTPServer

import pytest


@pytest.fixture(scope="module")
def server():
    """Start the HTTP server on a random port in a background thread."""
    from app import MovieRequestHandler

    httpd = HTTPServer(("127.0.0.1", 0), MovieRequestHandler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{port}"
    httpd.shutdown()


def _get(url):
    """Fetch *url* and return (status, body_text)."""
    resp = urllib.request.urlopen(url)
    body = resp.read().decode("utf-8")
    return resp.status, body


def test_home_page(server):
    status, body = _get(server + "/")
    assert status == 200
    assert "<form" in body
    assert 'name="query"' in body
    assert 'name="search_type"' in body
    assert 'value="title"' in body
    assert 'value="director"' in body


def test_about_page(server):
    status, body = _get(server + "/about")
    assert status == 200
    assert "About" in body
    assert "55 movies" in body


def test_search_by_title(server):
    status, body = _get(server + "/recommend?query=Inception&search_type=title")
    assert status == 200
    assert "Inception" in body
    assert "You might also enjoy" in body


def test_search_by_director(server):
    status, body = _get(server + "/recommend?query=Nolan&search_type=director")
    assert status == 200
    assert "Nolan" in body
    # Nolan has multiple movies in the dataset
    assert "Inception" in body or "The Dark Knight" in body


def test_no_results(server):
    status, body = _get(
        server + "/recommend?query=xyznonexistent&search_type=title"
    )
    assert status == 200
    assert "No movies found" in body


def test_empty_query(server):
    status, body = _get(server + "/recommend?query=&search_type=title")
    assert status == 200
    assert "Please enter a search term" in body


def test_404(server):
    with pytest.raises(urllib.error.HTTPError) as exc_info:
        urllib.request.urlopen(server + "/nonexistent")
    assert exc_info.value.code == 404


# ---- i18n integration tests ----


def test_home_page_spanish(server):
    status, body = _get(server + "/?lang=es")
    assert status == 200
    assert "Recomendador de Peliculas" in body
    assert "Inicio" in body
    assert "Buscar" in body
    assert '<html lang="es">' in body


def test_home_page_german(server):
    status, body = _get(server + "/?lang=de")
    assert status == 200
    assert "Filmempfehlung" in body
    assert "Startseite" in body
    assert "Suchen" in body
    assert '<html lang="de">' in body


def test_search_spanish(server):
    status, body = _get(
        server + "/recommend?query=Inception&search_type=title&lang=es"
    )
    assert status == 200
    assert "Inception" in body
    assert "Resultados de Busqueda" in body
    assert "Tambien podria disfrutar" in body


def test_about_spanish(server):
    status, body = _get(server + "/about?lang=es")
    assert status == 200
    assert "Acerca de Recomendador de Peliculas" in body
    assert "55 peliculas" in body


def test_language_switcher_present(server):
    status, body = _get(server + "/")
    assert status == 200
    assert "lang-switcher" in body
    assert "?lang=en" in body
    assert "?lang=es" in body
    assert "?lang=de" in body


def test_invalid_lang_defaults_to_english(server):
    status, body = _get(server + "/?lang=xx")
    assert status == 200
    assert "Movie Recommender" in body
    assert '<html lang="en">' in body


def test_nav_links_preserve_language(server):
    status, body = _get(server + "/?lang=es")
    assert status == 200
    assert '/?lang=es' in body
    assert '/about?lang=es' in body


def test_404_with_language(server):
    try:
        urllib.request.urlopen(server + "/nonexistent?lang=es")
    except urllib.error.HTTPError as e:
        assert e.code == 404
        body = e.read().decode("utf-8")
        assert "Pagina No Encontrada" in body
        assert "Volver a la pagina de inicio" in body
