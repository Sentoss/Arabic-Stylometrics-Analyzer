"use strict";
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => "&#" + c.charCodeAt(0) + ";");
const num = n => Number(n).toLocaleString("en");
const view = $("#view"), dlg = $("#dlg");
let state = {books: [], worker: {}, waiting: 0}, about = null, staged = [], uploads = null;
const picked = {};                                 // the equation of each screen: {tree, found, error}
const choice = k => picked[k] ||= {tree: blank()};
const last = {};                                   // the last result of each screen stays until a new one

// ---------------------------------------------------------------- what was slow or broke, for «تقرير عن مشكلة»
// kept in this page only, and without titles or text: the kind of action, the screen, how long
const slow = [], broke = [];
const SCREEN = {library: "مكتبتي", describe: "وصف الأسلوب", compare: "مقارنة", search: "بحث", who: "من الكاتب؟", review: "راجع عيّنة", settings: "الإعدادات", about: "عن البرنامج"};
function late(kind, ms) {
  slow.push({ms, line: `${new Date().toTimeString().slice(0, 8)} | ${SCREEN[route()]} | ${kind} | ${num(Math.round(ms))} مللي ثانية | في المكتبة ${state.books.length}، ينتظر الإضافة ${staged.length} | ${state.worker.running ? "التحليل يعمل" : "التحليل متوقف"}`, at: slow.length});
  if (slow.length > 400) slow.splice(0, slow.length, ...slow.sort((a, b) => b.ms - a.ms).slice(0, 200));
}
const DOES = {keydown: "كتابة", input: "كتابة", click: "ضغطة", pointerup: "ضغطة", change: "اختيار"};
try {
  const kinds = PerformanceObserver.supportedEntryTypes || [];
  if (kinds.includes("event")) new PerformanceObserver(l => { const seen = new Set(); for (const e of l.getEntries()) { const k = DOES[e.name], at = Math.round(e.startTime / 50); if (k && !seen.has(k + at)) { seen.add(k + at); late("تأخر بعد " + k, e.duration); } } }).observe({type: "event", durationThreshold: 104});
  if (kinds.includes("longtask")) new PerformanceObserver(l => { for (const e of l.getEntries()) if (e.duration > 300) late("توقف الصفحة", e.duration); }).observe({type: "longtask"});
} catch { }
addEventListener("error", e => broke.push(`${new Date().toTimeString().slice(0, 8)} | ${e.error?.name || "Error"} | ${String(e.filename || "").split("/").pop()}:${e.lineno}`));
addEventListener("unhandledrejection", e => broke.push(`${new Date().toTimeString().slice(0, 8)} | ${e.reason?.name || "Error"} | ${(String(e.reason?.stack || "").match(/app\.js:\d+/) || [""])[0]}`));

async function api(name, body, raw) {
  const t = performance.now(), done = r => { const ms = performance.now() - t; if (ms > 1000) late(`طلب ${name.split("?")[0]}${raw ? ` (${(body.size / 2 ** 20).toFixed(1)} ميغابايت)` : ""}`, ms); if (!r?.ok && name.split("?")[0] !== "state") broke.push(`${new Date().toTimeString().slice(0, 8)} | طلب ${name.split("?")[0]} | ${r?.status || "انقطع"}`); };
  let r;
  try {
    r = await fetch("/api/" + name, body === undefined ? {} : {method: "POST", body: raw ? body : JSON.stringify(body), headers: raw || {}});
    done(r);
  } catch { done(); throw new Error("انقطع الاتصال بالبرنامج. لعله أُغلق. افتحه من أيقونته مرة أخرى."); }
  const j = await r.json();
  if (!r.ok) throw new Error(j.error || "حدث خطأ.");
  return j;
}
const plural = (n, one, two, few, many) => n === 1 ? one : n === 2 ? two : num(n) + " " + (n % 100 >= 3 && n % 100 <= 10 ? few : n % 100 >= 11 ? many : one);
const nBooks = n => plural(n, "كتاب واحد", "كتابان", "كتب", "كتابًا").replace("كتاب واحد", n === 1 ? "كتاب واحد" : "كتاب");
const ofBooks = n => n === 2 ? "كتابين" : nBooks(n);           // «حذف كتابين»
const lam = t => (/^\d/.test(t) ? "لـ" : "ل") + t;           // «لكاتب واحد»، «لـ5 كتّاب»
const say = m => { dlg.innerHTML = `<h3>تنبيه</h3><p>${esc(m)}</p><div class="row"><button class="btn" value="ok">حسنًا</button></div>`; $("button", dlg).onclick = () => dlg.close(); dlg.open || dlg.showModal(); };
const attempt = f => async (...a) => { try { return await f(...a); } catch (e) { say(e.message); } };
function ask(title, text, yes, danger) {
  return new Promise(ok => {
    dlg.innerHTML = `<h3>${esc(title)}</h3><p>${esc(text)}</p><div class="row"><button class="btn ${danger ? "danger" : ""}" id="y">${esc(yes)}</button><button class="btn quiet" id="n">إلغاء</button></div>`;
    let v = false; $("#y").onclick = () => { v = true; dlg.close(); }; $("#n").onclick = () => dlg.close();
    dlg.onclose = () => { dlg.onclose = null; ok(v); }; dlg.showModal();
  });
}

// The page redraws its parts after every choice. Whoever works by keyboard or screen reader must not be
// thrown back to the top: when the control in use is redrawn, its copy gets the focus.
const like = (a, b) => a.tagName === b.tagName && a.id === b.id && a.name === b.name && (a.type !== "radio" || a.value === b.value) && JSON.stringify(a.dataset) === JSON.stringify(b.dataset);
let held = null;
document.addEventListener("focusin", e => {
  const x = e.target, root = x.closest("dialog, main"); if (!root) { held = null; return; }
  held = {x, root, n: $$(x.tagName, root).filter(y => like(x, y)).indexOf(x), pick: $$(".pick", root).indexOf(x.closest(".pick"))};
});
document.addEventListener("pointerdown", () => { held = null; });
new MutationObserver(() => {
  if (!held || held.x.isConnected || document.activeElement !== document.body || held.root === dlg && !dlg.open) return;
  const {x, root, n, pick} = held, to = $$(x.tagName, root).filter(y => like(x, y) && !y.disabled)[n] || $$(".pick", root)[pick]?.querySelector("input");
  if (to) { const at = x.selectionStart; to.focus({preventScroll: true}); if (at != null && to.setSelectionRange && /text|search/.test(to.type)) to.setSelectionRange(at, at); } else held = null;
}).observe(document.body, {childList: true, subtree: true});
const tell = t => { $("#told").textContent = ""; setTimeout(() => $("#told").textContent = t, 50); };      // for screen readers only

// ---------------------------------------------------------------- the running analysis
let seen = 0;
function took(s) {                                        // «4 دقائق و20 ثانية»، «ساعة و5 دقائق»
  const S = n => plural(n, "ثانية واحدة", "ثانيتين", "ثوانٍ", "ثانية"), M = n => plural(n, "دقيقة", "دقيقتين", "دقائق", "دقيقة"), H = n => plural(n, "ساعة", "ساعتين", "ساعات", "ساعة");
  s = Math.max(1, Math.round(s)); const m = Math.floor(s / 60), h = Math.floor(m / 60);
  return h ? H(h) + (m % 60 ? " و" + M(m % 60) : "") : m ? M(m) + (m < 10 && s % 60 ? " و" + S(s % 60) : "") : S(s);
}
function drawWork() {
  const w = state.worker, box = $("#work");
  const f = !w.running && !state.waiting && !w.error && w.finished && w.finished.seconds !== seen ? w.finished : null;
  box.hidden = !(w.running || state.waiting || w.error || f || w.reading);
  if (box.hidden) return;
  if (w.reading && !w.running) { box.innerHTML = `<div><span role="status">يقرأ البرنامج ملفات الكتب من جديد: ${num(w.reading[0])} من ${num(w.reading[1])}، ثم يحلّلها.</span><progress max="${w.reading[1]}" value="${w.reading[0]}"></progress></div>`; return; }
  if (f) {
    box.innerHTML = `<div><span>اكتمل التحليل: ${num(f.words)} كلمة في ${took(f.seconds)} (${num(Math.round(f.words / f.seconds))} كلمة في الثانية).</span></div><button class="btn quiet small">إخفاء</button>`;
    $("button", box).onclick = () => { seen = f.seconds; drawWork(); };
    return;
  }
  const left = state.books.reduce((n, b) => n + b.words * (1 - ready(b) / b.passages), 0);
  const min = w.words_per_second ? Math.ceil(left / w.words_per_second / 60) : 0;
  const b = state.books.find(x => x.id === w.book);
  const alone = w.running && !w.loading && w.alone ? `يحلّل مقطعًا واحدًا في كل مرة لا مقطعين، وهو أبطأ، ${w.alone}.` : "";
  let t = w.stopping ? (w.loading ? "يتوقف البرنامج…" : "يتوقف التحليل بعد إكمال المقطع الحالي. ما اكتمل محفوظ.") : w.error ? "توقف التحليل بسبب خطأ: " + w.error
    : w.loading ? "يستعد البرنامج للتحليل…"
    : w.running ? `يحلّل ${b ? "«" + b.title + "»" : "النصوص"}${` منذ ${took(w.elapsed)}`}${min ? `، والباقي نحو ${took(min * 60)}` : ""}. يمكنك أن تغلق هذه الصفحة ويستمر التحليل.`
    : "التحليل متوقف. ما اكتمل منه محفوظ.";
  const total = state.books.reduce((n, b) => n + b.passages, 0);
  box.innerHTML = `<div><span role="status">${esc(t)}</span>${alone && !w.stopping ? `<br><small>${esc(alone)}</small>` : ""}<progress max="${total}" value="${total - state.waiting}"></progress></div>
    <button class="btn quiet small" ${w.stopping ? "disabled" : ""}>${w.stopping ? "يتوقف…" : w.running ? "أوقف التحليل" : "تابع التحليل"}</button>`;
  $("button", box).onclick = attempt(async () => {
    const run = !w.running;
    if (!run) { w.stopping = true; drawWork(); }               // seen at once; the passage in hand is finished first
    await api("work", {run}); setTimeout(refresh, 300);
  });
}
let stamp = "";                                      // of the list of books that this page holds
async function refresh() {
  let s; try { s = await api("state?have=" + stamp); } catch { return; }
  const anew = !!s.books;
  if (anew) { state = s; stamp = s.stamp; }
  else { for (const b of state.books) if (s.moving[b.id]) Object.assign(b, s.moving[b.id]); state = {...s, books: state.books}; }
  drawWork();
  if (!anew) { $$("#books [data-p]").forEach(c => { const m = s.moving[c.dataset.p], b = m && state.books.find(b => b.id == c.dataset.p); if (b) c.innerHTML = share(b) + note(b); }); return; }
  { await loadSets(); if (route() === "library" && !dlg.open) { drawBooks(); drawGroups(); } $$(".pick").forEach(p => p.redraw()); if (route() === "who") whoList(); }
}
setInterval(refresh, 2500);
const ready = b => b.done - (b.again || 0);                  // passages that wait for nothing
const share = b => ready(b) === b.passages ? "اكتمل" : `${b.again ? "يُعاد: " : ""}${Math.floor(100 * ready(b) / b.passages)}٪`;

// ---------------------------------------------------------------- long lists: fifty at a time
const PER = 50;
const pages = n => Math.max(1, Math.ceil(n / PER));
function pager(n, at, what) {                           // «الصفحة 2 من 6»; nothing for a list that fits
  const k = pages(n); if (k < 2) return "";
  const near = [...new Set([0, at - 1, at, at + 1, k - 1])].filter(i => i >= 0 && i < k);
  return `<nav class="pages" aria-label="صفحات ${what}"><button class="btn quiet small" data-go="${at - 1}" ${at ? "" : "disabled"}>السابقة</button>${near.map((i, j) => (j && i - near[j - 1] > 1 ? "<span>…</span>" : "") + `<button class="btn ${i === at ? "" : "quiet"} small" data-go="${i}" aria-label="الصفحة ${i + 1}" ${i === at ? 'aria-current="page"' : ""}>${num(i + 1)}</button>`).join("")}<button class="btn quiet small" data-go="${at + 1}" ${at < k - 1 ? "" : "disabled"}>التالية</button><small>${num(at * PER + 1)}–${num(Math.min(n, (at + 1) * PER))} من ${num(n)}</small></nav>`;
}
function turn(box, go) {
  $$("[data-go]", box).forEach(b => b.onclick = () => { const i = +b.dataset.go; go(i); (box.querySelector(".pages")?.previousElementSibling || box).scrollIntoView({block: "start"}); $(`.pages [data-go="${i}"][aria-current]`, box)?.focus({preventScroll: true}); tell(`الصفحة ${i + 1}`); });
}

// ---------------------------------------------------------------- library
function library() {
  view.innerHTML = `<h2>مكتبتي</h2><div class="drop" id="drop"></div><div id="staged"></div><div id="tabs"></div><div id="books"></div><div id="groups"></div>`;
  drawDrop(); drawStaged(); drawBooks(); drawGroups();
}
function drawDrop() {
  const d = $("#drop"); if (!d) return;
  d.classList.toggle("empty", !state.books.length && !staged.length);
  d.innerHTML = uploads?.reading ? `<p>يقرأ المكتبة…</p><progress></progress>` : uploads ? `<p>${uploads.books ? "يضيف الكتب" : "يقرأ الملفات"}: ${num(uploads.done)} من ${num(uploads.total)}</p><progress max="${uploads.total}" value="${uploads.done}"></progress>`
    : `${state.books.length || staged.length ? "" : "<p>ابدأ بإضافة الكتب التي تريد دراستها</p>"}<p>اسحب الملفات إلى هنا، أو اخترها من جهازك: نص عادي، أو Word، أو EPUB، أو OpenITI.</p>
    <button class="btn" id="f">أضف ملفات</button> <button class="btn quiet" id="d">أضف مجلدًا كاملًا</button> <button class="btn quiet" id="l">أضف مكتبة</button>
    <input type="file" id="ff" multiple hidden><input type="file" id="dd" webkitdirectory hidden><input type="file" id="ll" accept=".db" hidden>`;
  if (uploads) return;
  $("#f").onclick = () => $("#ff").click(); $("#d").onclick = () => $("#dd").click(); $("#l").onclick = () => $("#ll").click();
  $("#ll").onchange = e => { const f = e.target.files[0]; e.target.value = ""; if (f) otherLibrary(f); };
  $("#ff").onchange = e => { left = []; upload([...e.target.files]); };
  $("#dd").onchange = e => folder([...e.target.files].filter(f => !/(^|\/)[.~]/.test(f.webkitRelativePath)));
}
for (const t of ["dragover", "dragleave", "drop"]) document.addEventListener(t, e => {
  if (![...(e.dataTransfer?.types || [])].includes("Files")) return;
  e.preventDefault(); $("#drop")?.classList.toggle("over", t === "dragover");
  if (t === "drop") dropped(e.dataTransfer);
});
// of a whole folder only what can be a book is taken (OpenITI's files have no ending of their own); the rest is counted
let left = [];
const bookish = n => /\.(txt|text|md|markdown|docx|epub|completed|inprogress)$/i.test(n) || /^\d{4}[A-Za-z]+\.[A-Za-z0-9]+(\.|$)/.test(n) && !/\.(yml|json)$/i.test(n);
function folder(files) {
  const no = files.filter(f => !bookish(f.name)), by = {};
  for (const f of no) { const k = (f.name.match(/\.([A-Za-z0-9]{1,8})$/) || ["", "بلا امتداد"])[1].toLowerCase(); by[k] = (by[k] || 0) + 1; }
  left = Object.entries(by).sort((a, b) => b[1] - a[1]);
  if (no.length === files.length) drawStaged();
  upload(files.filter(f => bookish(f.name)));
}
async function dropped(dt) {
  const out = [], walk = async en => {
    if (en.isFile) out.push(await new Promise((a, b) => en.file(a, b)));
    else { const r = en.createReader(); for (;;) { const p = await new Promise((a, b) => r.readEntries(a, b)); if (!p.length) break; for (const x of p) await walk(x); } }
  };
  const es = [...dt.items].map(i => i.webkitGetAsEntry()).filter(Boolean);
  for (const e of es) await walk(e);
  if (route() !== "library") location.hash = "library";
  const fs = out.filter(f => !/^[.~]/.test(f.name));
  es.some(e => e.isDirectory) && !fs.some(f => /\.db$/i.test(f.name)) ? folder(fs) : upload(fs);
}
async function upload(files) {
  if (!files.length || uploads) return;
  const db = files.find(f => /\.db$/i.test(f.name)); if (db) return otherLibrary(db);
  uploads = {done: 0, total: files.length}; drawDrop();
  for (const f of files) {
    try { staged.push(f.size > 200 * 2 ** 20 ? {name: f.name, error: "الملف أكبر من 200 ميغابايت."} : await api("upload", f, {"X-Name": encodeURIComponent(f.name)})); }
    catch (e) { staged.push({name: f.name, error: e.message}); }
    inherit(staged.at(-1)); knownDeath(staged.at(-1)); uploads.done++; drawDrop();
  }
  uploads = null; drawDrop(); drawStaged();
}
// «أضف مكتبة»: another library.db; its books are shown first, and come with their analysis
const otherLibrary = attempt(async file => {
  uploads = {reading: true}; drawDrop();
  let l; try { l = await api("library", file, {"X-Name": encodeURIComponent(file.name)}); } finally { uploads = null; drawDrop(); }
  const free = l.books.filter(b => !b.here || b.update), on = new Set(free.map(b => b.id)), words = () => free.reduce((n, b) => n + (on.has(b.id) ? b.words : 0), 0);
  let sent = false;
  dlg.className = "wide";
  dlg.innerHTML = `<h3>كتب المكتبة</h3><p>${free.length && free.every(b => b.update) ? "هذه الكتب موجودة في مكتبتك، وتحليلها في الملف أفضل. يُحدَّث تحليل ما تختاره منها وحده، وتبقى بياناته ومجموعاته." : free.length ? "تُضاف الكتب التي تختارها إلى مكتبتك ببياناتها، ومعها تحليلها إن كان في الملف، ويبقى ما عندك كما هو. ولا تنتقل مجموعات المكتبة الأخرى ولا مراجعاتها." + (free.some(b => b.update) ? " وأما ما هو موجود عندك وتحليله في الملف أفضل فيُحدَّث تحليله وحده، وتبقى بياناته ومجموعاته." : "") : "كل ما في هذه المكتبة موجود في مكتبتك."}</p>
    <div class="scroll tall"><table class="lib"><thead><tr><th><input type="checkbox" id="la" aria-label="اختر الكتب كلها" ${free.length ? "checked" : "disabled"}></th><th>الكتاب</th><th>النوع</th><th>الطول</th></tr></thead><tbody>${l.books.map(b => `<tr><td><input type="checkbox" data-l="${b.id}" ${b.here && !b.update ? "disabled" : "checked"} aria-label="${b.update ? "حدّث" : "اختر"} ${esc(b.title)}"></td>
    <td><b>${esc(b.title)}</b>${esc(b.author || "مؤلف غير مذكور")}${b.update ? ` <span class="tag">موجود في مكتبتك، وتحليله في الملف ${b.update === "newer" ? "أحدث" : "مكتمل"}</span>` : b.here ? ` <span class="tag">موجود في مكتبتك</span>` : (b.name ? ` <span class="tag">عندك كتاب بهذا العنوان، ونصه مختلف</span>` : "") + (b.analysed ? "" : ` <span class="tag">${b.part ? "لم يكتمل تحليله" : "يحتاج إلى تحليل"}</span>`)}</td><td>${esc(b.genre)}</td><td>${num(b.words)}</td></tr>`).join("")}</tbody></table></div>
    <p id="lw" aria-live="polite"></p><div class="row"><button class="btn" id="lg"></button><button class="btn quiet" id="lx">${free.length ? "إلغاء" : "أغلق"}</button></div>`;
  const up = () => free.filter(b => b.update && on.has(b.id)).length;
  const draw = () => { const u = up(), a = on.size - u; $("#lg").textContent = u ? (a ? "أضف وحدّث" : "حدّث") : "أضف"; $("#lw").textContent = free.length ? `${nBooks(on.size)}، ${num(words())} كلمة${u && a ? `: يُضاف ${num(a)}، ويُحدَّث ${num(u)}` : ""}` : ""; $("#lg").hidden = !free.length; $("#lg").disabled = !on.size; $("#la").checked = on.size === free.length && on.size > 0; $("#la").indeterminate = on.size > 0 && on.size < free.length; };
  $$("[data-l]", dlg).forEach(x => x.onchange = () => { x.checked ? on.add(+x.dataset.l) : on.delete(+x.dataset.l); draw(); });
  $("#la").onchange = e => { free.forEach(b => e.target.checked ? on.add(b.id) : on.delete(b.id)); $$("[data-l]", dlg).forEach(x => x.checked = on.has(+x.dataset.l)); draw(); };
  $("#lx").onclick = () => dlg.close();
  dlg.onclose = () => { dlg.onclose = null; dlg.className = ""; if (!sent) api("forget_library", {id: l.id}); };
  $("#lg").onclick = attempt(async () => {
    sent = true; const {job} = await api("bring", {id: l.id, books: [...on]}); dlg.close();
    let j; do { await new Promise(r => setTimeout(r, 400)); j = await api("job?job=" + job); uploads = j.done ? null : {done: j.progress?.[0] || 0, total: j.progress?.[1] || on.size, books: true}; drawDrop(); } while (!j.done);
    await refresh(); drawBooks();
    if (j.error) return say(j.error.join(" "));
    const r = j.brought;
    const got = [r.added && `أُضيف إلى مكتبتك: ${nBooks(r.added)}.`, r.updated && `حُدِّث تحليل ${ofBooks(r.updated)}.`].filter(Boolean).join(" ") || "لم يتغير شيء في مكتبتك.";
    if (r.refused.length || r.anew.length || r.unused.length) say([got, r.unused.length && `وبقي تحليلك كما هو في كتب تحليلها في الملف تالف: ${r.unused.map(t => `«${t}»`).join("، ")}.`, r.anew.length && `ويحلّل البرنامج الآن ما لم نجد له تحليلًا صالحًا: ${r.anew.map(t => `«${t}»`).join("، ")}.`, r.waiting && `ويكمل ما لم يكتمل تحليله: ${nBooks(r.waiting)}.`, r.refused.length && `ولم نستطع إضافة كتب بياناتها تالفة: ${r.refused.map(t => `«${t}»`).join("، ")}.`].filter(Boolean).join(" "));
    else (r.updated ? say : tell)(`${got}${r.waiting ? (r.waiting === r.added ? ` ويبدأ ${its(r.added, "تحليل")} الآن.` : ` ويبدأ الآن تحليل ما لم يكتمل تحليله: ${nBooks(r.waiting)}.`) : ""}`);
  });
  draw(); dlg.showModal();
});
const era = (n, v) => `<select name="${n}" aria-label="هجري أو ميلادي">${["م", "هـ"].map(x => `<option ${x === (v || "م") ? "selected" : ""}>${x}</option>`).join("")}</select>`;
// a year above 1500 is CE and one below it hijri, until the user chooses by hand
function eras(box) {
  for (const [y, e] of [["death", "death_era"], ["written", "era"]]) {
    const i = $(`[name=${y}]`, box), o = $(`[name=${e}]`, box);
    o.addEventListener("change", () => o.dataset.chosen = 1);
    i.addEventListener("input", () => { const n = i.value.replace(/[٠-٩]/g, d => "٠١٢٣٤٥٦٧٨٩".indexOf(d)).match(/\d+/); if (n && !o.dataset.chosen) o.value = n[0] > 1500 ? "م" : "هـ"; });
  }
}
const genres = v => `<option value="">اختر…</option>` + about.genres.map(g => `<option ${g === v ? "selected" : ""}>${esc(g)}</option>`).join("");
let sp = 0;                                         // the page of the books being added
let all = {};                                        // what is typed in the row «للكتب كلها»
const WORK = "اسم العمل، إن كان الكتاب جزءًا منه";
// one row for all the books: a field that is left empty changes nothing
function forAll(n) {
  const f = (n, l) => `<input type="text" name="${n}" value="${esc(all[n] || "")}" placeholder="كما هو" aria-label="${l} للكتب كلها">`;
  return `<tr class="all"><td><b>للكتب كلها</b><small>${n > PER ? `يُطبَّق على ${ofBooks(n)}، في الصفحات كلها. ` : ""}املأ ما تريد تطبيقه، واترك الباقي فارغًا.</small><input type="text" name="work" value="${esc(all.work || "")}" placeholder="اسم العمل للأجزاء" title="${WORK}" aria-label="${WORK}، للكتب كلها" style="margin-top:6px"></td><td>${f("author", "المؤلف")}</td><td><select name="genre" aria-label="النوع للكتب كلها">${genres(all.genre).replace("اختر…", "كما هو")}</select></td>
    <td class="when"><span>${f("death", "سنة الوفاة")}${era("death_era", all.death_era)}</span></td><td class="when"><span>${f("written", "سنة التأليف")}${era("era", all.era)}</span><label><input type="checkbox" name="about" ${all.about ? "checked" : ""}> تقريبًا</label></td><td>${f("source", "المصدر")}</td>
    <td><select name="disputed" aria-label="النسبة للكتب كلها">${[["", "كما هي"], ["1", "مختلف فيها"], ["0", "غير مختلف فيها"]].map(([v, t]) => `<option value="${v}" ${all.disputed === v ? "selected" : ""}>${t}</option>`).join("")}</select></td><td><button class="btn small" id="ap">طبّق</button></td></tr>`;
}
// an author whose death year is in the library already: it need not be typed again
function knownDeath(s) {
  if (String(s.death || "").trim() || !String(s.author || "").trim()) return;
  const b = state.books.find(b => b.death && fold(b.author) === fold(s.author));
  if (b) { s.death = b.death; s.death_era = b.death_era; }
}
function drawStaged() {
  const box = $("#staged"); if (!box) return;
  const good = staged.filter(s => s.id), bad = staged.filter(s => !s.id);
  if (!staged.length && !left.length) { box.innerHTML = ""; return; }
  const n = left.reduce((k, x) => k + x[1], 0), files = k => plural(k, "ملف واحد", "ملفان", "ملفات", "ملفًا").replace("ملف واحد", k === 1 ? "ملف واحد" : "ملف");
  const skipped = !n ? "" : `<p class="note">تُرك من المجلد ${files(n)}، لأن البرنامج لا يقرأ ${n > 1 ? "صيغها" : "صيغته"}: ${left.slice(0, 8).map(([k, i]) => `<bdi>${esc(k)}</bdi> (${num(i)})`).join("، ")}${left.length > 8 ? "، وغيرها" : ""}. وهو يقرأ: نص عادي (txt)، وWord <bdi>(docx)</bdi>، وEPUB، وملفات OpenITI.</p>`;
  if (!staged.length) { box.innerHTML = skipped + `<div class="row"><button class="btn quiet" id="no">إخفاء</button></div>`; $("#no").onclick = () => { left = []; drawStaged(); }; return; }
  const why = {}; for (const b of bad) (why[b.error] ||= []).push(b.name);
  sp = Math.min(sp, pages(good.length) - 1);
  const pg = pager(good.length, sp, "الكتب التي تضيفها"), wrong = good.filter(s => s.problem).length;
  box.innerHTML = `<h3 class="t">راجع بيانات الكتب ثم أضفها${good.length > PER ? ` (${nBooks(good.length)})` : ""}</h3>` + (wrong ? `<p class="warnbox">لم يُضَف ${nBooks(wrong)}، وتحت ${wrong > 1 ? "عنوان كل منها" : "عنوانه"} ما يحتاج إلى مراجعة. <button class="btn quiet small" id="nx">اذهب إلى ${wrong > 1 ? "أولها" : "الكتاب"}</button></p>` : "") + (bad.length ? `<div class="warnbox">${Object.entries(why).map(([e, ns]) => `<p>لم نستطع إضافة ${ns.slice(0, 5).map(x => `«<bdi>${esc(x)}</bdi>»`).join("، ")}${ns.length > 5 ? `، و${files(ns.length - 5)} معها` : ""}: ${esc(e)}</p>`).join("")}</div>` : "") + skipped
    + (good.length ? `${pg}
    <div class="scroll"><table class="edit"><thead><tr><th>العنوان</th><th>المؤلف</th><th>النوع</th><th>وفاة المؤلف</th><th>سنة التأليف</th><th>المصدر أو الطبعة</th><th>النسبة</th><th><span class="sr">أفعال</span></th></tr></thead><tbody>${good.length > 1 ? forAll(good.length) : ""}${good.slice(sp * PER, (sp + 1) * PER).map(s => `<tr data-id="${s.id}">
    <td style="width:17%"><input type="text" name="title" aria-label="العنوان" value="${esc(s.title)}"><input type="text" name="work" placeholder="اسم العمل للأجزاء" title="${WORK}" aria-label="${WORK}" style="margin-top:6px" value="${esc(s.work || "")}"><small>${num(s.words)} كلمة${s.verses ? `، ${num(s.verses)} سطر شعر` : ""}</small><div class="bad">${esc(s.problem || "")}</div>${older(s) ? `<label class="old"><input type="checkbox" name="swap" ${s.swap ? "checked" : ""}> ضعه مكان النسخة التي في مكتبتك</label>` : ""}</td>
    <td style="width:14%"><input type="text" name="author" aria-label="المؤلف" value="${esc(s.author)}"></td><td style="width:12%"><select name="genre" aria-label="النوع">${genres(s.genre)}</select></td>
    <td class="when" style="width:13%"><span><input type="text" name="death" aria-label="سنة الوفاة" value="${esc(s.death ?? "")}">${era("death_era", s.death_era || (s.death ? "هـ" : ""))}</span></td><td class="when" style="width:13%"><span><input type="text" name="written" aria-label="سنة التأليف" value="${esc(s.written ?? "")}">${era("era", s.era)}</span><label><input type="checkbox" name="about" ${s.about ? "checked" : ""}> تقريبًا</label></td><td style="width:13%"><input type="text" name="source" aria-label="المصدر" value="${esc(s.source)}"></td>
    <td><label><input type="checkbox" name="disputed" ${s.disputed ? "checked" : ""}> مختلف فيها</label></td><td><button class="btn quiet small" data-x="${s.id}">استبعد</button></td></tr>`).join("")}</tbody></table></div>${pg}<p id="apd"></p>` : "")
    + (good.length && state.speed ? `<p>تحليلها يحتاج إلى نحو ${took(Math.ceil(good.reduce((n, s) => n + s.words, 0) / state.speed / 60) * 60)} على جهازك، بحسب سرعته في آخر تحليل.</p>` : "")
    + `<div class="row">${good.length ? `<button class="btn" id="go">أضف ${good.length > 1 ? ofBooks(good.length) + " " : ""}إلى المكتبة</button>` : ""}<button class="btn quiet" id="no">${good.length ? "إلغاء" : "إخفاء"}</button></div>`;
  $$("[data-id]", box).forEach(tr => { eras(tr); tr.oninput = e => { read(tr); if (e.target.name === "swap" && e.target.checked) { inherit(staged.find(s => s.id === tr.dataset.id)); drawStaged(); } }; tr.addEventListener("change", e => { if (["title", "author"].includes(e.target.name) && !!older(staged.find(s => s.id === tr.dataset.id)) !== !!$("[name=swap]", tr)) drawStaged(); }); });
  turn(box, i => { sp = i; drawStaged(); });
  if (wrong) $("#nx").onclick = () => faulty();
  const row = $(".all", box); if (row) {
    eras(row);
    row.oninput = () => $$("[name]", row).forEach(i => all[i.name] = i.type === "checkbox" ? i.checked : i.value);
    row.onkeydown = e => { if (e.key === "Enter" && e.target.tagName !== "BUTTON") { e.preventDefault(); $("#ap").click(); } };
    $("#ap").onclick = () => {
      const v = k => String(all[k] || "").trim(), put = o => good.forEach(s => Object.assign(s, o)), done = [];
      row.oninput();
      if (v("author")) { put({author: v("author")}); done.push("المؤلف"); }
      if (v("genre")) { put({genre: v("genre")}); done.push("النوع"); }
      if (v("death")) { put({death: v("death"), death_era: all.death_era}); done.push("وفاة المؤلف"); }
      if (v("written")) { put({written: v("written"), era: all.era, about: all.about}); done.push("سنة التأليف"); }
      if (v("source")) { put({source: v("source")}); done.push("المصدر"); }
      if (v("work")) { put({work: v("work")}); done.push("اسم العمل"); }
      if (v("disputed")) { put({disputed: v("disputed") === "1"}); done.push("النسبة"); }
      good.forEach(knownDeath);
      const t = done.length ? `طُبّق على ${ofBooks(good.length)}: ${done.join("، ")}.` : "املأ خانة واحدة على الأقل من صف «للكتب كلها»، ثم اضغط «طبّق».";
      if (done.length) all = {}; drawStaged(); $("#apd").textContent = t; tell(t);
    };
  }
  $$("[data-x]", box).forEach(b => b.onclick = () => { api("discard", {ids: [b.dataset.x]}); staged = staged.filter(s => s.id !== b.dataset.x); drawStaged(); drawDrop(); });
  $("#no").onclick = () => { api("discard", {ids: good.map(s => s.id)}); staged = []; left = []; drawStaged(); drawDrop(); };
  if (good.length) $("#go").onclick = attempt(async e => {
    e.target.disabled = true; e.target.textContent = "يضيف الكتب…";
    const r = await api("add", {books: good.map(({problem, swap, ...s}) => ({...s, replace: swap ? older(s)?.id : null}))}).finally(() => e.target.disabled = false);
    for (const x of r.added) { const s = staged.find(s => s.id === x.id); if (x.error) s.problem = x.error; else staged = staged.filter(t => t !== s); }
    staged = staged.filter(s => s.id); left = []; drawStaged(); if (staged.some(s => s.problem)) faulty(); else sp = 0; await refresh(); drawDrop();
    const names = l => l.slice(0, 8).map(x => "«" + x.title + "»").join("، ") + (l.length > 8 ? `، وغيرها (${num(l.length - 8)})` : ""), same = r.added.filter(x => x.how === "same"), anew = same.filter(x => x.again), told = [];
    if (anew.length) told.push(`نص ${anew.length > 1 ? "هذه الكتب" : "هذا الكتاب"} لم يتغير، وتحليله من إصدار أقدم فيُعاد الآن: ${names(anew)}.`);
    if (same.length > anew.length) told.push(`نص ${same.length - anew.length > 1 ? "هذه الكتب" : "هذا الكتاب"} في مكتبتك كما هو، فلم نُعِد تحليله: ${names(same.filter(x => !x.again))}.`);
    if (told.length) say(told.join(" "));
  });
}
function faulty() {                                      // to the first book that could not be added
  const good = staged.filter(s => s.id), i = good.findIndex(s => s.problem); if (i < 0) return;
  sp = Math.floor(i / PER); drawStaged(); const tr = $(`#staged [data-id="${good[i].id}"]`); tr.scrollIntoView({block: "center"}); $("[name=title]", tr).focus({preventScroll: true});
}
function inherit(s) {                                    // a book that is here already: its details need not be typed again
  const o = s.id && older(s); if (!o) return;
  for (const k of ["author", "genre", "source", "work"]) s[k] ||= o[k];
  if (!s.death && o.death) { s.death = o.death; s.death_era = o.death_era; }
  if (!s.written && o.written) { s.written = o.written + (o.written_to ? "-" + o.written_to : ""); s.era = o.era; s.about = !!o.about; }
  s.disputed ||= !!o.disputed;
}
const older = s => {                                     // by title and author; a file that names no author (txt): by title, when only one book has it
  const on = state.books.filter(b => fold(b.title) === fold(s.title || "")), a = fold(s.author || "");
  return on.find(b => fold(b.author) === a) || (!a && on.length === 1 ? on[0] : undefined);
};
function read(tr) {
  const s = staged.find(s => s.id === tr.dataset.id);
  $$("[name]", tr).forEach(i => s[i.name] = i.type === "checkbox" ? i.checked : i.value);
}
const ticked = new Set();
let tab = "books", bp = 0, find = "";                 // the library's tab, the page of its list, what is searched for
function drawTabs() {
  const box = $("#tabs"); if (!box) return;
  if (!state.books.length) { box.innerHTML = ""; return; }
  const T = [["books", "الكتب", state.books.length], ["groups", "المجموعات", groups.length]];
  const had = box.contains(document.activeElement);
  box.innerHTML = `<div class="tabs" role="tablist" aria-label="المكتبة">${T.map(([k, t, n]) => `<button role="tab" id="t-${k}" aria-controls="${k}" aria-selected="${tab === k}" tabindex="${tab === k ? 0 : -1}">${t} <small>${num(n)}</small></button>`).join("")}</div>`;
  for (const [k] of T) { const p = $("#" + k); p.hidden = tab !== k; p.setAttribute("role", "tabpanel"); p.setAttribute("aria-labelledby", "t-" + k); $("#t-" + k).onclick = () => { tab = k; drawTabs(); $("#t-" + k).focus(); }; }
  $(".tabs", box).onkeydown = e => { if (e.key === "ArrowLeft" || e.key === "ArrowRight") { tab = tab === "books" ? "groups" : "books"; drawTabs(); $("#t-" + tab).focus(); } };
  if (had) $("#t-" + tab).focus();
}
function drawBooks() {
  const box = $("#books"); if (!box) return;
  drawTabs();
  if (!state.books.length) { box.innerHTML = ""; return; }
  if (!$("#list")) {
    box.innerHTML = `<div id="older"></div><div class="row find"><input type="search" id="fd" placeholder="ابحث بالعنوان أو المؤلف أو النوع" aria-label="ابحث في كتب مكتبتك" value="${esc(find)}"><span id="fn" role="status"></span></div><div id="list"></div>`;
    $("#fd").oninput = e => { find = e.target.value; bp = 0; drawList(); };
  }
  drawOlder(); drawList();
}
// books whose analysis was made by older rules: said once, above the list, and done only when the user asks
let hushed = false;
const its = (n, w) => w + (n === 1 ? "ه" : n === 2 ? "هما" : "ها");      // نتائجه، نتائجهما، نتائجها
const note = b => (b.work ? `<br><small>من «${esc(b.work)}»</small>` : "") + (b.old && !b.again ? `<br><small>بإصدار أقدم</small>` : "") + (!b.genre.startsWith("مسرحية") ? "" : `<br><small>${b.left_out.names == null ? "أعد تحليلها لتخرج أسماء المتكلمين والإرشادات المسرحية من العدّ"
  : b.left_out.names ? `خارج العدّ: أسماء المتكلمين (${num(b.left_out.names)}) والإرشادات المسرحية (${num(b.left_out.directions)})` : "لم يجد البرنامج أسماء المتكلمين، فإن كانت في الملف فهي معدودة مع الكلام"}</small>`);
function drawOlder() {
  const box = $("#older"), old = state.books.filter(b => b.old && !b.again); if (!box) return;
  box.innerHTML = hushed || !old.length ? "" : `<div class="notebox">${old.length ? `<p>${old.length === state.books.length && old.length > 1 ? "كتب مكتبتك كلها حلّلها" : `في مكتبتك ${nBooks(old.length)} ${its(old.length, "حلّل")}`} إصدار أقدم من البرنامج. ${its(old.length, "نتائج")} صالحة، وإعادة ${its(old.length, "تحليل")} تفيد${its(old.length, "")} بما تحسّن بعده.</p>` : ""}
    <div class="row">${old.length ? `<button class="btn small" id="oa">أعد ${its(old.length, "تحليل")}…</button>` : ""}<button class="btn quiet small" id="oh">ليس الآن</button></div></div>`;
  if ($("#oa")) $("#oa").onclick = () => reanalyse(old);
  if ($("#oh")) $("#oh").onclick = () => { hushed = true; drawOlder(); };
}
const reanalyse = attempt(async bs => {
  bs = bs.filter(b => b.done === b.passages); if (!bs.length) return say("لم يكتمل تحليل هذه الكتب بعد، فلا حاجة إلى إعادته.");
  const words = bs.reduce((n, b) => n + b.words, 0), seen = bs.filter(b => b.review != null).length;
  if (!await ask(`إعادة تحليل ${ofBooks(bs.length)}`, `يحلّل البرنامج ${num(words)} كلمة من جديد، ويقرأ أولًا ما حفظه من ملفاتها${state.speed ? `، في نحو ${took(Math.ceil(words / state.speed / 60) * 60)} على جهازك` : ""}. تبقى بيانات الكتب ومجموعاتها كما هي، وتبقى النتائج الحالية حتى تجهز الجديدة، إلا كتابًا تغيّر نصه بقراءته من جديد، فلا نتائج له حتى يكتمل تحليله. ولك أن توقف التحليل وتكمله بعد ذلك.${seen ? " والعيّنات التي راجعتها تبقى محفوظة، ولا تُحسب بعد ذلك في نسبة الصواب، لأنها حكم على التحليل القديم." : ""}`, "أعد التحليل")) return;
  await api("reanalyse", {books: bs.map(b => b.id)}); ticked.clear(); await refresh(); drawBooks();
});
// «أرسلها»: a new file with the ticked books alone, for «أضف مكتبة» in another library
const megabytes = n => n < 2 ** 20 ? "أقل من ميغابايت" : n < 2 ** 30 ? `نحو ${num(Math.round(n / 2 ** 20))} ميغابايت` : `نحو ${(n / 2 ** 30).toFixed(1)} غيغابايت`;
const sendBooks = attempt(async bs => {
  const ids = bs.map(b => b.id), w = await api("weigh", {books: ids}), whole = bs.filter(b => b.done === b.passages).length;
  dlg.innerHTML = `<h3>إرسال ${ofBooks(bs.length)}</h3><p>يكتب البرنامج ملفًا فيه هذه الكتب وحدها ببياناتها، لتنقلها إلى جهاز آخر أو ترسلها إلى زميل. يضيفها من يستقبلها بزر «أضف مكتبة». ولا تدخل فيه مجموعاتك ولا مراجعاتك.</p>
    <form><p><label><input type="radio" name="full" value="" checked> <b>النصوص وبياناتها</b>، ${megabytes(w.texts)}</label><br><small>يحلّلها جهاز المستقبل.</small></p>
    <p><label><input type="radio" name="full" value="1" ${whole ? "" : "disabled"}> <b>النصوص وبياناتها وتحليلها</b>، ${megabytes(w.full)}</label><br><small>${whole === bs.length ? "جاهزة للاستعمال فور إضافتها." : whole ? `تُرسل الكتب كلها: ${nBooks(whole)} منها مع ${its(whole, "تحليل")} كاملًا، والباقي يكمل تحليله جهاز المستقبل.` : "لم يكتمل تحليل شيء منها بعد."}</small></p>
    <p><small>في الملف نصوص الكتب كاملة، فلا ترسل كتبًا لا يحق لك أن توزعها.</small></p>
    <p class="tag" id="ep" role="alert"></p><div class="row"><button class="btn">احفظ الملف</button><button type="button" class="btn quiet">إلغاء</button></div></form>`;
  const go = $("form .btn", dlg), no = $("[type=button]", dlg); let shut = false;
  no.onclick = () => dlg.close(); dlg.onclose = () => { dlg.onclose = null; shut = true; };
  $("form", dlg).onsubmit = async e => {
    e.preventDefault(); $("#ep").textContent = ""; go.disabled = true;
    try {
      const {job} = await api("send", {books: ids, analysis: !!$("[name=full]:checked", dlg).value}); let j;
      while (!(j = await api("job?job=" + job)).done) { if (!shut) go.textContent = j.progress ? `يكتب الكتب: ${num(j.progress[0])} من ${num(j.progress[1])}` : "يكتب الكتب…"; await new Promise(r => setTimeout(r, 300)); }
      if (j.error) throw new Error(j.error.join(" "));
      if (shut) return;                               // cancelled meanwhile
      const a = document.createElement("a"); a.href = "/export?parcel=" + job; a.download = ""; document.body.append(a); a.click(); a.remove();
      dlg.close(); ticked.clear(); drawBooks(); tell("حُفظ الملف في مجلد التنزيلات.");
    } catch (err) { if (shut) return say(err.message); $("#ep").textContent = err.message; go.disabled = false; go.textContent = "احفظ الملف"; }
  };
  dlg.showModal();
});
function drawList() {
  const box = $("#list"), w = fold(find.trim().toLowerCase()).split(/\s+/).filter(Boolean);
  for (const i of ticked) if (!state.books.some(b => b.id === i)) ticked.delete(i);
  const on = w.length ? state.books.filter(b => { const t = fold(`${b.title} ${b.author} ${b.genre}`.toLowerCase()); return w.every(x => t.includes(x)); }) : state.books;
  bp = Math.min(bp, pages(on.length) - 1);
  const top = Math.max(...state.books.map(b => b.words)), words = on.reduce((n, b) => n + b.words, 0), here = on.slice(bp * PER, (bp + 1) * PER), pg = pager(on.length, bp, "كتب المكتبة");
  $("#fn").textContent = on.length ? `${nBooks(on.length)}، ${num(words)} كلمة` : "لا كتاب بهذا الاسم.";
  box.innerHTML = (on.length ? `${pg}<div class="scroll"><table class="lib"><thead><tr><th><input type="checkbox" id="every" aria-label="${w.length ? "اختر كل ما وجده البحث" : "اختر الكتب كلها"}" title="${w.length ? "اختر كل ما وجده البحث" : "اختر الكتب كلها"}${on.length > PER ? "، في الصفحات كلها" : ""}"></th><th>الكتاب</th><th>النوع</th><th>الطول</th><th>التحليل</th><th><span class="sr">أفعال</span></th></tr></thead><tbody>`
    + here.map(b => `<tr><td><input type="checkbox" data-t="${b.id}" ${ticked.has(b.id) ? "checked" : ""} aria-label="اختر ${esc(b.title)}"></td><td><b>${esc(b.title)}</b>${esc(b.author || "مؤلف غير مذكور")}${b.death ? ` (ت ${b.death}${b.death_era})` : ""}${b.written ? `، كُتب ${b.about ? "نحو " : ""}${b.written_to ? `بين ${b.written} و${b.written_to}` : b.written}${b.era}` : ""}${b.disputed ? ` <span class="tag">نسبته مختلف فيها</span>` : ""}</td>
    <td>${esc(b.genre)}</td><td class="len">${num(b.words)}<span class="bar"><i style="width:${100 * b.words / top}%"></i></span>${b.thin ? `<span class="tag">قصير: نتائجه إشارات فقط</span>` : ""}${b.doubtful ? `<button class="tag" data-q="${b.id}">كلمات كثيرة غير معروفة (${Math.round(100 * b.unknown)}٪)</button>` : ""}</td>
    <td data-p="${b.id}">${share(b)}${note(b)}</td>
    <td class="acts">${ready(b) < b.passages || b.review === 0 ? "" : `<button class="btn quiet small" data-s="${b.id}">${b.review ? "أكمل المراجعة" : "راجع عيّنة"}</button> `}<button class="btn quiet small" data-e="${b.id}">عدّل</button> <button class="btn danger small" data-r="${b.id}">احذف</button></td></tr>`).join("") + `</tbody></table></div>${pg}` : "") + `<div class="bulk" hidden><span></span><button class="btn small" data-g>اجعلها مجموعة</button><button class="btn quiet small" data-m>عدّل بياناتها</button><button class="btn quiet small" data-again>أعد تحليلها</button><button class="btn quiet small" data-send>أرسلها</button><button class="btn danger small" data-d>احذفها</button><button class="btn quiet small" data-u>ألغِ الاختيار</button></div>`;
  const bulk = () => {
    const n = ticked.size, off = [...ticked].filter(i => !here.some(b => b.id === i)).length, k = on.filter(b => ticked.has(b.id)).length;
    $(".bulk", box).hidden = !n; $(".bulk span", box).textContent = (n === state.books.length ? `اخترت الكتب كلها (${num(n)}).` : "اخترت " + ofBooks(n) + ".") + (off && off < n ? ` منها ${nBooks(off)} في غير هذه الصفحة.` : off ? " ليست في هذه الصفحة." : "");
    const e = $("#every"); if (e) { e.checked = k > 0 && k === on.length; e.indeterminate = k > 0 && k < on.length; } }; bulk();
  if (on.length) $("#every").onchange = e => { on.forEach(b => ticked[e.target.checked ? "add" : "delete"](b.id)); $$("[data-t]", box).forEach(x => x.checked = e.target.checked); bulk(); };
  $$("[data-t]", box).forEach(x => x.onchange = () => { ticked[x.checked ? "add" : "delete"](+x.dataset.t); bulk(); });
  turn(box, i => { bp = i; drawList(); });
  const these = () => state.books.filter(b => ticked.has(b.id));
  $("[data-m]", box).onclick = () => editMany(these());
  $("[data-again]", box).onclick = () => reanalyse(these());
  $("[data-send]", box).onclick = () => sendBooks(these());
  $("[data-d]", box).onclick = attempt(async () => {
    const bs = these(), names = bs.slice(0, 5).map(b => `«${b.title}»`).join("، ") + (bs.length > 5 ? `، وغيرها (${num(bs.length - 5)})` : "");
    if (await ask(`حذف ${ofBooks(bs.length)}`, `${names}. تُحذف هي وتحليلها من مكتبة البرنامج. الملفات الأصلية على جهازك تبقى كما هي.`, "احذف الكتب", true)) {
      await api("remove_many", {books: bs.map(b => b.id)}); ticked.clear(); refresh();
    } });
  $("[data-u]", box).onclick = () => { ticked.clear(); drawBooks(); };
  $("[data-g]", box).onclick = async () => { if (await keep(unionOf([...ticked]), "")) { ticked.clear(); drawBooks(); } };
  $$("[data-r]", box).forEach(x => x.onclick = attempt(async () => {
    const b = state.books.find(b => b.id == x.dataset.r);
    if (await ask(`حذف «${b.title}»`, "يُحذف الكتاب وتحليله من مكتبة البرنامج. الملف الأصلي على جهازك يبقى كما هو.", "احذف الكتاب", true)) {
      await api("remove", {book: b.id}); ticked.delete(b.id); refresh();
    }}));
  $$("[data-q]", box).forEach(x => x.onclick = () => say("المعتاد في النصوص السليمة دون 5٪. " + about.doubt));
  $$("[data-s]", box).forEach(x => x.onclick = attempt(async () => {
    const id = state.books.find(b => b.id == x.dataset.s)?.review;
    rv = {book: x.dataset.s, open: id ? await api("sample?id=" + id) : null}; location.hash = "review";
  }));
  $$("[data-e]", box).forEach(x => x.onclick = () => edit(state.books.find(b => b.id == x.dataset.e)));
}
function drawGroups() {
  const box = $("#groups"); if (!box) return;
  drawTabs();
  box.innerHTML = !state.books.length ? "" : state.books.length < 2 ? `<p class="lede">تحتاج المجموعة إلى كتابين على الأقل.</p>` : `<div class="row"><button class="btn" data-new>كوّن مجموعة</button></div>` + (groups.length ? `<div class="scroll"><table class="lib"><thead><tr><th>المجموعة</th><th>معادلتها</th><th>كتبها الآن</th><th><span class="sr">أفعال</span></th></tr></thead><tbody>${groups.map(g =>
    `<tr><td><b>${esc(g.name)}</b></td><td><bdi>${esc(g.formula)}</bdi></td><td>${num(g.books)}</td><td class="acts"><button class="btn quiet small" data-ge="${g.id}">عدّل</button> <button class="btn danger small" data-gr="${g.id}">احذف</button></td></tr>`).join("")}</tbody></table></div>`
    : `<p class="lede">اختر كتبًا من قائمة الكتب واجعلها مجموعة، أو كوّن مجموعة بالقرن أو النوع أو المؤلف.</p>`);
  $$("[data-ge]", box).forEach(x => x.onclick = () => { const g = groups.find(g => g.id == x.dataset.ge); keep(structuredClone(g.expr), g.name, g.id); });
  $$("[data-gr]", box).forEach(x => x.onclick = attempt(async () => { const g = groups.find(g => g.id == x.dataset.gr);
    if (await ask(`حذف مجموعة «${g.name}»`, "تُحذف المجموعة وحدها، وتبقى كتبها في مكتبتك.", "احذف المجموعة", true)) { await api("drop_group", {id: g.id}); await loadSets(); drawGroups(); } }));
  const n = $("[data-new]", box); if (n) n.onclick = () => keep(blank(), "", null);
}
// the same details for all the ticked books; what is left empty stays as it is in each
function editMany(bs) {
  const f = (n, l) => `<label class="field"><span>${l}</span><input type="text" name="${n}" placeholder="كما هو"></label>`;
  dlg.innerHTML = `<h3>عدّل بيانات ${ofBooks(bs.length)}</h3><p>املأ ما تريد تغييره في هذه الكتب كلها. وما تتركه فارغًا يبقى في كل كتاب كما هو.</p><form>${f("author", "المؤلف")}<label class="field"><span>النوع</span><select name="genre">${genres("").replace("اختر…", "كما هو")}</select></label>
    <label class="field when"><span>سنة وفاة المؤلف</span><span><input type="text" name="death" placeholder="كما هي">${era("death_era")}</span></label><label class="field when"><span>سنة التأليف، أو مدته مثل 1920-1935</span><span><input type="text" name="written" placeholder="كما هي">${era("era")}</span></label><label class="field"><span></span><span><input type="checkbox" name="about"> السنة تقريبية</span></label>${f("source", "المصدر أو الطبعة")}${f("work", "اسم العمل، إن كانت أجزاء من عمل واحد")}
    <label class="field"><span>النسبة إلى المؤلف</span><select name="disputed"><option value="">كما هي</option><option value="1">مختلف فيها</option><option value="0">غير مختلف فيها</option></select></label><p class="tag" id="ep" role="alert"></p><div class="row"><button class="btn">احفظ</button><button type="button" class="btn quiet">إلغاء</button></div></form>`;
  $("[type=button]", dlg).onclick = () => dlg.close();
  $("form", dlg).onsubmit = async e => {
    e.preventDefault(); const v = n => { const i = $(`[name=${n}]`, dlg); return i.type === "checkbox" ? i.checked : i.value.trim(); }, set = {};
    for (const n of ["author", "genre", "source", "work"]) if (v(n)) set[n] = v(n);
    if (v("death")) Object.assign(set, {death: v("death"), death_era: v("death_era")});
    if (v("written")) Object.assign(set, {written: v("written"), era: v("era"), about: v("about")});
    if (v("disputed")) set.disputed = v("disputed") === "1";
    try { const r = await api("update_many", {books: bs.map(b => b.id), set}); dlg.close(); ticked.clear(); await refresh(); drawBooks(); tell(`عُدّلت بيانات ${ofBooks(r.changed)}.`); } catch (err) { $("#ep").textContent = err.message; }
  };
  eras(dlg); dlg.showModal();
}
function edit(b) {
  const f = (n, l, v) => `<label class="field"><span>${l}</span><input type="text" name="${n}" value="${esc(v ?? "")}"></label>`;
  dlg.innerHTML = `<h3>بيانات الكتاب</h3><form>${f("title", "العنوان", b.title)}${f("author", "المؤلف", b.author)}<label class="field"><span>النوع</span><select name="genre">${genres(b.genre)}</select></label>
    <label class="field when"><span>سنة وفاة المؤلف</span><span><input type="text" name="death" value="${b.death ?? ""}">${era("death_era", b.death ? b.death_era : "")}</span></label><label class="field when"><span>سنة التأليف، أو مدته مثل 1920-1935</span><span><input type="text" name="written" value="${b.written ?? ""}${b.written_to ? "-" + b.written_to : ""}">${era("era", b.era)}</span></label><label class="field"><span></span><span><input type="checkbox" name="about" ${b.about ? "checked" : ""}> السنة تقريبية</span></label>${f("source", "المصدر أو الطبعة", b.source)}${f("work", "اسم العمل، إن كان هذا جزءًا منه", b.work)}<label><input type="checkbox" name="disputed" ${b.disputed ? "checked" : ""}> نسبته إلى المؤلف مختلف فيها</label>
    <p class="tag" id="ep"></p><div class="row"><button class="btn">احفظ</button><button type="button" class="btn quiet">إلغاء</button></div></form>`;
  $("[type=button]", dlg).onclick = () => dlg.close();
  $("form", dlg).onsubmit = async e => {
    e.preventDefault(); const q = {book: b.id};
    $$("[name]", dlg).forEach(i => q[i.name] = i.type === "checkbox" ? i.checked : i.value);
    try { await api("update", q); dlg.close(); refresh(); } catch (err) { $("#ep").textContent = err.message; }
  };
  eras(dlg); dlg.showModal();
}

// ---------------------------------------------------------------- choosing books: an equation of names and signs
// An expression is a tree (see app/groups.py). A branch holds one sign, so different signs always have brackets.
const SIGN = {"∪": ["اجمعهما", "كتب الأول وكتب الثاني جميعًا"], "∩": ["المشترك بينهما", "الكتب الموجودة في الأول وفي الثاني كليهما، وتترك ما سواها"], "−": ["ما عدا", "كتب الأول بعد أن تُخرج منها كتب الثاني"]};
const fold = t => t.replace(/[ً-ْٰـ]/g, "").replace(/[أإآٱ]/g, "ا").replace(/ى/g, "ي").replace(/ة/g, "ه").replace(/[٠-٩]/g, d => "٠١٢٣٤٥٦٧٨٩".indexOf(d));
let sets = [], groups = [];
async function loadSets() { try { const r = await api("sets"); sets = r.sets; groups = r.groups; } catch { } }
const nameOf = l => l.kind === "all" ? "المكتبة كلها" : (sets.find(s => s.kind === l.kind && s.v === l.v) || {name: l.name || "محذوف"}).name;
const same = (a, b) => a.kind === b.kind && a.v === b.v;
const isBranch = x => x && x.of;
const blank = () => ({op: "∪", of: [], ready: false});         // ready: a sign was put after the last name
const leavesOf = x => isBranch(x) ? x.of.flatMap(leavesOf) : [x];
function tidy(x) {                                          // no empty brackets, none around one name, none that change nothing
  if (!isBranch(x)) return x;
  const of = x.of.map(tidy).filter(Boolean).flatMap((y, i) => isBranch(y) && y.op === x.op && (x.op !== "−" || i === 0) ? y.of : [y]);
  return of.length === 0 ? null : of.length === 1 ? of[0] : {op: x.op, of};
}
const plain = x => isBranch(x) ? {op: x.op, of: x.of.map(plain)} : {kind: x.kind, v: x.v};
const unionOf = ids => ({op: "∪", of: ids.map(v => ({kind: "book", v})), ready: false});

function builder(title, box, side, changed = () => {}) {
  const el = document.createElement("div"); el.className = "pick s" + side;
  el.innerHTML = `<header><b>${esc(title)}</b><div class="eq" role="group" aria-label="${esc(title)}: المعادلة"></div><div class="signs"></div>
    <input type="search" placeholder="كتاب، أو مؤلف، أو قرن، أو نوع، أو مجموعة" aria-label="ابحث عما تضيفه إلى ${esc(title)}"></header><div class="list"></div><footer aria-live="polite"></footer>`;
  const eq = $(".eq", el), signs = $(".signs", el), list = $(".list", el), find = $("input", el), foot = $("footer", el);
  let open = [], turn = 0;                                 // open: the way to the bracket being filled
  const at = path => path.reduce((x, i) => x.of[i], box.tree);
  const here = () => at(open);
  const settle = path => { const t = tidy(box.tree); box.tree = !t ? blank() : isBranch(t) ? {...t, ready: false} : {op: "∪", of: [t], ready: false}; open = []; };
  async function update() {
    draw(); const me = ++turn, t = tidy(box.tree);
    if (!t) { box.found = null; draw(); changed(); return; }
    try { const r = await api("resolve", {expr: plain(t)}); if (me !== turn) return; box.found = r; box.error = ""; }
    catch (e) { if (me !== turn) return; box.found = null; box.error = e.message; }
    draw(); changed();
  }
  function add(leaf) {
    const h = here();
    if (!h.ready && h.op !== "∪") h.of.length > 1 ? wrap(h, "∪") : h.op = "∪";      // no sign was chosen: put them together
    h.of.push({kind: leaf.kind, v: leaf.v, name: leaf.name}); h.ready = false; update();
  }
  function wrap(h, op) { const old = {op: h.op, of: h.of}; h.of = [old]; h.op = op; }
  function sign(op) {
    const h = here(); if (!h.of.length) return;
    if (h.of.length > 1 && h.op !== op) wrap(h, op); else h.op = op;
    h.ready = true; draw(); find.focus();
  }
  function change(path, i) {                               // a click on a sign: the next of the three
    const h = at(path), ops = Object.keys(SIGN), op = ops[(ops.indexOf(h.op) + 1) % 3];
    if (h.of.length === 2) h.op = op;
    else {
      const left = h.of.slice(0, i), it = {op, of: [left.length > 1 ? {op: h.op, of: left} : left[0], h.of[i]]}, rest = h.of.slice(i + 1);
      if (rest.length) h.of = [it, ...rest]; else { h.op = op; h.of = it.of; }
      open = [];
    }
    update();
  }
  function drop(path) { const h = at(path.slice(0, -1)); h.of.splice(path.at(-1), 1); settle(); update(); }
  function show(x, path) {
    if (!isBranch(x)) {
      const gone = box.found?.missing.some(m => same(m, x));
      return `<span class="name ${gone ? "none" : ""}" title="${gone ? "ليس فيه كتاب" : ""}">${esc(nameOf(x))}<button data-drop="${path}" aria-label="احذف ${esc(nameOf(x))}">×</button></span>`;
    }
    const mine = path.join() === open.join() && path.length;
    let h = x.of.map((y, i) => (i ? `<button class="op" data-sign="${path}|${i}" title="${SIGN[x.op][0]}. اضغط لتغييرها" aria-label="${SIGN[x.op][0]}، اضغط لتغييرها">${x.op}</button>` : "") + show(y, [...path, i])).join("");
    if (x.ready && x.of.length) h += `<span class="op wait">${x.op}</span>`;
    return path.length ? `<span class="br ${mine ? "on" : ""}"><i>(</i>${h || " "}${mine ? "" : "<i>)</i>"}</span>` : h;
  }
  function draw() {
    const h = here(), full = box.tree.of.length, f = box.found;
    eq.innerHTML = full ? show(box.tree, []) : `<span class="hint">اختر من القائمة، أو اكتب في خانة البحث.</span>`;
    signs.innerHTML = Object.entries(SIGN).map(([k, [n, t]]) => `<button data-s="${k}" title="${t}" ${h.of.length ? "" : "disabled"}><b>${k}</b> ${n}</button>`).join("")
      + (open.length ? `<button data-b=")" ${h.of.length ? "" : "disabled"}><b>)</b> أغلق القوس</button>` : `<button data-b="(" title="لتجمع بعض الأسماء معًا قبل ما بعدها" ${full && !h.ready ? "disabled" : ""}><b>(</b> افتح قوسًا</button>`)
      + (full ? `<button data-clear>امسح</button>` : "");
    const names = f ? f.titles : [];
    foot.innerHTML = box.error ? `<span class="tag">${esc(box.error)}</span>` : !full ? "" : f ? `<div><details ${foot.dataset.open || ""}><summary>${names.length ? `${nBooks(names.length)} ${lam(plural(f.authors, "كاتب واحد", "كاتبين", "كتّاب", "كاتبًا"))}` : "لا كتاب فيها"}</summary><ul>${names.map(([t, a]) => `<li>${esc(t)} <small>${esc(a)}</small></li>`).join("")}</ul></details>
      ${f.waiting.length ? `<small>ولا يدخل ما لم يكتمل تحليله: ${esc(f.waiting.join("، "))}.</small>` : ""}
      ${f.disputed && !box.saving && f.disputed < f.titles.length + f.waiting.length ? `<small>فيها ${f.disputed === 1 ? "كتاب مختلف في نسبته" : f.disputed === 2 ? "كتابان مختلف في نسبتهما" : nBooks(f.disputed) + " مختلف في نسبتها"}. <button class="link" data-sure>${f.disputed === 1 ? "استبعده" : f.disputed === 2 ? "استبعدهما" : "استبعدها"}</button></small>` : ""}</div>${box.saving || !f.recipe && names.length < 2 ? "" : `<button class="btn quiet small" data-save>احفظها مجموعة</button>`}` : "";
    $("details", foot)?.addEventListener("toggle", e => { foot.dataset.open = e.target.open ? "open" : ""; });
    offer();
  }
  function offer() {
    const q = fold(find.value.trim()), words = q.split(/\s+/).filter(Boolean), on = leavesOf(box.tree), top = list.scrollTop;
    const has = s => words.every(w => s.find.includes(w)), hit = k => sets.filter(s => s.kind === k && !(k === "group" && s.v === box.saving) && has(s));
    const chip = s => `<button data-k="${s.kind}" data-v="${esc(s.v)}" class="${on.some(x => same(x, s)) ? "in" : ""}" aria-pressed="${on.some(x => same(x, s))}">${esc(s.name)} <small>${num(s.books)}</small></button>`;
    const strip = (h, rows) => rows.length ? `<h3>${h}</h3><div class="chips">${rows.map(chip).join("")}</div>` : "";
    const useful = rows => q ? rows : rows.filter(s => s.v !== "" || rows.length > 1);
    let h = strip("مجموعاتي", hit("group")) + strip("الكل", hit("all")) + strip("زمن وفاة المؤلف", useful(hit("death"))) + strip("زمن الكتابة", useful(hit("written"))) + strip("النسبة إلى المؤلف", hit("disputed")) + strip("النوع", hit("genre"));
    const by = new Map(), au = new Set(hit("author").map(s => s.v)), bk = new Set(hit("book").map(s => s.v));
    for (const b of state.books) if (au.has(b.author) || bk.has(b.id)) by.set(b.author, [...(by.get(b.author) || []), b]);
    if (by.size) h += `<h3>المؤلفون والكتب</h3>` + [...by].map(([a, bs]) => {
      const row = (k, v, n, c, small) => `<button class="${c} ${on.some(x => x.kind === k && x.v === v) ? "in" : ""}" aria-pressed="${on.some(x => x.kind === k && x.v === v)}" data-k="${k}" data-v="${esc(v)}">${esc(n)}<small>${small}</small></button>`;
      return row("author", a, a || "مؤلف غير مذكور", "au", nBooks(state.books.filter(b => b.author === a).length)) + bs.map(b => row("book", b.id, b.title, "bk", b.done < b.passages ? "لم يكتمل تحليله" : esc(b.genre))).join("");
    }).join("");
    list.innerHTML = h || `<p>${state.books.length ? "لا شيء بهذا الاسم." : `مكتبتك فارغة. <a href="#library">أضف كتبًا</a>`}</p>`;
    list.scrollTop = top;
  }
  el.addEventListener("click", attempt(async e => {
    const b = e.target.closest("button"); if (!b) return;
    e.preventDefault(); const d = b.dataset;
    if (d.k) {
      const leaf = sets.find(s => s.kind === d.k && String(s.v ?? "") === d.v), h = here(), i = h.of.findIndex(x => !isBranch(x) && same(x, leaf));
      if (i >= 0 && !h.ready) drop([...open, i]); else { add(leaf); if (find.value) { find.value = ""; draw(); find.focus(); } }
    } else if (d.s) sign(d.s);
    else if (d.sign) { const [p, i] = d.sign.split("|"); change(p ? p.split(",").map(Number) : [], +i); }
    else if (d.drop !== undefined) drop(d.drop.split(",").map(Number));
    else if (d.b === "(") { const h = here(); h.of.push(blank()); h.ready = false; open = [...open, h.of.length - 1]; draw(); find.focus(); }
    else if (d.b === ")") { open = open.slice(0, -1); update(); }
    else if ("clear" in d) { box.tree = blank(); open = []; update(); }
    else if ("sure" in d) {                                // these books, less the disputed ones
      box.tree = {op: "−", of: [tidy(box.tree), {kind: "disputed", v: "1", name: "مختلف في نسبته"}], ready: false}; settle([]); await update(); find.focus();
    }
    else if ("save" in d) await keep(tidy(box.tree), "");
  }));
  find.oninput = offer;
  find.onkeydown = e => {
    if (e.key === "Enter") { e.preventDefault(); if (find.value.trim()) $("[data-k]", list)?.click(); }
    if (e.key === "Backspace" && !find.value && here().of.length) { const h = here(); if (h.ready) { h.ready = false; draw(); } else drop([...open, h.of.length - 1]); }
    if (Object.keys(SIGN).includes(e.key) || e.key === "+" || e.key === "-" && !find.value) { e.preventDefault(); sign(e.key === "+" ? "∪" : e.key === "-" ? "−" : e.key); }
  };
  el.redraw = update; update();
  return el;
}
/* names a group and saves it; the expression can be changed here too when it is one of the saved groups */
function keep(expr, name, id) {
  return new Promise(done => {
    dlg.className = id || !leavesOf(expr).length ? "wide" : "";
    dlg.innerHTML = `<h3>${id ? "عدّل المجموعة" : "احفظ المجموعة"}</h3><form><label class="field"><span>اسمها</span><input type="text" name="g" value="${esc(name)}" autocomplete="off"></label><div id="ge"></div>
      <p class="note">تُحفظ المعادلة لا قائمة الكتب: كل كتاب تضيفه بعد ذلك ويطابقها يدخل في المجموعة.</p><p class="tag" id="gp"></p><div class="row"><button class="btn">احفظ</button><button type="button" class="btn quiet" id="gx">إلغاء</button></div></form>`;
    const box = {tree: isBranch(expr) ? {...expr, ready: false} : {op: "∪", of: [expr], ready: false}, saving: id || true};
    if (id || !leavesOf(expr).length) $("#ge").append(builder("الكتب", box, 0));
    let ok = false;
    $("#gx").onclick = () => dlg.close(); dlg.onclose = () => { dlg.onclose = null; dlg.className = ""; done(ok); };
    $("form", dlg).onsubmit = async e => {
      e.preventDefault(); const t = tidy(box.tree);
      if (!t) { $("#gp").textContent = "اختر كتابًا أو مجموعة أولًا."; return; }
      try { await api("save_group", {name: $("[name=g]", dlg).value, expr: plain(t), id}); await loadSets(); ok = true; dlg.close(); $$(".pick").forEach(p => p.redraw()); if (route() === "library") drawGroups(); }
      catch (err) { $("#gp").textContent = err.message; }
    };
    dlg.showModal(); $("[name=g]", dlg).focus();
  });
}

// ---------------------------------------------------------------- the four functions
async function run(screen, q) {
  const key = q.kind;                               // the two comparisons share a screen, and each keeps its own result
  const shown = () => route() === screen && (screen !== "compare" || way === key);
  const out = $("#out"), btn = $("#go");
  btn.disabled = true; out.innerHTML = `<p role="status">يحسب…</p>`;
  try {
    const {job} = await api("run", q);
    for (;;) {
      const j = await api("job?job=" + job);
      if (j.done) {
        last[key] = j.error ? `<div class="report"><p class="warn">${j.error.map(esc).join("<br>")}</p></div>`
          : `<div class="row noprint"><a class="btn quiet small" href="/export?job=${job}&as=html">احفظ التقرير (صفحة)</a><a class="btn quiet small" href="/export?job=${job}&as=csv">احفظ الأرقام (جدول لإكسل)</a><button class="btn quiet small" id="pr">احفظ PDF أو اطبع</button>${screen === "describe" ? `<button class="btn quiet small" id="cmp">قارنه بغيره</button>` : ""}</div><article class="report">${j.html}</article>`;
        break;
      }
      if (j.progress && shown()) $("#out").innerHTML = `<p role="status">${key === "beside" ? "يقرأ الكتب" : "يجرّب كتب مكتبتك"}: ${j.progress[0]} من ${j.progress[1]}</p><progress max="${j.progress[1]}" value="${j.progress[0]}"></progress>`;
      await new Promise(r => setTimeout(r, 400));
    }
  } catch (e) { last[key] = `<div class="report"><p class="warn">${esc(e.message)}</p></div>`; }
  if (shown()) { showLast(key); if ($("#go")) $("#go").disabled = false; tell($("#out .warn") && !$("#out h2") ? $("#out .warn").textContent : "ظهرت النتيجة أسفل الصفحة: " + ($("#out h2")?.textContent || "")); }
}
function showLast(s) { $("#out").innerHTML = last[s] || ""; if ($("#cmp")) $("#cmp").onclick = () => { choice("a").tree = structuredClone(described); delete last.compare; delete last.beside; location.hash = "#compare"; }; const p = $("#pr"); if (p) p.onclick = () => {
  const was = document.title;                      // the browser names the PDF after the page's title
  document.title = $(".report h2")?.textContent.replace(/[\\/:*?"<>|]/g, "") || was;
  addEventListener("afterprint", () => document.title = was, {once: true}); print();
}; }

let described = null;                                          // what the report on the screen is about
function describe() {
  view.innerHTML = `<div class="noprint"><h2>وصف الأسلوب</h2><p class="lede">اختر كتابًا، أو مؤلفًا، أو مجموعة من الكتّاب، لترى كيف يكتب: أفعاله وأدواته وأوزانه وتراكيبه ومفرداته. ولتعرف ما يميزه عن غيره استعمل «مقارنة».</p><div id="p" style="max-width:760px"></div><div class="row"><button class="btn" id="go">صف الأسلوب</button></div></div><div id="out"></div>`;
  const ok = () => $("#go").disabled = !choice("describe").found?.ids.length;
  $("#p").append(builder("الكتب", choice("describe"), 0, ok)); ok();
  $("#go").onclick = () => { described = structuredClone(choice("describe").tree); run("describe", {kind: "describe", books: plain(tidy(choice("describe").tree))}); }; showLast("describe");
}
let keepIn = "";
let way = "compare", columns = 3, own = [];                    // which of the two comparisons; the descriptive one's columns and extra rows
const WAYS = {compare: ["مقارنة تحليلية", "فيمَ يختلف الطرفان، وهل الفرق ثابت؟"], beside: ["مقارنة وصفية", "فيمَ يتفقون وفيمَ يختلفون؟"]};
const ways = () => `<fieldset class="kinds"><legend class="sr">نوع المقارنة</legend>${Object.entries(WAYS).map(([k, [n, t]]) => `<label><input type="radio" name="way" value="${k}" ${way === k ? "checked" : ""}> <b>${n}</b><small>${t}</small></label>`).join("")}</fieldset>`;
const waysWork = () => $$("[name=way]").forEach(r => r.onchange = () => { way = r.value; compare(); $("[name=way]:checked").focus(); });
function compare() { way === "beside" ? besideScreen() : twoSides(); waysWork(); }
const NTH = ["الأول", "الثاني", "الثالث", "الرابع", "الخامس"];
function besideScreen() {
  const boxes = ["a", "b", "c", "d", "e"].slice(0, columns).map(choice);
  view.innerHTML = `<div class="noprint"><h2>مقارنة</h2>${ways()}<p class="lede">ضع في كل عمود كاتبًا أو كتابًا أو مجموعة، حتى خمسة. تُعرض الخصائص نفسها لهم جميعًا في جدول واحد، بلا اختبار ولا حكم. والعمود الذي تتركه فارغًا لا يدخل.</p>
    <div class="colsof" id="p"></div><div class="row">${columns < 5 ? `<button class="btn quiet small" id="more">أضف عمودًا</button>` : ""}${columns > 2 ? `<button class="btn quiet small" id="less">احذف العمود ${NTH[columns - 1]}</button>` : ""}</div>
    <div class="own"><b>أضف صفوفًا من عندك</b> <small>(اختياري) كلمة أو جذر أو وزن أو وظيفة، ويعدّها البرنامج في نصوصهم كلها.</small><div id="rows"></div><div class="row"><button class="btn quiet small" id="addrow">أضف صفًا</button></div></div>
    <div class="row"><button class="btn" id="go">قارن</button></div></div><div id="out"></div>`;
  const ok = () => $("#go").disabled = boxes.filter(b => b.found?.ids.length).length < 2;
  $("#p").append(...boxes.map((b, i) => builder("العمود " + NTH[i], b, 0, ok))); ok();
  const redo = f => () => { f(); besideScreen(); waysWork(); };
  if ($("#more")) $("#more").onclick = redo(() => columns++);
  if ($("#less")) $("#less").onclick = redo(() => { picked["abcde"[--columns]] = {tree: blank()}; });
  const drawRows = () => {
    $("#rows").innerHTML = own.map((r, i) => `<div class="form" data-i="${i}"><select aria-label="نوع الصف ${i + 1}">${kindsOf(r.by)}</select>${r.by === "function"
      ? `<select class="q" aria-label="الوظيفة"><option value="">اختر…</option>${about.functions.map(f => `<option ${r.query === f ? "selected" : ""}>${esc(f)}</option>`).join("")}</select>`
      : `<input type="text" class="q" aria-label="ما يُعدّ في الصف ${i + 1}" placeholder="${BY[r.by][1]}" value="${esc(r.query)}">`}<button class="btn quiet small" type="button">احذفه</button></div>`).join("");
    $$("#rows .form").forEach(d => { const r = own[+d.dataset.i];
      $("select", d).onchange = e => { r.by = e.target.value; r.query = ""; drawRows(); $$("#rows .q")[+d.dataset.i].focus(); };
      $(".q", d).oninput = $(".q", d).onchange = e => { r.query = e.target.value; };
      $("button", d).onclick = () => { own.splice(+d.dataset.i, 1); drawRows(); $("#addrow").focus(); }; });
  };
  $("#addrow").onclick = () => { own.push({by: "lemma", query: ""}); drawRows(); $$("#rows .q").at(-1).focus(); }; drawRows();
  $("#go").onclick = () => run("compare", {kind: "beside", sides: boxes.filter(b => b.found?.ids.length).map(b => plain(tidy(b.tree))), own: own.filter(r => r.query.trim())}); showLast("beside");
}
function twoSides() {
  view.innerHTML = `<div class="noprint"><h2>مقارنة</h2>${ways()}<p class="lede">ضع في كل طرف كتب مؤلف، أو مجموعة من الكتّاب. كلما زادت الكتب في كل طرف كانت النتيجة أوثق. ولتقارن كاتبًا بغيره جميعًا ضع في الطرف الثاني: المكتبة كلها − اسمه.</p><div class="two" id="p"></div><div id="both"></div><div class="row"><button class="btn" id="go">قارن</button></div></div><div id="out"></div>`;
  const A = choice("a"), B = choice("b");
  const ok = () => {                                      // a book on both sides: the user says where it stays
    const a = A.found?.ids || [], b = B.found?.ids || [], both = a.filter(i => b.includes(i));
    if (!both.length) keepIn = "";
    const names = both.map(i => "«" + state.books.find(x => x.id === i)?.title + "»").join("، ");
    $("#both").innerHTML = both.length ? `<fieldset class="what warnbox"><legend>في الطرفين معًا ${nBooks(both.length)}: ${esc(names)}. أين تبقى؟</legend>${[["a", "في الطرف الأول وحده"], ["b", "في الطرف الثاني وحده"], ["none", "أخرجها من الطرفين"]].map(([v, t]) => `<label><input type="radio" name="keep" value="${v}" ${keepIn === v ? "checked" : ""}> ${t}</label>`).join("")}</fieldset>` : "";
    $$("[name=keep]").forEach(r => r.onchange = () => { keepIn = r.value; ok(); });
    const left = (x, me) => x.length - (keepIn === me ? 0 : both.length);
    $("#go").disabled = !a.length || !b.length || both.length && (!keepIn || !left(a, "a") || !left(b, "b"));
  };
  $("#p").append(builder("الطرف الأول", A, 0, ok), builder("الطرف الثاني", B, 1, ok)); ok();
  $("#go").onclick = () => run("compare", {kind: "compare", a: plain(tidy(A.tree)), b: plain(tidy(B.tree)), keep: keepIn}); showLast("compare");
}
const BY = {word: ["الكلمة كما كُتبت", "مثل: استعجل"], lemma: ["الكلمة بكل صورها", "مثل: كتاب، فتجد: الكتابُ وكتابه وكتب"], root: ["الجذر", "مثل: ع ل م"], wazn: ["الوزن", "مثل: استفعل"], function: ["الوظيفة النحوية", ""]};
const kindsOf = v => Object.entries(BY).map(([k, [n]]) => `<option value="${k}" ${v === k ? "selected" : ""}>${n}</option>`).join("");
let sq = {by: "lemma", query: "", also_by: "function", also: ""};
function search() {
  view.innerHTML = `<div class="noprint"><h2>بحث</h2><p class="lede">ابحث في كتب مكتبتك بالكلمة أو الجذر أو الوزن أو الإعراب. الحركات اختيارية: إن كتبتها التزم البحث بها.</p>
    <form><div class="form"><select name="by" aria-label="ابحث بـ">${kindsOf(sq.by)}</select><span id="q1"></span><button class="btn" id="go">ابحث</button>
    <select name="also_by" aria-label="شرط ثانٍ">${kindsOf(sq.also_by)}</select><span id="q2"></span><small>شرط ثانٍ على الكلمة نفسها (اختياري)</small></div></form>
    <details style="margin-top:16px;max-width:760px" ${choice("search").tree.of.length ? "open" : ""}><summary>ابحث في كتب بعينها</summary><div id="p" style="margin-top:10px"></div></details></div><div id="out"></div>`;
  const field = (box, name, by) => {
    $(box).innerHTML = by === "function" ? `<select name="${name}" aria-label="الوظيفة"><option value="">اختر…</option>${about.functions.map(f => `<option ${sq[name] === f ? "selected" : ""}>${esc(f)}</option>`).join("")}</select>`
      : `<input type="text" name="${name}" aria-label="ما تبحث عنه" placeholder="${BY[by][1]}" value="${esc(sq[name])}">`;
  };
  field("#q1", "query", sq.by); field("#q2", "also", sq.also_by);
  const form = $("form", view);
  form.onchange = form.oninput = e => { const n = e.target.name, was = sq[n]; sq[n] = e.target.value;
    if (n === "by" && was !== sq.by) { sq.query = ""; field("#q1", "query", sq.by); } if (n === "also_by" && was !== sq.also_by) { sq.also = ""; field("#q2", "also", sq.also_by); } };
  form.onsubmit = e => { e.preventDefault(); run("search", {kind: "search", ...sq, books: tidy(choice("search").tree) ? plain(tidy(choice("search").tree)) : null}); };
  $("#p").append(builder("الكتب (وإن لم تختر بحث في الكل)", choice("search"), 0)); showLast("search");
}
let whoBook = "";
const parts = {};                                              // what the user chose: {book: {writer: role}}
const ROLES = [["candidate", "مرشح"], ["compare", "للمقارنة فقط"], ["out", "مستبعد"]];
function who() {
  view.innerHTML = `<div class="noprint"><h2>من الكاتب؟</h2><p class="lede">اختر نصًّا في مكتبتك لا تعرف صاحبه، أو تشك في نسبته، ليقارنه البرنامج بكتّاب مكتبتك.</p>
    <select id="b" style="max-width:480px" aria-label="النص"></select><div id="c"></div><div class="row"><button class="btn" id="go" disabled>من كتبه؟</button></div></div><div id="out"></div>`;
  $("#b").onchange = e => { whoBook = e.target.value; checks(); };
  $("#go").onclick = () => run("who", {kind: "who", book: whoBook, roles: parts[whoBook] || {}}); whoList(); showLast("who");
}
function whoList() {
  if (!$("#b")) return;
  $("#b").innerHTML = `<option value="">اختر النص…</option>` + state.books.map(b => `<option value="${b.id}" ${b.id == whoBook ? "selected" : ""}>${esc(b.title)}${b.author ? "، " + esc(b.author) : ""}</option>`).join("");
  checks();
}
const checks = attempt(async () => {
  if (!whoBook) { $("#c").innerHTML = ""; $("#go").disabled = true; return; }
  const book = whoBook, r = await api("ready", {book, roles: parts[book] || {}}); if (!$("#c") || book !== whoBook) return;
  const mine = parts[book] ||= {}, focus = document.activeElement?.dataset?.w;
  const table = !r.writers.length ? "" : `<h3>الكتّاب</h3><p>المرشح قد يكون هو الجواب. ومن اخترته «للمقارنة فقط» يُقاس عليه ولا يُنسب إليه النص. والمستبعد لا يدخل في شيء، فاستبعد من بعُد عصره عن النص.</p>
    <div class="scroll"><table class="writers"><thead><tr><th>الكاتب</th><th>كتبه</th><th>منها من نوع النص</th><th>دوره</th></tr></thead><tbody>${r.writers.map((w, i) => `<tr><td>${esc(w.author)}</td><td>${num(w.books)}</td><td>${num(w.same)}</td>
      <td><select data-w="${i}" aria-label="دور ${esc(w.author)}">${ROLES.map(([v, t]) => `<option value="${v}" ${v === w.role ? "selected" : ""} ${v === "candidate" && !w.can ? "disabled" : ""}>${t}${v === "candidate" && !w.can ? " (يلزمه كتابان)" : ""}</option>`).join("")}</select></td></tr>`).join("")}</tbody></table></div>
    ${r.writers.length > 6 ? `<p><label>من ليس مرشحًا، اجعلهم كلهم: <select id="rest" style="max-width:240px;display:inline-block"><option value="">كما هم</option><option value="compare">للمقارنة فقط</option><option value="out">مستبعدين</option></select></label></p>` : ""}`;
  $("#c").innerHTML = `<p><b>${r.ok ? "الشروط مكتملة." : "لا يجيب البرنامج عن هذا السؤال حتى تكتمل الشروط:"}</b></p><ul class="checks">${r.checks.map(([ok, t]) => `<li class="${ok ? "" : "no"}"><b>${ok ? "✓" : "✗"}</b>${esc(t)}</li>`).join("")}</ul>${r.note ? `<p class="tag">${esc(r.note)}</p>` : ""}${table}`;
  $$("[data-w]").forEach(s => s.onchange = () => { mine[r.writers[s.dataset.w].author] = s.value; checks(); });
  if ($("#rest")) $("#rest").onchange = e => { if (!e.target.value) return; for (const w of r.writers) if (w.role !== "candidate") mine[w.author] = e.target.value; checks(); };
  if (focus !== undefined) $(`[data-w="${focus}"]`)?.focus();
  $("#go").disabled = !r.ok;
});

// ---------------------------------------------------------------- settings and about
function settings() {
  const m = about.memory_mb;
  view.innerHTML = `<h2>الإعدادات</h2><div class="prose"><h3>الذاكرة</h3><p>أكثر ما يستعمله البرنامج من ذاكرة جهازك (وفيه ${num(about.memory_total)} ميغابايت). خفّضه إن كان جهازك يبطؤ والبرنامج يعمل. الحد الأدنى ${num(about.memory_min)}. إذا كان الحد 1,700 ميغابايت أو أكثر حلّل البرنامج مقطعين معًا، وهذا أسرع كثيرًا. الحد لا يغيّر النتائج، وقد يبطئ التحليل.</p>
    <form><p><label><input type="radio" name="m" value="0" ${m ? "" : "checked"}> تلقائي: نصف ذاكرة الجهاز</label></p>
    <p><label><input type="radio" name="m" value="1" ${m ? "checked" : ""}> لا يزيد على</label> <input type="number" id="mb" style="width:130px" min="${about.memory_min}" step="100" value="${m || about.memory_limit}" aria-label="الحد بالميغابايت"> ميغابايت</p>
    <div class="row"><button class="btn">احفظ</button><span id="ok" role="status"></span></div></form>
    <h3>المعتاد من الفرق</h3><p>كتب الكاتب الواحد تختلف في ثراء المفردات، ومن مقدار هذا الاختلاف يعرف البرنامج الفرق الذي يُعتدّ به في «مقارنة تحليلية». رقم البرنامج مأخوذ من كتب أكثرها من أدب القرنين الثالث والرابع ومن روايات محفوظ. فإن كنت تدرس غيرها فاختر من مكتبتك كتبًا تشبه ما تقارنه، قبل أن ترى نتيجة المقارنة.</p>
    <p><label><input type="radio" name="u" value="0" ${about.usual ? "" : "checked"}> رقم البرنامج</label></p><p><label><input type="radio" name="u" value="1" ${about.usual ? "checked" : ""}> من كتب أختارها</label></p>
    <div id="ub" style="max-width:760px"></div><div class="row"><button class="btn quiet" id="ut">احسب</button><button class="btn" id="us">احفظ</button></div><div id="uo" role="status"></div>
    <h3>مكان المكتبة</h3><p>كتبك وتحليلها محفوظة على جهازك وحده، في هذا المجلد:</p><p dir="ltr" style="text-align:right"><code>${esc(about.folder)}</code></p><p>انسخه لتحتفظ بنسخة احتياطية.</p>
    <h3>إن واجهتك مشكلة</h3><p>إذا أبطأ البرنامج أو تعطل فاكتب لنا تقريرًا قبل أن تغلق هذه الصفحة أو تعيد تحميلها، لأنها تحفظ ما تأخر فيها منذ فتحتها. ليس فيه أسماء كتبك ولا مؤلفيها ولا شيء من نصوصها، ولا يُرسَل إلا إذا أرسلته أنت.</p><div class="row"><button class="btn quiet" id="pr">تقرير عن مشكلة</button></div></div>`;
  $("#pr").onclick = attempt(problem);
  const box = {tree: !about.usual ? blank() : isBranch(about.usual) ? {...structuredClone(about.usual), ready: false} : {op: "∪", of: [about.usual], ready: false}, saving: true}, mine = () => $("[name=u]:checked").value === "1";
  const open = () => { $("#ub").hidden = !mine(); $("#uo").innerHTML = ""; };
  $("#ub").append(builder("الكتب", box, 0, () => $("#uo").innerHTML = "")); $$("[name=u]").forEach(r => r.onchange = open); open();
  const usual = save => attempt(async () => {
    const t = tidy(box.tree); if (mine() && !t) { $("#uo").innerHTML = `<p class="tag">اختر كتابًا أو مجموعة أولًا.</p>`; return; }
    $("#uo").innerHTML = "<p>يحسب…</p>";
    try { const r = await api("usual", {expr: mine() ? plain(t) : null, save}); about.usual = r.expr; $("#uo").innerHTML = r.text + (save ? "<p>حُفظ. يسري على كل مقارنة بعد الآن.</p>" : ""); }
    catch (e) { $("#uo").innerHTML = `<p class="tag">${esc(e.message)}</p>`; }
  });
  $("#ut").onclick = usual(false); $("#us").onclick = usual(true);
  $("#mb").onfocus = () => $("[value='1']").checked = true;
  $("form").onsubmit = attempt(async e => { e.preventDefault(); $("#ok").textContent = ""; about = await api("settings", {memory_mb: $("[name=m]:checked").value === "1" ? $("#mb").value : 0}); $("#ok").textContent = "حُفظ. يسري عند تشغيل التحليل."; });
}
async function problem() {
  const ua = navigator.userAgentData?.brands?.map(b => `${b.brand} ${b.version}`).join("، ");
  const top = [...slow].sort((a, b) => b.ms - a.ms).slice(0, 40).sort((a, b) => a.at - b.at);
  const {text} = await api("problem", {browser: [ua, navigator.userAgent, `النافذة ${innerWidth}×${innerHeight}، التكبير ${devicePixelRatio}`, `الصفحة مفتوحة منذ ${took(performance.now() / 1000)}`].filter(Boolean),
    slow: (slow.length > top.length ? [`أطول ${top.length} من ${slow.length}:`] : []).concat(top.map(s => s.line)), errors: broke.slice(-20)});
  dlg.className = "wide";
  dlg.innerHTML = `<h3>تقرير عن مشكلة</h3><label class="field"><span>ماذا كنت تفعل؟ وماذا حدث؟</span><textarea id="pw" rows="3"></textarea></label>
    <label class="field"><span>ما سيُحفظ في الملف. اقرأه، واحذف منه ما شئت.</span><textarea id="pt" rows="14" spellcheck="false">${esc(text)}</textarea></label>
    <p>احفظ الملف ثم أرسله إلى <a href="mailto:${about.email}?subject=${encodeURIComponent("القائف: تقرير عن مشكلة")}" dir="ltr">${esc(about.email)}</a>. البرنامج نفسه لا يرسل شيئًا.</p>
    <div class="row"><button class="btn" id="ps">احفظ الملف</button><button class="btn quiet" id="pc">انسخ</button><button class="btn quiet" id="px">أغلق</button><span id="po" role="status"></span></div>`;
  const all = () => `ماذا حدث:\n${$("#pw").value.trim() || "(لم يُكتب شيء)"}\n\n${$("#pt").value}`;
  $("#ps").onclick = () => { const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob(["\ufeff" + all()], {type: "text/plain"})); a.download = `alqaif-problem-${new Date().toISOString().slice(0, 10)}.txt`; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 60000); $("#po").textContent = "حُفظ في مجلد التنزيلات."; };
  $("#pc").onclick = async () => { try { await navigator.clipboard.writeText(all()); } catch { $("#pt").select(); document.execCommand("copy"); } $("#po").textContent = "نُسخ."; };
  $("#px").onclick = () => dlg.close(); dlg.onclose = () => { dlg.onclose = null; dlg.className = ""; };
  dlg.showModal(); $("#pw").focus();
}
function aboutPage() {
  view.innerHTML = `<h2>عن البرنامج</h2><div class="prose"><img src="logo.svg" alt="القائف: المحلل الأسلوبي الإحصائي" style="width:330px;display:block;margin:14px 0"><p>القائف في كتب اللغة من يعرف الآثار ويتبعها، ويعرف شبه الرجل بأخيه وأبيه. وهذا البرنامج يتتبع آثار الكتّاب في أساليبهم. الإصدار ${esc(about.version)}. يعمل على جهازك كله، ولا يرسل نصوصك إلى أي مكان.</p>
    <h3>حدود هذا الإصدار</h3><p>الصرف والإعراب من عمل البرنامج وفيهما أخطاء: يصيب في وظيفة الكلمة في نحو 9 من كل 10 كلمات. الشعر في كتاب نثر يُحفظ ولا يُعدّ، وفي كتب الشعر يُعامل معاملة النثر، فلا وزن ولا قافية. لوزن الشعر استعن بموقع الفراهيدي (faraheedy.com) لمختار سيّد صالح.</p>
    <h3>الرخص</h3><p>شيفرة البرنامج حرة برخصة GPL الإصدار 2 أو ما بعده. <b>أما نماذج الصرف والإعراب المرفقة فللاستعمال غير التجاري وحده</b> (CC BY-NC-SA 4.0).</p>
    <h3>من عمل غيرنا</h3><p>اعتمد البرنامج على: نموذج CAMeLBERT-CA الذي بُنيت عليه نماذجنا (برخصة Apache 2.0، وقد غيّرناه)، ومعجم CALIMA وأدوات CAMeL (جامعة نيويورك أبوظبي)، ومعجم لين برقمنة Perseus، وقواميس Arramooz ومدوّنة تشكيلة لطه زروقي، والمدونة القرآنية (corpus.quran.com)، ومدوّنة MASAQ لإعراب القرآن، وإعراب محمد محيي الدين عبد الحميد لألفية ابن مالك، ونصوص OpenITI، ومنها أُخذت بصمات القرآن والحديث والأمثال التي يُعرف بها الاقتباس (برخصة CC BY-NC-SA 4.0). والخطان: الأميري لخالد حسني، وIBM Plex Sans Arabic.</p>
    <p><a href="licences.html" target="_blank">نصوص الرخص</a>، <a href="https://github.com/Sentoss/Arabic-Stylometrics-Analyzer" target="_blank" rel="noopener">الشيفرة على GitHub</a></p></div>`;
}
$("#quit").onclick = attempt(async () => {
  if (!await ask("إغلاق البرنامج", state.worker.running ? "يتوقف التحليل الآن، ويكمل من حيث وقف حين تفتح البرنامج." : "مكتبتك وتحليلها محفوظة.", "أغلق البرنامج")) return;
  await api("quit", {}); document.body.innerHTML = `<div class="bye"><h2>أُغلق البرنامج</h2><p>يمكنك إغلاق هذه الصفحة.</p></div>`;
  for (let i = setInterval(() => {}); i > 0; i--) clearInterval(i);
});

// ---------------------------------------------------------------- reviewing a sample
let rv = {book: "", open: null};
const pc = x => Math.round(100 * x) + "٪", KIND = {reading: "القراءة", irab: "الإعراب", clause: "إعراب الجمل"};
const NO_CLAUSE = "لا تبدأ بها جملة لها وظيفة";
const nSamples = n => plural(n, "عيّنة واحدة", "عيّنتين", "عيّنات", "عيّنة");
const nWords = n => plural(n, "كلمة واحدة", "كلمتان", "كلمات", "كلمة");
const scores = sc => Object.entries(sc).filter(([, s]) => s.n).map(([k, s]) => `<div><strong>${pc(s.rate)}</strong><span>${KIND[k]}: أصاب في ${num(s.right)} من ${num(s.n)}${k === "clause" ? "، مما ذكره من الجمل وما فاته" : ""}${s.unsure ? ` (والمستبعد ${nWords(s.unsure)})` : ""}. والأرجح أن دقته في الكتاب كله بين ${pc(s.low)} و${pc(s.high)}.</span></div>`).join("");
const reviewPage = attempt(async () => {
  const ready = state.books.filter(b => b.done === b.passages);
  if (rv.open) return drawSample();
  view.innerHTML = `<h2>راجع عيّنة</h2><p class="lede">يخرج لك البرنامج ثماني قطع قصيرة من مواضع متفرقة في الكتاب (نحو 130 كلمة)، ومعها قراءته وإعرابه. علّم على ما أخطأ فيه، فتعرف كم يصيب في هذا الكتاب.</p>
    <select id="b" style="max-width:480px" aria-label="الكتاب"><option value="">اختر الكتاب…</option>${ready.map(b => `<option value="${b.id}" ${b.id == rv.book ? "selected" : ""}>${esc(b.title)}${b.author ? "، " + esc(b.author) : ""}</option>`).join("")}</select><div id="r"></div>`;
  if (!ready.length) $("#r").innerHTML = `<p>لا كتاب اكتمل تحليله بعد. <a href="#library">أضف كتبًا</a></p>`;
  $("#b").onchange = e => { rv.book = e.target.value; reviewPage(); };
  if (!rv.book) return;
  const r = await api("review?book=" + rv.book), b = state.books.find(b => b.id == rv.book); if (!$("#r") || !b) return;
  $("#r").innerHTML = (b.doubtful ? `<p class="warnbox">لم يعرف البرنامج ${Math.round(100 * b.unknown)}٪ من كلمات هذا الكتاب، والمعتاد دون 5٪. ${esc(about.doubt)}</p>` : "")
    + (scores(r.score) ? `<h3 class="t">دقة البرنامج في هذا الكتاب${r.count > 1 ? `، من ${nSamples(r.count)} معًا` : ""}</h3><div class="report"><div class="facts">${scores(r.score)}</div></div><p>تُجمع عيّنات الكتاب كلها في هذه النتيجة، فكل عيّنة أخرى تراجعها تضيّق المدى.${Object.entries(r.score).some(([k, s]) => k !== "clause" && s.n >= 50) ? " وتظهر دقة القراءة والإعراب في كل تقرير يدخل فيه الكتاب." : ""}</p>` : "")
    + `<h3 class="t">عيّنة جديدة</h3>
    <div class="row"><button class="btn" id="new">أخرج عيّنة</button></div>`
    + (r.samples.length ? `<h3 class="t">عيّنات هذا الكتاب</h3><div class="scroll"><table class="lib"><tbody>${r.samples.map(s => `<tr><td>${new Date(s.created * 1000).toLocaleDateString("ar-EG-u-nu-latn", {day: "numeric", month: "long", year: "numeric"})}</td><td>${s.kinds.map(k => KIND[k]).join(" و")}</td><td>${s.done === s.pieces ? "اكتملت" : `راجعت ${num(s.done)} من ${num(s.pieces)}`}${s.old ? ` <span class="tag">من تحليل قديم: لا تدخل في الحساب</span>` : ""}</td><td class="acts"><button class="btn quiet small" data-o="${s.id}">${s.done === s.pieces ? "افتح" : "أكمل"}</button> <button class="btn danger small" data-d="${s.id}">احذف</button></td></tr>`).join("")}</tbody></table></div>` : "");
  $("#new").onclick = attempt(async e => { e.target.disabled = true; try { rv.open = await api("draw", {book: b.id}); refresh(); } finally { e.target.disabled = false; } drawSample(); scrollTo(0, 0); });
  $$("[data-o]").forEach(x => x.onclick = attempt(async () => { rv.open = await api("sample?id=" + x.dataset.o); drawSample(); scrollTo(0, 0); }));
  $$("[data-d]").forEach(x => x.onclick = attempt(async () => { if (await ask("حذف العيّنة", "تُحذف علاماتك عليها، ولا يتغير الكتاب ولا تحليله.", "احذف العيّنة", true)) { await api("forget", {id: x.dataset.d}); refresh(); reviewPage(); } }));
});
function drawSample() {
  const s = rv.open, b = state.books.find(b => b.id == s.book), ks = s.shown;
  view.innerHTML = `<h2>مراجعة عيّنة من «${esc(b?.title)}»</h2><p class="lede">اضغط الكلمة التي أخطأ فيها البرنامج. وما لا تضغطه يُعدّ صوابًا. إذا فرغت من قطعة فاضغط «راجعت هذه القطعة»، ولا يدخل في الحساب غيرها. علاماتك تُحفظ وحدها.${ks.length > 1 ? " وإن لم تنظر في القراءة أو الإعراب أو إعراب الجمل فأخرجه من الحساب عند النتيجة." : ""}</p>
    <details class="how"><summary>على أي شيء أحكم؟</summary><ul>${ks.includes("reading") ? `<li><b>القراءة</b> هي السطر الأول تحت الكلمة. أهي الكلمة المقصودة هنا؟ «عِلْم» في موضع «عَلَم» خطأ. لا تنظر إلى حركة آخرها، ولا إلى شكل ناقص لا يغيّر الكلمة.</li>` : ""}${ks.includes("irab") ? `<li><b>الإعراب</b> هو وظيفة الكلمة وحدها. «جار ومجرور» لما اتصل به حرف الجر (بالبيت)، و«اسم مجرور» لما سبقه حرف منفصل (في البيت). والفعل يُذكر نوعه، والحرف «لا محل له».</li>` : ""}${ks.includes("clause") ? `<li><b>إعراب الجمل</b> مكتوب تحت أول كلمة من الجملة وحدها: في «زيدٌ يكتب» تحت «يكتب»: «الجملة: خبر». وإن لم تجده تحت كلمة فالبرنامج لا يرى جملة تبدأ بها.</li><li>إن فاتته جملة فاضغط أول كلمة منها، واختر «خطأ»، ثم وظيفتها. وإن ذكر جملة حيث لا جملة فالصواب «${NO_CLAUSE}».</li><li>تدخل هنا صلة الموصول وجملة الشرط وجوابه، والمصدر المؤول (أن يكتب). ولا تدخل الجملة الابتدائية ولا الاستئنافية ولا الاعتراضية، فلا يعرفها البرنامج: لا تحسبها خطأ. ولا يُحكم على ما لا جملة فيه، فنتيجة إعراب الجمل من مواضع الجمل وحدها.</li>` : ""}<li>احكم بمذهبك في النحو. وما تحتمل فيه أكثر من وجه فاقبل ما يصح منه.</li><li>إن لم تكن متأكدًا فاختر «لست متأكدًا»، فلا تدخل الكلمة في الحساب.</li><li>والكلمة العامية، أو المحرّفة في النص نفسه، ليست خطأ في التحليل: اختر لها «لست متأكدًا» أيضًا.</li></ul></details>
    <div id="ps">${s.pieces.map((p, n) => `<section class="rev" data-n="${n}"></section>`).join("")}</div><div id="sum"></div>`;
  s.pieces.forEach((_, n) => drawPiece(n)); drawSum();
}
function drawPiece(n, at) {
  const s = rv.open, p = s.pieces[n], ks = s.shown, box = $(`[data-n="${n}"]`);
  const cls = w => ks.some(k => w[k] === "x") || (ks.includes("reading") && !w.diac && w.reading !== "?") ? "bad" : ks.some(k => w[k] === "?") ? "ask" : "";
  box.classList.toggle("ok", p.done);
  box.innerHTML = `<header><b>القطعة ${n + 1} من ${s.pieces.length}</b>${p.page ? `<small>ص ${esc(p.page)}</small>` : ""}</header><div class="piece">${p.words.map((w, i) => w.judge
    ? `<button class="w ${cls(w)}" data-i="${i}" aria-expanded="${i === at}"><b>${esc(w.t)}</b>${ks.map(k => k === "clause" && !w.says ? "" : `<small>${esc(k === "reading" ? w.diac || "لم يعرفها" : k === "irab" ? w.func : "الجملة: " + w.says)}</small>`).join("")}${ks.map(k => w[k + "_right"] ? `<ins>${k === "clause" ? "الجملة: " : ""}${esc(w[k + "_right"])}</ins>` : "").join("")}</button>` : `<span class="w off">${esc(w.t)}</span>`).join("")}</div>
    ${at === undefined ? "" : panel(p.words[at], ks)}<label class="fin"><input type="checkbox" ${p.done ? "checked" : ""}> راجعت هذه القطعة</label>`;
  $$("[data-i]", box).forEach(x => x.onclick = () => { const i = +x.dataset.i, same = i === at; drawPiece(n, same ? undefined : i); $(`[data-n="${n}"] [data-i="${i}"]`).focus(); });
  $(".fin input", box).onchange = attempt(async e => { p.done = e.target.checked; await saveMarks(n); drawPiece(n); refresh(); });
  const pn = $(".panel", box); if (!pn) return;
  const w = p.words[at];
  pn.onchange = attempt(async e => {
    const {name, value} = e.target;
    if (name.endsWith("_right")) w[name] = value.trim(); else { if (value) w[name] = value; else delete w[name]; if (value !== "x") delete w[name + "_right"]; }
    await saveMarks(n); drawPiece(n, at);
    $(`[data-n="${n}"] .panel [name="${name.endsWith("_right") ? name : value === "x" ? name + "_right" : name}"]${name.endsWith("_right") || value === "x" ? "" : ":checked"}`)?.focus();
  });
  $("[data-c]", pn).onclick = () => { drawPiece(n); $(`[data-n="${n}"] [data-i="${at}"]`).focus(); };
}
function panel(w, ks) {
  const say = {reading: w.diac ? `<b>${esc(w.diac)}</b> <small>${[about.pos[w.pos] || w.pos, w.lemma && "من «" + w.lemma + "»", w.root && "الجذر " + w.root, w.wazn && "الوزن " + w.wazn].filter(Boolean).map(esc).join("، ")}</small>` : "لم يعرف البرنامج هذه الكلمة", irab: `<b>${esc(w.func)}</b>`, clause: w.says ? `<b>${esc(w.says)}</b>` : "لا يرى البرنامج جملة تبدأ هنا"};
  return `<div class="panel">${ks.map(k => `<fieldset><legend>${KIND[k]}: ${say[k]}</legend>${(k === "reading" && !w.diac ? [["", "احسبها خطأ"], ["?", "لا تحسبها: عامية أو محرّفة"]] : [["", "صواب"], ["x", "خطأ"], ["?", "لست متأكدًا"]]).map(([v, t]) => `<label><input type="radio" name="${k}" value="${v}" ${(w[k] || "") === v ? "checked" : ""}> ${t}</label>`).join("")}
    ${w[k] !== "x" ? "" : k === "irab" ? `<label>الصواب: <select name="irab_right"><option value="">لا أعرف</option>${[...about.functions, "غير ذلك"].filter(f => f !== w.func).map(f => `<option ${w.irab_right === f ? "selected" : ""}>${esc(f)}</option>`).join("")}</select></label>`
      : k === "clause" ? `<label>الصواب: <select name="clause_right"><option value="">لا أعرف</option>${[...(w.says ? [NO_CLAUSE] : []), ...about.clauses, "غير ذلك"].filter(f => f !== w.says).map(f => `<option ${w.clause_right === f ? "selected" : ""}>${esc(f)}</option>`).join("")}</select></label>`
      : `<label>الصواب: <input type="text" name="reading_right" maxlength="60" placeholder="اكتبها مشكولة إن شئت" value="${esc(w.reading_right || "")}"></label>`}</fieldset>`).join("")}<button class="btn quiet small" data-c>أغلق</button></div>`;
}
async function saveMarks(n) {
  const s = rv.open, p = s.pieces[n], marks = {};
  p.words.forEach((w, i) => { if (w.reading || w.irab || w.clause) marks[i] = Object.fromEntries(["reading", "irab", "clause", "reading_right", "irab_right", "clause_right"].filter(k => w[k]).map(k => [k, w[k]])); });
  Object.assign(s, await api("mark", {id: s.id, piece: n, marks, done: p.done})); drawSum();
}
function drawSum() {
  const s = rv.open, left = s.pieces.filter(p => !p.done).length, any = left < s.pieces.length;
  $("#sum").innerHTML = (any ? `<h3 class="t">${left ? "النتيجة حتى الآن" : "النتيجة"}</h3>${s.shown.length > 2 ? `<fieldset class="what"><legend>ماذا راجعت؟</legend>${s.shown.map(k => `<label><input type="checkbox" name="kind" value="${k}" ${s.kinds.includes(k) ? "checked" : ""} ${s.kinds.length === 1 && s.kinds[0] === k ? "disabled" : ""}> ${KIND[k]}</label>`).join("")}<small>ارفع العلامة عمّا لم تنظر فيه، فلا يُعدّ صوابًا وأنت لم تراجعه.</small></fieldset>` : ""}<div class="report"><div class="facts">${scores(s.score)}</div></div>${s.count > 1 && !s.old ? `<h3 class="t">دقة البرنامج في هذا الكتاب، من ${nSamples(s.count)} معًا</h3><div class="report"><div class="facts">${scores(s.total)}</div></div>` : ""}<p class="note">رأيت جواب البرنامج قبل أن تحكم، وهذا يميل بالنتيجة قليلًا إلى صالحه.</p>` : "")
    + (left ? `<p>${any ? `بقيت ${plural(left, "قطعة واحدة", "قطعتان", "قطع", "قطعة")}.` : "تظهر النتيجة هنا بعد أن تراجع قطعة واحدة على الأقل."}</p>` : "")
    + (any && !left ? `<h3 class="t">احفظ المراجعة</h3><p>صفحة تُفتح في أي متصفح. وإن أردت أن تساعدنا على تحسين القائف فأرسلها إلى <a href="mailto:${about.email}?subject=${encodeURIComponent("القائف: مراجعة عيّنة")}" dir="ltr">${esc(about.email)}</a>. نستعملها في اختبار البرنامج وتحسينه، ولا ننشرها. والبرنامج نفسه لا يرسل شيئًا.</p>
      <div class="row"><a class="btn" href="/export?review=${s.id}&as=full">احفظ المراجعة كاملة</a><a class="btn quiet" href="/export?review=${s.id}&as=light">احفظ النتيجة وحدها</a></div><p><small>«النتيجة وحدها» ليس فيها شيء من نص الكتاب، بل الدقة وأنواع الأخطاء، فلك أن تنشرها حيث شئت.</small></p>` : "")
    + `<div class="row"><button class="btn quiet" id="back">ارجع إلى عيّنات الكتاب</button></div>`;
  $$("[name=kind]").forEach(x => x.onchange = attempt(async () => { Object.assign(s, await api("count", {id: s.id, kinds: $$("[name=kind]:checked").map(i => i.value)})); drawSum(); $(`[name=kind][value=${x.value}]`)?.focus(); }));
  $("#back").onclick = () => { rv = {book: s.book, open: null}; reviewPage(); scrollTo(0, 0); };
}

const screens = {library, describe, compare, search, who, review: reviewPage, settings, about: aboutPage};
const route = () => { const r = location.hash.slice(1); return screens[r] ? r : "library"; };
function go() { const r = route(); $$("#side a").forEach(a => a.getAttribute("href") === "#" + r ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current")); screens[r](); document.title = ($("#view h2")?.textContent || "") + " | القائف"; scrollTo(0, 0); }
$(".skip").onclick = e => { e.preventDefault(); view.focus(); };
addEventListener("hashchange", go);
(async () => { about = await api("about"); await refresh(); go(); })().catch(e => say(e.message));
