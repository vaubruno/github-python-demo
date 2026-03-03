"""Movie Recommender web server.

Uses only the Python standard library (http.server, urllib.parse).
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

import recommender
import templates


class MovieRequestHandler(BaseHTTPRequestHandler):
    """Handle GET requests for the Movie Recommender application."""

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        params = parse_qs(parsed.query)

        if path == "/":
            self._serve_home()
        elif path == "/about":
            self._serve_about()
        elif path == "/recommend":
            self._serve_recommend(params)
        else:
            self._serve_404()

    # ---- route handlers ----

    def _serve_home(self):
        html = templates.render_home()
        self._send_html(html)

    def _serve_about(self):
        html = templates.render_about()
        self._send_html(html)

    def _serve_recommend(self, params):
        query = params.get("query", [""])[0].strip()
        search_type = params.get("search_type", ["title"])[0]

        if not query:
            html = templates.render_home(error="Please enter a search term.")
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
                error=f"No movies found matching '{query}'.",
            )
        else:
            html = templates.render_home(
                query=query,
                search_type=search_type,
                results=data["results"],
                recommendations=data["recommendations"],
            )

        self._send_html(html)

    def _serve_404(self):
        html = templates.render_layout(
            "Not Found",
            "<h1>404 - Page Not Found</h1>"
            '<p><a href="/">Return to the home page</a></p>',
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
