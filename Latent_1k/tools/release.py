# From Latent_1k:  python tools/release.py 03_overview
# Reads intro.html.br and writes intro.html (the same page plus a "click to start" line) and start.cmd / start.py (viewers for the Brotli file).
import sys,subprocess
d=sys.argv[1].rstrip('/')
page=subprocess.run(['node','-e','process.stdout.write(require("zlib").brotliDecompressSync(require("fs").readFileSync(process.argv[1])))',d+'/intro.html.br'],capture_output=True,check=True).stdout
HINT=b'\n<!-- Not part of the 1k: the line "click to start". Everything above is exactly what intro.html.br unpacks to. -->\n</canvas><div onclick=this.remove() style="all:initial;position:fixed;inset:0;z-index:9;display:flex;align-items:end;justify-content:center;padding-bottom:9vh;font:20px sans-serif;color:#999;cursor:pointer">click to start (with sound)</div>\n'
open(d+'/intro.html','wb').write(page+HINT)
CMD=r'''@echo off
rem Shows intro.html.br, the 1k itself, in your browser. Browsers unpack Brotli only when a server sends it,
rem so this is a tiny server for this one file, reachable from this PC only. Nothing is installed.
set "BR=%~dp0intro.html.br"
if not "%~1"=="" set "BR_NOBROWSER=1"
powershell -NoProfile -ExecutionPolicy Bypass -Command "$b=[IO.File]::ReadAllBytes($env:BR); $l=$null; foreach($p in 8125..8145){ try { $l=New-Object Net.HttpListener; $l.Prefixes.Add('http://localhost:'+$p+'/'); $l.Start(); break } catch { $l=$null } }; if(!$l){ 'No free port found.'; exit 1 }; $u='http://localhost:'+$p+'/'; 'Serving '+$b.Length+' bytes at '+$u; 'Click the page to start. Close this window when you are done.'; if(!$env:BR_NOBROWSER){ Start-Process $u }; while($true){ $c=$l.GetContext(); $r=$c.Response; try { if($c.Request.Url.AbsolutePath -eq '/'){ $r.ContentType='text/html'; $r.AddHeader('Content-Encoding','br'); $r.ContentLength64=$b.Length; $r.OutputStream.Write($b,0,$b.Length) } else { $r.StatusCode=404 }; $r.Close() } catch {} }"
if errorlevel 1 pause
'''
open(d+'/start.cmd','wb').write(CMD.replace('\n','\r\n').encode())
PY='''#!/usr/bin/env python3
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
'''
open(d+'/start.py','wb').write(PY.encode())
print(d,len(page),'byte page, written')
