/**
 * Iʿrāb annotation site: the Google Sheet side (Apps Script web app).
 *
 * Tabs:
 *   sentences  imported from sentences.csv: id | split | author | genre | data (JSON)
 *   status     one row per sentence (made by setup())
 *   words      one row per word (made by setup()); the annotators' answers,
 *              in the labels of the annotation page
 *
 * One annotator and one reviewer per sentence; no history (rows are overwritten);
 * a complete sentence is not handed to annotators again; a sentence is never
 * handed to two people at once (reservation, RESERVE_MINUTES).
 *
 * Broken sentences: an annotator marks them «متخطّاة»; the reviewer either removes
 * them («محذوفة», never handed out again, left out of the data) or sends them back
 * to the annotators. The reviewer can also remove a completed sentence.
 *
 * Speed (3 Dec 2026): a sentence is read on its own (TextFinder) and cached for
 * 6 hours, instead of reading the whole sentences tab on every request; the page's
 * first request returns the role and the counts too; reading the counts takes no lock.
 */

// ---- set these two before deploying (any long random strings) ----
const ANNOTATOR_KEY = 'CHANGE-ME-annotator';
const REVIEWER_KEY = 'CHANGE-ME-reviewer';
// --------------------------------------------------------------------

const RESERVE_MINUTES = 30;
const STATE = { EMPTY: '', PART: 'ناقصة', DONE: 'مكتملة', REVIEWED: 'مراجَعة', SKIPPED: 'متخطّاة', REMOVED: 'محذوفة' };
const STATUS_HEAD = ['رقم الجملة', 'القسم', 'الحالة', 'كلمات رُوجعت', 'عدد الكلمات', 'أول صف', 'ملاحظات المُعلِّق',
  'ملاحظات المراجع', 'محجوزة حتى', 'رمز الحجز'];
const WORD_HEAD = ['رقم الجملة', 'رقم الكلمة', 'الكلمة', 'الوظيفة', 'الربط', 'بـ', 'فاعل مستتر؟', 'الواو/الفاء',
  'حرف ملتصق', 'ضمير الرفع المتصل', 'الضمير المتصل', 'ما/لا/مَن المتصلة', 'نوع الحرف أو الأداة', 'المعنى',
  'حكم الإعراب', 'وظيفة الجملة', 'رُوجعت'];
// word fields in the page's data, in the order of WORD_HEAD[3:]
const FIELDS = ['f', 'r', 't', 'h', 'conj', 'part', 'subj', 'enc', 'p2', 'pt', 'mn', 'cm', 'cl', 'ok'];
const C = { ID: 0, SPLIT: 1, STATE: 2, CHECKED: 3, N: 4, FIRST: 5, NOTES: 6, RNOTES: 7, UNTIL: 8, TOKEN: 9 };

/** Run once from the editor after importing sentences.csv into a tab named "sentences". */
function setup() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const src = ss.getSheetByName('sentences');
  if (!src) throw new Error('Import sentences.csv into a tab named "sentences" first.');
  const rows = src.getDataRange().getValues().slice(1).filter(r => r[0]);
  const status = ss.getSheetByName('status') || ss.insertSheet('status');
  const words = ss.getSheetByName('words') || ss.insertSheet('words');
  if (status.getLastRow() > 1 || words.getLastRow() > 1) throw new Error('status/words already filled: delete them to start again.');
  const st = [STATUS_HEAD], wd = [WORD_HEAD];
  rows.forEach(r => {
    const d = JSON.parse(r[4]);
    st.push([r[0], r[1], STATE.EMPTY, 0, d.w.length, wd.length + 1, '', '', '', '']);
    d.w.forEach((w, i) => wd.push([r[0], i + 1, w].concat(FIELDS.map(() => ''))));
  });
  status.getRange(1, 1, st.length, STATUS_HEAD.length).setValues(st);
  words.getRange(1, 1, wd.length, WORD_HEAD.length).setValues(wd);
  status.setFrozenRows(1); words.setFrozenRows(1);
  status.setRightToLeft(true); words.setRightToLeft(true);
}

function doPost(e) {
  let req;
  try { req = JSON.parse(e.postData.contents); } catch (err) { return out({ error: 'bad request' }); }
  const role = req.key === REVIEWER_KEY ? 'reviewer' : req.key === ANNOTATOR_KEY ? 'annotator' : null;
  if (!role) return out({ error: 'wrong link' });
  if (req.action === 'stats') return out(stats(role));       // read only: no lock
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(20000)) return out({ error: 'busy, try again' });
  try {
    if (req.action === 'next') return out(next(role, req));
    if (req.action === 'open') return out(open(role, req));
    if (req.action === 'save') return out(save(role, req));
    if (req.action === 'release') return out(release(req));
    return out({ error: 'unknown action' });
  } catch (err) {
    return out({ error: String(err) });
  } finally {
    lock.releaseLock();
  }
}

function doGet() { return out({ ok: true, note: 'iʿrāb annotation web app' }); }

function out(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }

function sheets() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  return { src: ss.getSheetByName('sentences'), status: ss.getSheetByName('status'), words: ss.getSheetByName('words') };
}

function reservedByOther(row, token) {
  const until = row[C.UNTIL] ? new Date(row[C.UNTIL]).getTime() : 0;
  return until > Date.now() && row[C.TOKEN] && row[C.TOKEN] !== token;
}

/** Which sentences a role may work on. */
function eligible(role, row) {
  if (role === 'annotator') return row[C.STATE] === STATE.EMPTY || row[C.STATE] === STATE.PART;
  return row[C.STATE] === STATE.DONE || row[C.STATE] === STATE.SKIPPED;
}

function next(role, req) {
  const sh = sheets();
  const rows = sh.status.getDataRange().getValues();
  const skip = new Set(req.skip || []);
  // annotators: partly done sentences first (someone else finishes them), then new ones
  const passes = role === 'annotator' ? [STATE.PART, STATE.EMPTY] : [null];
  // within each group the sentence is drawn at random (5 Dec 2026: it used to be the
  // first in sheet order, so everyone worked through the same books in the same order)
  for (const want of passes) {
    const free = [];
    for (let i = 1; i < rows.length; i++) {
      const r = rows[i];
      if (skip.has(r[C.ID]) || !eligible(role, r) || reservedByOther(r, req.token)) continue;
      if (want !== null && r[C.STATE] !== want) continue;
      free.push(i);
    }
    if (free.length) {
      const i = free[Math.floor(Math.random() * free.length)];
      reserve(sh.status, i + 1, req.token);
      return payload(sh, rows, i, role);
    }
  }
  return { done: true, stats: countRows(rows, role), role: role };
}

function open(role, req) {
  const sh = sheets();
  const rows = sh.status.getDataRange().getValues();
  const i = rows.findIndex((r, j) => j > 0 && r[C.ID] === req.id);
  if (i < 1) return { error: 'no such sentence' };
  if (role === 'annotator' && !eligible(role, rows[i])) return { error: 'this sentence is already complete' };
  if (reservedByOther(rows[i], req.token)) return { error: 'someone else is working on this sentence' };
  reserve(sh.status, i + 1, req.token);
  return payload(sh, rows, i, role);
}

function reserve(status, rowNo, token) {
  const until = new Date(Date.now() + RESERVE_MINUTES * 60000);
  status.getRange(rowNo, C.UNTIL + 1, 1, 2).setValues([[until, token]]);
}

/** One sentence's JSON: from the cache, else its own row of the sentences tab. */
function sentenceJson(sh, id) {
  // the header of the data column names the data version (e.g. «data 2026-12-03»): a new
  // import with a new version label is picked up at once, without waiting for the cache
  const cache = CacheService.getScriptCache();
  const key = 's:' + String(sh.src.getRange(1, 5).getValue()) + ':' + id;
  const hit = cache.get(key);
  if (hit) return hit;
  const cell = sh.src.getRange('A:A').createTextFinder(String(id)).matchEntireCell(true).findNext();
  if (!cell) throw new Error('sentence not found: ' + id);
  const json = String(sh.src.getRange(cell.getRow(), 5).getValue());
  if (json.length < 95000) cache.put(key, json, 21600);
  return json;
}

function payload(sh, rows, i, role) {
  const r = rows[i];
  const saved = sh.words.getRange(r[C.FIRST], 4, r[C.N], FIELDS.length).getValues();
  const answers = r[C.STATE] === STATE.EMPTY ? null : saved.map(v => {
    const w = {};
    FIELDS.forEach((k, j) => { w[k] = v[j]; });
    w.h = w.h === 'نعم' ? true : w.h === 'لا' ? false : null;
    w.ok = w.ok === '✓';
    w.t = w.t === '' ? '' : String(w.t).match(/^\d+$/) ? String(Number(w.t) - 1) : String(w.t);
    return w;
  });
  return { sentence: JSON.parse(sentenceJson(sh, r[C.ID])), id: r[C.ID], split: r[C.SPLIT], state: r[C.STATE], answers: answers,
           notes: r[C.NOTES], reviewerNotes: r[C.RNOTES], position: i, total: rows.length - 1,
           role: role, stats: countRows(rows, role) };
}

function save(role, req) {
  const sh = sheets();
  const rows = sh.status.getDataRange().getValues();
  const i = rows.findIndex((r, j) => j > 0 && r[C.ID] === req.id);
  if (i < 1) return { error: 'no such sentence' };
  const r = rows[i];
  if (reservedByOther(r, req.token)) return { error: 'someone else is working on this sentence' };
  if (role === 'annotator' && !eligible(role, r)) return { error: 'this sentence is already complete' };
  if (!Array.isArray(req.words) || req.words.length !== r[C.N]) return { error: 'wrong number of words' };
  const vals = req.words.map(w => FIELDS.map(k => {
    if (k === 'h') return w.h === true ? 'نعم' : w.h === false ? 'لا' : '';
    if (k === 'ok') return w.ok ? '✓' : '';
    if (k === 't') return w.t === '' || w.t == null ? '' : String(w.t).match(/^\d+$/) ? Number(w.t) + 1 : String(w.t);
    return w[k] == null || w[k] === 'none' ? '' : String(w[k]);
  }));
  sh.words.getRange(r[C.FIRST], 4, r[C.N], FIELDS.length).setValues(vals);
  const checked = req.words.filter(w => w.ok).length;
  let state;
  if (role === 'reviewer' && req.remove) state = STATE.REMOVED;            // broken: out of the data
  else if (role === 'reviewer' && req.restore) state = checked === r[C.N] ? STATE.DONE : checked ? STATE.PART : STATE.EMPTY;
  else if (role === 'reviewer') state = req.finished ? STATE.REVIEWED : r[C.STATE];
  else if (req.skip) state = STATE.SKIPPED;
  else state = checked === r[C.N] ? STATE.DONE : STATE.PART;
  const row = rows[i].slice();
  row[C.STATE] = state; row[C.CHECKED] = checked;
  if (role === 'reviewer') row[C.RNOTES] = req.notes || ''; else row[C.NOTES] = req.notes || '';
  if (req.release) { row[C.UNTIL] = ''; row[C.TOKEN] = ''; }
  sh.status.getRange(i + 1, 1, 1, row.length).setValues([row]);
  return { ok: true, state: state, checked: checked };
}

function release(req) {
  const sh = sheets();
  const rows = sh.status.getDataRange().getValues();
  const i = rows.findIndex((r, j) => j > 0 && r[C.ID] === req.id);
  if (i > 0 && rows[i][C.TOKEN] === req.token) sh.status.getRange(i + 1, C.UNTIL + 1, 1, 2).setValues([['', '']]);
  return { ok: true };
}

function stats(role) { return countRows(sheets().status.getDataRange().getValues(), role); }

function countRows(rows, role) {
  const c = {};
  rows.slice(1).forEach(r => { const k = r[C.STATE] || 'لم تبدأ'; c[k] = (c[k] || 0) + 1; });
  return { counts: c, total: rows.length - 1, role: role };
}
