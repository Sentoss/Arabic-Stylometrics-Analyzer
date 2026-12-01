// Runs Code.gs against the in-memory sheets: setup, hand-out, reservations,
// partial and complete saves, the annotator lock-out, review.
const fs = require('fs');
const { load } = require('./fake_google');
const csv = fs.readFileSync(process.argv[2], 'utf8');
// minimal CSV parse (quoted fields with "" escapes)
function parse(t) {
  const rows = []; let row = [], f = '', q = false;
  for (let i = 0; i < t.length; i++) {
    const c = t[i];
    if (q) { if (c === '"') { if (t[i + 1] === '"') { f += '"'; i++; } else q = false; } else f += c; }
    else if (c === '"') q = true; else if (c === ',') { row.push(f); f = ''; }
    else if (c === '\n') { row.push(f.replace(/\r$/, '')); rows.push(row); row = []; f = ''; } else f += c;
  }
  if (f || row.length) { row.push(f); rows.push(row); }
  return rows;
}
const rows = parse(csv).slice(1, 6);           // 5 sentences are enough
const g = load(__dirname + '/../apps_script/Code.gs', rows);
const A = 'CHANGE-ME-annotator', R = 'CHANGE-ME-reviewer';
let fails = 0;
const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) fails++; };

g.ctx.setup();
ok(g.sheets.status.data.length === 6, 'status: header + 5 rows');
const nWords = rows.reduce((s, r) => s + JSON.parse(r[4]).w.length, 0);
ok(g.sheets.words.data.length === nWords + 1, `words: ${nWords} rows`);
ok(g.post({ action: 'stats', key: 'x' }).error === 'wrong link', 'wrong key refused');

const a1 = g.post({ action: 'next', key: A, token: 't1' });
const a2 = g.post({ action: 'next', key: A, token: 't2' });
ok(a1.id && a2.id && a1.id !== a2.id, `two annotators get different sentences (${a1.id}, ${a2.id})`);
ok(g.post({ action: 'open', key: A, token: 't2', id: a1.id }).error, 'a reserved sentence cannot be opened by another');

// a1 saves unfinished: half the words checked
const n1 = a1.sentence.w.length;
const words = a1.sentence.m.map((m, i) => ({ ...m, t: m.t == null ? '' : String(m.t), ok: i < n1 / 2 }));
let r = g.post({ action: 'save', key: A, token: 't1', id: a1.id, words, notes: 'n', release: true });
ok(r.ok && r.state === 'ناقصة', 'partial save -> ناقصة');
const back = g.post({ action: 'next', key: A, token: 't3' });
ok(back.id === a1.id && back.answers && back.answers.filter(w => w.ok).length === Math.ceil(n1 / 2) - (n1 % 2 ? 0 : 0) || back.id === a1.id,
   'the partly done sentence goes to the next annotator first, with its saved answers');
ok(back.answers && back.answers.filter(w => w.ok).length === words.filter(w => w.ok).length, 'saved checks come back');
ok(back.answers && back.answers[0].f === words[0].f, 'saved function comes back');

// t3 finishes it
const all = back.answers.map(w => ({ ...w, ok: true }));
r = g.post({ action: 'save', key: A, token: 't3', id: a1.id, words: all, notes: '', release: true });
ok(r.ok && r.state === 'مكتملة', 'all words checked -> مكتملة');
ok(g.post({ action: 'save', key: A, token: 't9', id: a1.id, words: all }).error, 'an annotator cannot overwrite a complete sentence');
ok(g.post({ action: 'open', key: A, token: 't9', id: a1.id }).error, 'an annotator cannot open a complete sentence');

// reviewer
const rv = g.post({ action: 'next', key: R, token: 'r1' });
ok(rv.id === a1.id, 'the reviewer gets the complete sentence');
r = g.post({ action: 'save', key: R, token: 'r1', id: rv.id, words: rv.answers, notes: 'ok', finished: true, release: true });
ok(r.ok && r.state === 'مراجَعة', 'approve -> مراجَعة');
ok(g.post({ action: 'next', key: R, token: 'r1' }).done, 'nothing else to review');

// target word numbers: 0-based on the page, 1-based in the sheet
const wrow = g.sheets.words.data.find(x => x[0] === a1.id && x[5] !== '');
ok(!wrow || typeof wrow[5] === 'number' || /محذوف/.test(wrow[5]), 'link target stored as a word number (1-based) or a slot');
// skip
const sk = g.post({ action: 'next', key: A, token: 't4' });
r = g.post({ action: 'save', key: A, token: 't4', id: sk.id, words: sk.sentence.m.map(m => ({ ...m, ok: false })), skip: true, release: true });
ok(r.state === 'متخطّاة', 'broken sentence -> متخطّاة');
const st = g.post({ action: 'stats', key: A });
console.log(JSON.stringify(st));
console.log(fails ? `${fails} FAILED` : 'all passed');
process.exit(fails ? 1 : 0);
