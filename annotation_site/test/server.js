// Local stand-in for the deployed web app (and the page), for browser tests.
const http = require('http'); const fs = require('fs'); const path = require('path');
const { load } = require('./fake_google');
const csv = fs.readFileSync(process.argv[2], 'utf8');
function parse(t){const rows=[];let row=[],f='',q=false;for(let i=0;i<t.length;i++){const c=t[i];if(q){if(c==='"'){if(t[i+1]==='"'){f+='"';i++;}else q=false;}else f+=c;}else if(c==='"')q=true;else if(c===','){row.push(f);f='';}else if(c==='\n'){row.push(f.replace(/\r$/,''));rows.push(row);row=[];f='';}else f+=c;}if(f||row.length){row.push(f);rows.push(row);}return rows;}
const g = load(path.join(__dirname, '../apps_script/Code.gs'), parse(csv).slice(1, 9));
g.ctx.setup();
http.createServer((req, res) => {
  if (req.method === 'POST') { let b = ''; req.on('data', d => b += d); req.on('end', () => {
      res.writeHead(200, { 'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*' });
      res.end(JSON.stringify(g.post(JSON.parse(b)))); }); return; }
  if (req.url.startsWith('/dump')) { res.writeHead(200, {'Content-Type':'application/json'}); res.end(JSON.stringify({status: g.sheets.status.data, words: g.sheets.words.data})); return; }
  res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
  res.end(fs.readFileSync(path.join(__dirname, '../dist/index.html')));
}).listen(8787, () => console.log('listening 8787'));
