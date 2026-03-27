#!/usr/bin/env python3
"""Simple HTTP server to host the Pac-Man game without Flask."""
import http.server
import socketserver
import os

PORT = 8000
os.chdir(os.path.dirname(os.path.abspath(__file__)))

Handler = http.server.SimpleHTTPRequestHandler

with socketserver.TCPServer(("", PORT), Handler) as httpd:
    print(f"Serving at http://localhost:{PORT}")
    print(f"Play Pac-Man at http://localhost:{PORT}/templates/pacman.html")
    httpd.serve_forever()
