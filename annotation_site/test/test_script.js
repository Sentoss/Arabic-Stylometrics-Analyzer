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
const back = g.post({ action: 'open', key: A, token: 't3', id: a1.id });   // drawn at random, so opened by id
ok(back.id === a1.id && back.state === 'ناقصة', 'a partly done sentence can be handed to another annotator');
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
// the reviewer decides on the broken sentence: send it back, then (marked again) remove it
let rb = g.post({ action: 'next', key: R, token: 'r2' });
ok(rb.id === sk.id && rb.state === 'متخطّاة', 'the reviewer is handed the broken sentence');
ok(rb.role === 'reviewer' && rb.stats && rb.stats.total === 5, 'the hand-out brings the role and the counts');
r = g.post({ action: 'save', key: R, token: 'r2', id: rb.id, words: rb.answers, restore: true, release: true });
ok(r.state === '', 'not broken -> back to the annotators (no words checked)');
const again = g.post({ action: 'next', key: A, token: 't5', skip: [] });
ok(g.sheets.status.data.some(x => x[0] === sk.id && x[2] === ''), 'restored sentence is open to annotators again');
r = g.post({ action: 'save', key: A, token: 't5', id: sk.id, words: sk.sentence.m.map(m => ({ ...m, ok: false })), skip: true, release: true });
if (again.id !== sk.id) g.post({ action: 'release', key: A, token: 't5', id: again.id });
rb = g.post({ action: 'next', key: R, token: 'r3' });
r = g.post({ action: 'save', key: R, token: 'r3', id: rb.id, words: rb.answers, remove: true, release: true });
ok(r.state === 'محذوفة', 'confirmed broken -> محذوفة');
ok(g.post({ action: 'open', key: A, token: 't6', id: sk.id }).error, 'a removed sentence is not handed to annotators');
let handed = 0; for (let k = 0; k < 6; k++) { const x = g.post({ action: 'next', key: A, token: 'u' + k }); if (x.id === sk.id) handed++; }
ok(handed === 0, 'a removed sentence never comes back in next');
ok(g.ctx.__cache && g.ctx.__cache.size > 0, 'sentences are cached');
// a re-import with a new version label in the header bypasses the old cache entries
const first = [...g.ctx.__cache.keys()][0];
g.sheets.sentences.data[0][4] = 'data v2';
const fresh = g.post({ action: 'open', key: R, token: 'v9', id: a1.id });   // the others are reserved by now
ok([...g.ctx.__cache.keys()].some(k => k.startsWith('s:data v2:')) && first.startsWith('s:data:'), 'a new data version is read afresh');
if (fresh.id) g.post({ action: 'release', key: R, token: 'v9', id: fresh.id });
const st = g.post({ action: 'stats', key: A });
console.log(JSON.stringify(st));

// partly done sentences are not handed out first (user, 5 Dec 2026)
{
  let partFirst = 0;
  for (let k = 0; k < 40; k++) {
    const g3 = load(__dirname + '/../apps_script/Code.gs', rows);
    g3.ctx.setup();
    const x = g3.post({ action: 'next', key: A, token: 'p' + k });
    g3.post({ action: 'save', key: A, token: 'p' + k, id: x.id, words: x.sentence.m.map((m, i) => ({ ...m, ok: i === 0 })), release: true });
    if (g3.post({ action: 'next', key: A, token: 'q' + k }).id === x.id) partFirst++;
  }
  ok(partFirst < 25, `a partly done sentence is not preferred (${partFirst}/40 times drawn next; chance ≈ 8)`);
}

// random hand-out: fresh sheets, first sentence drawn by 40 annotators should vary
{
  const seen = new Set();
  for (let k = 0; k < 40; k++) {
    const g2 = load(__dirname + '/../apps_script/Code.gs', rows);
    g2.ctx.setup();
    seen.add(g2.post({ action: 'next', key: A, token: 'x' + k }).id);
  }
  ok(seen.size >= 3, `sentences are handed out in random order (${seen.size} different first sentences)`);
}
console.log(fails ? `${fails} FAILED` : 'all passed');
process.exit(fails ? 1 : 0);
