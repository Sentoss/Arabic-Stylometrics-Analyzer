// A small in-memory stand-in for SpreadsheetApp, LockService and ContentService,
// enough to run Code.gs here: tabs are 2-D arrays, getRange/setValues work on them.
const fs = require('fs');
const vm = require('vm');

function makeSheet(name) {
  const data = [];
  const sheet = {
    name, data,
    getLastRow: () => data.length,
    getDataRange: () => range(1, 1, Math.max(data.length, 1), Math.max(...data.map(r => r.length), 1)),
    getRange: (r, c, nr = 1, nc = 1) => typeof r === 'string' ? column(r) : range(r, c, nr, nc),
    setFrozenRows() {}, setRightToLeft() {},
  };
  // 'A:A' -> a column with a TextFinder (exact-cell match), as in Apps Script
  function column(a1) {
    const c = a1.charCodeAt(0) - 64;
    return { createTextFinder: text => ({ matchEntireCell() { return this; }, findNext() {
      const i = data.findIndex(row => String(row[c - 1]) === text);
      return i < 0 ? null : { getRow: () => i + 1 }; } }) };
  }
  function range(r, c, nr, nc) {
    return {
      getValue() { return this.getValues()[0][0]; },
      getValues() {
        const out = [];
        for (let i = 0; i < nr; i++) {
          const row = data[r - 1 + i] || [];
          out.push(Array.from({ length: nc }, (_, j) => row[c - 1 + j] === undefined ? '' : row[c - 1 + j]));
        }
        return out;
      },
      setValues(v) {
        if (v.length !== nr || v.some(x => x.length !== nc)) throw new Error(`setValues size ${v.length}x${v[0].length} != ${nr}x${nc}`);
        for (let i = 0; i < nr; i++) {
          while (data.length < r + i) data.push([]);
          const row = data[r - 1 + i];
          for (let j = 0; j < nc; j++) row[c - 1 + j] = v[i][j] instanceof Date ? v[i][j] : v[i][j];
        }
      },
    };
  }
  return sheet;
}

function load(codePath, sentencesCsvRows) {
  const sheets = {};
  const ss = {
    getSheetByName: n => sheets[n] || null,
    insertSheet: n => (sheets[n] = makeSheet(n)),
  };
  const src = ss.insertSheet('sentences');
  src.data.push(['id', 'split', 'author', 'genre', 'data'], ...sentencesCsvRows);
  const ctx = {
    SpreadsheetApp: { getActiveSpreadsheet: () => ss },
    CacheService: { getScriptCache: () => { const m = ctx.__cache = ctx.__cache || new Map();
      return { get: k => m.has(k) ? m.get(k) : null, put: (k, v) => m.set(k, v) }; } },
    LockService: { getScriptLock: () => ({ tryLock: () => true, releaseLock() {} }) },
    ContentService: { MimeType: { JSON: 'json' }, createTextOutput: t => ({ setMimeType: () => ({ text: t }) }) },
    Date, JSON, Math, String, Number, Array, Set, Error, console,
  };
  vm.createContext(ctx);
  vm.runInContext(fs.readFileSync(codePath, 'utf8'), ctx);
  const post = body => JSON.parse(ctx.doPost({ postData: { contents: JSON.stringify(body) } }).text);
  return { ctx, sheets, post };
}
module.exports = { load };
