#!/usr/bin/env python3
"""Kleiner statischer Server für die Vorschau: liefert nur ../site aus, mit noindex- und Sicherheits-Headern."""
import http.server, functools, os
SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "site")
class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("X-Robots-Tag", "noindex, nofollow")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()
    def list_directory(self, path):
        self.send_error(404); return None
    def send_error(self, code, message=None, explain=None):
        if code == 404:
            body = open(os.path.join(SITE, "404.html"), "rb").read()
            self.send_response(404); self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body); return
        super().send_error(code, message, explain)
    def do_POST(self):
        self.send_error(405)
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer(("127.0.0.1", 8766), functools.partial(H, directory=SITE)).serve_forever()
