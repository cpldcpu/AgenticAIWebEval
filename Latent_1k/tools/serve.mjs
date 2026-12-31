// node tools/serve.mjs file.html.br [port] : serves one Brotli release with its header, for local viewing
import http from 'http';import fs from 'fs';const [,,f,port=8125]=process.argv;
http.createServer((q,r)=>{if(q.url!='/'){r.writeHead(404);return r.end()}r.writeHead(200,{'Content-Type':'text/html','Content-Encoding':'br'});r.end(fs.readFileSync(f))}).listen(+port,'127.0.0.1',()=>console.log(`http://localhost:${port}/  (Ctrl+C stops it)`));
