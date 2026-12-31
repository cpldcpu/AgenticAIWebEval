#!/usr/bin/env python3
# Shows intro.html.br, the 1k itself, in your browser (Linux, macOS, Windows with Python). Ctrl+C stops it.
# Browsers unpack Brotli only when a server sends it, so this is a tiny server for this one file, reachable from this PC only.
import http.server, os, webbrowser
b = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "intro.html.br"), "rb").read()
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(s):
        ok = s.path == "/"
        s.send_response(200 if ok else 404)
        if ok:
            s.send_header("Content-Type", "text/html")
            s.send_header("Content-Encoding", "br")
        s.send_header("Content-Length", str(len(b) if ok else 0))
        s.end_headers()
        if ok: s.wfile.write(b)
    def log_message(s, *a): pass
srv = http.server.HTTPServer(("127.0.0.1", 0), H)
u = "http://localhost:%d/" % srv.server_port
print("Serving %d bytes at %s - click the page to start, Ctrl+C stops." % (len(b), u), flush=True)
if not os.environ.get("BR_NOBROWSER"): webbrowser.open(u)
try: srv.serve_forever()
except KeyboardInterrupt: pass
