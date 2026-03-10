"""Movie Recommender web server.

Uses only the Python standard library (http.server, urllib.parse).
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

import i18n
import recommender
import templates


class MovieRequestHandler(BaseHTTPRequestHandler):
    """Handle GET requests for the Movie Recommender application."""

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        params = parse_qs(parsed.query)
        lang = i18n.get_lang_from_params(params)

        if path == "/":
            self._serve_home(lang)
        elif path == "/about":
            self._serve_about(lang)
        elif path == "/recommend":
            self._serve_recommend(params, lang)
        else:
            self._serve_404(lang)

    # ---- route handlers ----

    def _serve_home(self, lang):
        html = templates.render_home(lang=lang)
        self._send_html(html)

    def _serve_about(self, lang):
        html = templates.render_about(lang=lang)
        self._send_html(html)

    def _serve_recommend(self, params, lang):
        t = i18n.get_translations(lang)
        query = params.get("query", [""])[0].strip()
        search_type = params.get("search_type", ["title"])[0]

        if not query:
            html = templates.render_home(error=t['error_empty_query'], lang=lang)
            self._send_html(html)
            return

        if search_type == "director":
            data = recommender.search_by_director(query)
        else:
            data = recommender.search_by_title(query)

        if not data["results"]:
            html = templates.render_home(
                query=query,
                search_type=search_type,
                error=t['error_no_results'].format(query=query),
                lang=lang,
            )
        else:
            html = templates.render_home(
                query=query,
                search_type=search_type,
                results=data["results"],
                recommendations=data["recommendations"],
                lang=lang,
            )

        self._send_html(html)

    def _serve_404(self, lang):
        t = i18n.get_translations(lang)
        title = t['page_not_found_title']
        link_text = t['page_not_found_link']
        html = templates.render_layout(
            "Not Found",
            f"<h1>{title}</h1>"
            f'<p><a href="/?lang={lang}">{link_text}</a></p>',
            lang=lang,
        )
        self._send_html(html, status=404)

    # ---- helpers ----

    def _send_html(self, html, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(html.encode("utf-8"))

    def log_message(self, format, *args):  # noqa: A002
        # Suppress default stderr logging during normal operation
        pass


if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", 8000), MovieRequestHandler)
    print("Movie Recommender running on http://localhost:8000")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down.")
        server.shutdown()
