// Mirror the release bytes into the standalone development page for deterministic captures.
import fs from 'node:fs';
const path=name=>new URL(name,import.meta.url);
let raw=fs.readFileSync(path('intro.html'));
let dev=fs.readFileSync(path('dev.html'),'utf8').replace(/^window.release=.*\n/m,'');
fs.writeFileSync(path('dev.html'),dev.replace('<script>\n','<script>\nwindow.release=['+raw.join(',')+'];\n'));
