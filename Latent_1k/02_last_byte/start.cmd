@echo off
rem Shows intro.html.br, the 1k itself, in your browser. Browsers unpack Brotli only when a server sends it,
rem so this is a tiny server for this one file, reachable from this PC only. Nothing is installed.
set "BR=%~dp0intro.html.br"
if not "%~1"=="" set "BR_NOBROWSER=1"
powershell -NoProfile -ExecutionPolicy Bypass -Command "$b=[IO.File]::ReadAllBytes($env:BR); $l=$null; foreach($p in 8125..8145){ try { $l=New-Object Net.HttpListener; $l.Prefixes.Add('http://localhost:'+$p+'/'); $l.Start(); break } catch { $l=$null } }; if(!$l){ 'No free port found.'; exit 1 }; $u='http://localhost:'+$p+'/'; 'Serving '+$b.Length+' bytes at '+$u; 'Click the page to start. Close this window when you are done.'; if(!$env:BR_NOBROWSER){ Start-Process $u }; while($true){ $c=$l.GetContext(); $r=$c.Response; try { if($c.Request.Url.AbsolutePath -eq '/'){ $r.ContentType='text/html'; $r.AddHeader('Content-Encoding','br'); $r.ContentLength64=$b.Length; $r.OutputStream.Write($b,0,$b.Length) } else { $r.StatusCode=404 }; $r.Close() } catch {} }"
if errorlevel 1 pause
