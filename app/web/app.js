"use strict";
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => "&#" + c.charCodeAt(0) + ";");
const num = n => Number(n).toLocaleString("en");
const view = $("#view"), dlg = $("#dlg");
let state = {books: [], worker: {}, waiting: 0}, about = null, staged = [], uploads = null;
const picked = {describe: new Set(), a: new Set(), b: new Set(), search: new Set()};
const last = {};                                   // the last result of each screen stays until a new one

async function api(name, body, raw) {
  let r;
  try {
    r = await fetch("/api/" + name, body === undefined ? {} : {method: "POST", body: raw ? body : JSON.stringify(body), headers: raw || {}});
  } catch { throw new Error("انقطع الاتصال بالبرنامج. لعله أُغلق. افتحه من أيقونته مرة أخرى."); }
  const j = await r.json();
  if (!r.ok) throw new Error(j.error || "حدث خطأ.");
  return j;
}
const plural = (n, one, two, few, many) => n === 1 ? one : n === 2 ? two : num(n) + " " + (n % 100 >= 3 && n % 100 <= 10 ? few : n % 100 >= 11 ? many : one);
const nBooks = n => plural(n, "كتاب واحد", "كتابان", "كتب", "كتابًا").replace("كتاب واحد", n === 1 ? "كتاب واحد" : "كتاب");
const say = m => { dlg.innerHTML = `<h3>تنبيه</h3><p>${esc(m)}</p><div class="row"><button class="btn" value="ok">حسنًا</button></div>`; $("button", dlg).onclick = () => dlg.close(); dlg.open || dlg.showModal(); };
const attempt = f => async (...a) => { try { return await f(...a); } catch (e) { say(e.message); } };
function ask(title, text, yes, danger) {
  return new Promise(ok => {
    dlg.innerHTML = `<h3>${esc(title)}</h3><p>${esc(text)}</p><div class="row"><button class="btn ${danger ? "danger" : ""}" id="y">${esc(yes)}</button><button class="btn quiet" id="n">إلغاء</button></div>`;
    let v = false; $("#y").onclick = () => { v = true; dlg.close(); }; $("#n").onclick = () => dlg.close();
    dlg.onclose = () => { dlg.onclose = null; ok(v); }; dlg.showModal();
  });
}

// ---------------------------------------------------------------- the running analysis
function drawWork() {
  const w = state.worker, box = $("#work");
  box.hidden = !(w.running || state.waiting || w.error);
  if (box.hidden) return;
  const left = state.books.reduce((n, b) => n + b.words * (1 - b.done / b.passages), 0);
  const min = w.words_per_second ? Math.ceil(left / w.words_per_second / 60) : 0;
  const b = state.books.find(x => x.id === w.book);
  let t = w.error ? "توقف التحليل بسبب خطأ: " + w.error : w.loading ? "يستعد البرنامج للتحليل…"
    : w.running ? `يحلّل ${b ? "«" + b.title + "»" : "النصوص"}${min ? `، والباقي نحو ${min < 60 ? plural(min, "دقيقة", "دقيقتين", "دقائق", "دقيقة") : plural(Math.round(min / 60), "ساعة", "ساعتين", "ساعات", "ساعة")}` : ""}. يمكنك أن تغلق هذه الصفحة ويستمر التحليل.`
    : "التحليل متوقف. ما اكتمل منه محفوظ.";
  const total = state.books.reduce((n, b) => n + b.passages, 0);
  box.innerHTML = `<div><span>${esc(t)}</span><progress max="${total}" value="${total - state.waiting}"></progress></div>
    <button class="btn quiet small">${w.running ? "أوقف التحليل" : "تابع التحليل"}</button>`;
  $("button", box).onclick = attempt(async () => { await api("work", {run: !w.running}); setTimeout(refresh, 300); });
}
let sign = "";
async function refresh() {
  try { state = await api("state"); } catch { return; }
  drawWork();
  const s = JSON.stringify(state.books);
  if (s !== sign) { sign = s; if (route() === "library" && !dlg.open) drawBooks(); $$(".pick").forEach(p => p.redraw()); if (route() === "who") whoList(); }
}
setInterval(refresh, 2500);

// ---------------------------------------------------------------- library
function library() {
  view.innerHTML = `<h2>مكتبتي</h2><div class="drop" id="drop"></div><div id="staged"></div><div id="books"></div>`;
  drawDrop(); drawStaged(); drawBooks();
}
function drawDrop() {
  const d = $("#drop"); if (!d) return;
  d.classList.toggle("empty", !state.books.length && !staged.length);
  d.innerHTML = uploads ? `<p>يقرأ الملفات: ${num(uploads.done)} من ${num(uploads.total)}</p><progress max="${uploads.total}" value="${uploads.done}"></progress>`
    : `${state.books.length || staged.length ? "" : "<p>ابدأ بإضافة الكتب التي تريد دراستها</p>"}<p>اسحب الملفات إلى هنا، أو اخترها من جهازك: نص عادي، أو Word، أو EPUB، أو OpenITI.</p>
    <button class="btn" id="f">أضف ملفات</button> <button class="btn quiet" id="d">أضف مجلدًا كاملًا</button>
    <input type="file" id="ff" multiple hidden><input type="file" id="dd" webkitdirectory hidden>`;
  if (uploads) return;
  $("#f").onclick = () => $("#ff").click(); $("#d").onclick = () => $("#dd").click();
  $("#ff").onchange = e => upload([...e.target.files]);
  $("#dd").onchange = e => upload([...e.target.files].filter(f => !/(^|\/)[.~]|\.(yml|json|md|jpg|png|css)$/i.test(f.webkitRelativePath)));
}
for (const t of ["dragover", "dragleave", "drop"]) document.addEventListener(t, e => {
  if (![...(e.dataTransfer?.types || [])].includes("Files")) return;
  e.preventDefault(); $("#drop")?.classList.toggle("over", t === "dragover");
  if (t === "drop") dropped(e.dataTransfer);
});
async function dropped(dt) {
  const out = [], walk = async en => {
    if (en.isFile) out.push(await new Promise((a, b) => en.file(a, b)));
    else { const r = en.createReader(); for (;;) { const p = await new Promise((a, b) => r.readEntries(a, b)); if (!p.length) break; for (const x of p) await walk(x); } }
  };
  const es = [...dt.items].map(i => i.webkitGetAsEntry()).filter(Boolean);
  for (const e of es) await walk(e);
  if (route() !== "library") location.hash = "library";
  upload(out.filter(f => !/^[.~]/.test(f.name)));
}
async function upload(files) {
  if (!files.length || uploads) return;
  uploads = {done: 0, total: files.length}; drawDrop();
  for (const f of files) {
    try { staged.push(f.size > 200 * 2 ** 20 ? {name: f.name, error: "الملف أكبر من 200 ميغابايت."} : await api("upload", f, {"X-Name": encodeURIComponent(f.name)})); }
    catch (e) { staged.push({name: f.name, error: e.message}); }
    uploads.done++; drawDrop();
  }
  uploads = null; drawDrop(); drawStaged();
}
const genres = v => `<option value="">اختر…</option>` + about.genres.map(g => `<option ${g === v ? "selected" : ""}>${esc(g)}</option>`).join("");
function drawStaged() {
  const box = $("#staged"); if (!box) return;
  const good = staged.filter(s => s.id), bad = staged.filter(s => !s.id);
  if (!staged.length) { box.innerHTML = ""; return; }
  box.innerHTML = `<h3 class="t">راجع بيانات الكتب ثم أضفها</h3>` + (bad.length ? `<p class="warnbox">لم نستطع إضافة: ${bad.map(b => `«${esc(b.name)}»: ${esc(b.error)}`).join("<br>")}</p>` : "")
    + (good.length ? `${good.length > 1 ? `<div class="row">اجعل للكتب كلها: <select id="ag" style="width:200px" aria-label="الجنس الأدبي للكتب كلها">${genres("")}</select><input type="text" id="aa" style="width:200px" placeholder="المؤلف" aria-label="مؤلف الكتب كلها"><button class="btn quiet small" id="ap">طبّق</button></div>` : ""}
    <div class="scroll"><table class="edit"><thead><tr><th>العنوان</th><th>المؤلف</th><th>الجنس الأدبي</th><th>وفاته (هـ)</th><th>المصدر أو الطبعة</th><th>النسبة</th><th></th></tr></thead><tbody>${good.map(s => `<tr data-id="${s.id}">
    <td style="width:24%"><input type="text" name="title" aria-label="العنوان" value="${esc(s.title)}"><small>${num(s.words)} كلمة${s.verses ? `، ${num(s.verses)} سطر شعر` : ""}</small><div class="bad">${esc(s.problem || "")}</div></td>
    <td style="width:18%"><input type="text" name="author" aria-label="المؤلف" value="${esc(s.author)}"></td><td style="width:17%"><select name="genre" aria-label="الجنس الأدبي">${genres(s.genre)}</select></td>
    <td style="width:9%"><input type="text" name="death" aria-label="سنة الوفاة" inputmode="numeric" value="${esc(s.death ?? "")}"></td><td><input type="text" name="source" aria-label="المصدر" value="${esc(s.source)}"></td>
    <td><label><input type="checkbox" name="disputed" ${s.disputed ? "checked" : ""}> مختلف فيها</label></td><td><button class="btn quiet small" data-x="${s.id}">استبعد</button></td></tr>`).join("")}</tbody></table></div>` : "")
    + `<div class="row">${good.length ? `<button class="btn" id="go">أضف إلى المكتبة</button>` : ""}<button class="btn quiet" id="no">${good.length ? "إلغاء" : "إخفاء"}</button></div>`;
  $$("[data-id]", box).forEach(tr => tr.oninput = () => read(tr));
  $("#ap")?.addEventListener("click", () => { good.forEach(s => { if ($("#ag").value) s.genre = $("#ag").value; if ($("#aa").value.trim()) s.author = $("#aa").value.trim(); }); drawStaged(); });
  $$("[data-x]", box).forEach(b => b.onclick = () => { api("discard", {ids: [b.dataset.x]}); staged = staged.filter(s => s.id !== b.dataset.x); drawStaged(); drawDrop(); });
  $("#no").onclick = () => { api("discard", {ids: good.map(s => s.id)}); staged = []; drawStaged(); drawDrop(); };
  if (good.length) $("#go").onclick = attempt(async e => {
    e.target.disabled = true;
    const r = await api("add", {books: good.map(({problem, ...s}) => s)}).finally(() => e.target.disabled = false);
    for (const x of r.added) { const s = staged.find(s => s.id === x.id); if (x.error) s.problem = x.error; else staged = staged.filter(t => t !== s); }
    staged = staged.filter(s => s.id); drawStaged(); await refresh(); drawDrop();
  });
}
function read(tr) {
  const s = staged.find(s => s.id === tr.dataset.id);
  $$("[name]", tr).forEach(i => s[i.name] = i.type === "checkbox" ? i.checked : i.value);
}
function drawBooks() {
  const box = $("#books"); if (!box) return;
  if (!state.books.length) { box.innerHTML = ""; return; }
  const top = Math.max(...state.books.map(b => b.words)), words = state.books.reduce((n, b) => n + b.words, 0);
  box.innerHTML = `<p class="lede">${nBooks(state.books.length)}، ${num(words)} كلمة</p><div class="scroll"><table class="lib"><thead><tr><th>الكتاب</th><th>الجنس الأدبي</th><th>الطول</th><th>التحليل</th><th></th></tr></thead><tbody>`
    + state.books.map(b => `<tr><td><b>${esc(b.title)}</b>${esc(b.author || "مؤلف غير مذكور")}${b.death ? ` (ت ${b.death}هـ)` : ""}${b.disputed ? ` <span class="tag">نسبته مختلف فيها</span>` : ""}</td>
    <td>${esc(b.genre)}</td><td class="len">${num(b.words)}<span class="bar"><i style="width:${100 * b.words / top}%"></i></span>${b.thin ? `<span class="tag">قصير: نتائجه إشارات فقط</span>` : ""}</td>
    <td>${b.done === b.passages ? "اكتمل" : Math.floor(100 * b.done / b.passages) + "٪"}</td>
    <td class="acts"><button class="btn quiet small" data-e="${b.id}">عدّل</button> <button class="btn danger small" data-r="${b.id}">احذف</button></td></tr>`).join("") + "</tbody></table></div>";
  $$("[data-r]", box).forEach(x => x.onclick = attempt(async () => {
    const b = state.books.find(b => b.id == x.dataset.r);
    if (await ask(`حذف «${b.title}»`, "يُحذف الكتاب وتحليله من مكتبة البرنامج. الملف الأصلي على جهازك يبقى كما هو.", "احذف الكتاب", true)) {
      await api("remove", {book: b.id}); Object.values(picked).forEach(p => p.delete(b.id)); refresh();
    }}));
  $$("[data-e]", box).forEach(x => x.onclick = () => edit(state.books.find(b => b.id == x.dataset.e)));
}
function edit(b) {
  const f = (n, l, v) => `<label class="field"><span>${l}</span><input type="text" name="${n}" value="${esc(v ?? "")}"></label>`;
  dlg.innerHTML = `<h3>بيانات الكتاب</h3><form>${f("title", "العنوان", b.title)}${f("author", "المؤلف", b.author)}<label class="field"><span>الجنس الأدبي</span><select name="genre">${genres(b.genre)}</select></label>
    ${f("death", "سنة وفاة المؤلف (هـ)", b.death)}${f("source", "المصدر أو الطبعة", b.source)}<label><input type="checkbox" name="disputed" ${b.disputed ? "checked" : ""}> نسبته إلى المؤلف مختلف فيها</label>
    <p class="tag" id="ep"></p><div class="row"><button class="btn">احفظ</button><button type="button" class="btn quiet">إلغاء</button></div></form>`;
  $("[type=button]", dlg).onclick = () => dlg.close();
  $("form", dlg).onsubmit = async e => {
    e.preventDefault(); const q = {book: b.id};
    $$("[name]", dlg).forEach(i => q[i.name] = i.type === "checkbox" ? i.checked : i.value);
    try { await api("update", q); dlg.close(); refresh(); } catch (err) { $("#ep").textContent = err.message; }
  };
  dlg.showModal();
}

// ---------------------------------------------------------------- choosing books
function picker(title, set, side, other, changed = () => {}) {
  const el = document.createElement("div"); el.className = "pick s" + side;
  el.innerHTML = `<header><b>${esc(title)}</b><input type="search" placeholder="ابحث عن كتاب أو مؤلف" aria-label="ابحث عن كتاب أو مؤلف"></header><div class="list"></div>`;
  const list = $(".list", el), find = $("input", el);
  el.redraw = () => {
    const q = find.value.trim(), by = new Map(), at = list.scrollTop;
    for (const b of state.books) if (!q || (b.title + " " + b.author).includes(q)) by.set(b.author, [...(by.get(b.author) || []), b]);
    list.innerHTML = by.size ? [...by].map(([a, bs]) => {
      const free = bs.filter(b => b.done === b.passages && !other?.has(b.id)), all = free.length && free.every(b => set.has(b.id));
      return `<label class="au ${free.length ? "" : "off"}"><input type="checkbox" data-a="${esc(a)}" ${all ? "checked" : ""} ${free.length ? "" : "disabled"}>${esc(a || "مؤلف غير مذكور")}</label>`
        + bs.map(b => { const off = b.done < b.passages || other?.has(b.id);
          return `<label class="bk ${off ? "off" : ""}"><input type="checkbox" data-b="${b.id}" ${set.has(b.id) ? "checked" : ""} ${off ? "disabled" : ""}>${esc(b.title)}<small>${b.done < b.passages ? "لم يكتمل تحليله" : esc(b.genre)}</small></label>`; }).join("");
    }).join("") : `<p>${state.books.length ? "لا كتاب بهذا الاسم." : `مكتبتك فارغة. <a href="#library">أضف كتبًا</a>`}</p>`;
    list.scrollTop = at;
  };
  list.onchange = e => {
    const t = e.target;
    if (t.dataset.b) set[t.checked ? "add" : "delete"](+t.dataset.b);
    else state.books.filter(b => b.author === t.dataset.a && b.done === b.passages && !other?.has(b.id)).forEach(b => set[t.checked ? "add" : "delete"](b.id));
    $$(".pick").forEach(p => p.redraw()); changed();
  };
  find.oninput = el.redraw; el.redraw();
  return el;
}

// ---------------------------------------------------------------- the four functions
async function run(screen, q) {
  const out = $("#out"), btn = $("#go");
  btn.disabled = true; out.innerHTML = `<p role="status">يحسب…</p>`;
  try {
    const {job} = await api("run", q);
    for (;;) {
      const j = await api("job?job=" + job);
      if (j.done) {
        last[screen] = j.error ? `<div class="report"><p class="warn">${j.error.map(esc).join("<br>")}</p></div>`
          : `<div class="row noprint"><a class="btn quiet small" href="/export?job=${job}&as=html">احفظ التقرير (صفحة)</a><a class="btn quiet small" href="/export?job=${job}&as=csv">احفظ الأرقام (جدول لإكسل)</a><button class="btn quiet small" id="pr">احفظ PDF أو اطبع</button></div><article class="report">${j.html}</article>`;
        break;
      }
      if (j.progress && route() === screen) $("#out").innerHTML = `<p role="status">يجرّب كتب مكتبتك: ${j.progress[0]} من ${j.progress[1]}</p><progress max="${j.progress[1]}" value="${j.progress[0]}"></progress>`;
      await new Promise(r => setTimeout(r, 400));
    }
  } catch (e) { last[screen] = `<div class="report"><p class="warn">${esc(e.message)}</p></div>`; }
  if (route() === screen) { showLast(screen); if ($("#go")) $("#go").disabled = false; }
}
function showLast(s) { $("#out").innerHTML = last[s] || ""; const p = $("#pr"); if (p) p.onclick = () => {
  const was = document.title;                      // the browser names the PDF after the page's title
  document.title = $(".report h2")?.textContent.replace(/[\\/:*?"<>|]/g, "") || was;
  addEventListener("afterprint", () => document.title = was, {once: true}); print();
}; }

function describe() {
  view.innerHTML = `<div class="noprint"><h2>وصف الأسلوب</h2><p class="lede">اختر كتابًا، أو كتب مؤلف كلها، لترى مفرداته وأوزانه وتراكيبه وما يميزه عن بقية مكتبتك.</p><div id="p" style="max-width:640px"></div><div class="row"><button class="btn" id="go">صف الأسلوب</button></div></div><div id="out"></div>`;
  const ok = () => $("#go").disabled = !picked.describe.size;
  $("#p").append(picker("الكتب", picked.describe, 0, null, ok)); ok();
  $("#go").onclick = () => run("describe", {kind: "describe", books: [...picked.describe]}); showLast("describe");
}
function compare() {
  view.innerHTML = `<div class="noprint"><h2>مقارنة</h2><p class="lede">ضع كتب المؤلف الأول في طرف وكتب الثاني في الطرف الآخر. كلما زادت الكتب في كل طرف كانت النتيجة أوثق.</p><div class="two" id="p"></div><div class="row"><button class="btn" id="go">قارن</button></div></div><div id="out"></div>`;
  const ok = () => $("#go").disabled = !picked.a.size || !picked.b.size;
  $("#p").append(picker("الطرف الأول", picked.a, 0, picked.b, ok), picker("الطرف الثاني", picked.b, 1, picked.a, ok)); ok();
  $("#go").onclick = () => run("compare", {kind: "compare", a: [...picked.a], b: [...picked.b]}); showLast("compare");
}
const BY = {word: ["الكلمة كما كُتبت", "مثل: استعجل"], lemma: ["الكلمة بكل صورها", "مثل: كتاب، فتجد: الكتابُ وكتابه وكتب"], root: ["الجذر", "مثل: ع ل م"], wazn: ["الوزن", "مثل: استفعل"], function: ["الوظيفة النحوية", ""]};
let sq = {by: "lemma", query: "", also_by: "function", also: ""};
function search() {
  const kinds = v => Object.entries(BY).map(([k, [n]]) => `<option value="${k}" ${v === k ? "selected" : ""}>${n}</option>`).join("");
  view.innerHTML = `<div class="noprint"><h2>بحث</h2><p class="lede">ابحث في كتب مكتبتك بالكلمة أو الجذر أو الوزن أو الإعراب. الحركات اختيارية: إن كتبتها التزم البحث بها.</p>
    <form><div class="form"><select name="by" aria-label="ابحث بـ">${kinds(sq.by)}</select><span id="q1"></span><button class="btn" id="go">ابحث</button>
    <select name="also_by" aria-label="شرط ثانٍ">${kinds(sq.also_by)}</select><span id="q2"></span><small>شرط ثانٍ على الكلمة نفسها (اختياري)</small></div></form>
    <details style="margin-top:16px;max-width:640px"><summary>ابحث في كتب بعينها</summary><div id="p" style="margin-top:10px"></div></details></div><div id="out"></div>`;
  const field = (box, name, by) => {
    $(box).innerHTML = by === "function" ? `<select name="${name}" aria-label="الوظيفة"><option value="">اختر…</option>${about.functions.map(f => `<option ${sq[name] === f ? "selected" : ""}>${esc(f)}</option>`).join("")}</select>`
      : `<input type="text" name="${name}" aria-label="ما تبحث عنه" placeholder="${BY[by][1]}" value="${esc(sq[name])}">`;
  };
  field("#q1", "query", sq.by); field("#q2", "also", sq.also_by);
  const form = $("form", view);
  form.onchange = form.oninput = e => { const n = e.target.name, was = sq[n]; sq[n] = e.target.value;
    if (n === "by" && was !== sq.by) { sq.query = ""; field("#q1", "query", sq.by); } if (n === "also_by" && was !== sq.also_by) { sq.also = ""; field("#q2", "also", sq.also_by); } };
  form.onsubmit = e => { e.preventDefault(); run("search", {kind: "search", ...sq, books: [...picked.search]}); };
  $("#p").append(picker("اختر الكتب (وإن لم تختر بحث في الكل)", picked.search, 0)); showLast("search");
}
let whoBook = "";
function who() {
  view.innerHTML = `<div class="noprint"><h2>من الكاتب؟</h2><p class="lede">اختر نصًّا في مكتبتك لا تعرف صاحبه، أو تشك في نسبته، ليقارنه البرنامج بكتّاب مكتبتك.</p>
    <select id="b" style="max-width:480px" aria-label="النص"></select><div id="c"></div><div class="row"><button class="btn" id="go" disabled>من كتبه؟</button></div></div><div id="out"></div>`;
  $("#b").onchange = e => { whoBook = e.target.value; checks(); };
  $("#go").onclick = () => run("who", {kind: "who", book: whoBook}); whoList(); showLast("who");
}
function whoList() {
  if (!$("#b")) return;
  $("#b").innerHTML = `<option value="">اختر النص…</option>` + state.books.map(b => `<option value="${b.id}" ${b.id == whoBook ? "selected" : ""}>${esc(b.title)}${b.author ? "، " + esc(b.author) : ""}</option>`).join("");
  checks();
}
const checks = attempt(async () => {
  if (!whoBook) { $("#c").innerHTML = ""; $("#go").disabled = true; return; }
  const r = await api("ready?book=" + whoBook); if (!$("#c")) return;
  $("#c").innerHTML = `<p><b>${r.ok ? "الشروط مكتملة." : "لا يجيب البرنامج عن هذا السؤال حتى تكتمل الشروط:"}</b></p><ul class="checks">${r.checks.map(([ok, t]) => `<li class="${ok ? "" : "no"}"><b>${ok ? "✓" : "✗"}</b>${esc(t)}</li>`).join("")}</ul>${r.ok ? `<p>المرشحون: ${esc(r.candidates.join("، "))}</p>` : ""}`;
  $("#go").disabled = !r.ok;
});

// ---------------------------------------------------------------- settings and about
function settings() {
  const m = about.memory_mb;
  view.innerHTML = `<h2>الإعدادات</h2><div class="prose"><h3>الذاكرة</h3><p>أكثر ما يستعمله البرنامج من ذاكرة جهازك (وفيه ${num(about.memory_total)} ميغابايت). خفّضه إن كان جهازك يبطؤ والبرنامج يعمل. الحد الأدنى ${num(about.memory_min)}. الحد لا يغيّر النتائج، وقد يبطئ التحليل.</p>
    <form><p><label><input type="radio" name="m" value="0" ${m ? "" : "checked"}> تلقائي: نصف ذاكرة الجهاز</label></p>
    <p><label><input type="radio" name="m" value="1" ${m ? "checked" : ""}> لا يزيد على</label> <input type="number" id="mb" style="width:130px" min="${about.memory_min}" step="100" value="${m || about.memory_limit}" aria-label="الحد بالميغابايت"> ميغابايت</p>
    <div class="row"><button class="btn">احفظ</button><span id="ok" role="status"></span></div></form>
    <h3>مكان المكتبة</h3><p>كتبك وتحليلها محفوظة على جهازك وحده، في هذا المجلد:</p><p dir="ltr" style="text-align:right"><code>${esc(about.folder)}</code></p><p>انسخه لتحتفظ بنسخة احتياطية.</p></div>`;
  $("#mb").onfocus = () => $("[value='1']").checked = true;
  $("form").onsubmit = attempt(async e => { e.preventDefault(); $("#ok").textContent = ""; about = await api("settings", {memory_mb: $("[name=m]:checked").value === "1" ? $("#mb").value : 0}); $("#ok").textContent = "حُفظ. يسري عند تشغيل التحليل."; });
}
function aboutPage() {
  view.innerHTML = `<h2>عن البرنامج</h2><div class="prose"><img src="logo.svg" alt="القائف: المحلل الأسلوبي الإحصائي" style="width:330px;display:block;margin:14px 0"><p>القائف في كتب اللغة من يعرف الآثار ويتبعها، ويعرف شبه الرجل بأخيه وأبيه. وهذا البرنامج يتتبع آثار الكتّاب في أساليبهم. الإصدار ${esc(about.version)}. يعمل على جهازك كله، ولا يرسل نصوصك إلى أي مكان.</p>
    <h3>حدود هذا الإصدار</h3><p>الصرف والإعراب من عمل البرنامج وفيهما أخطاء: يصيب في وظيفة الكلمة في نحو 9 من كل 10 كلمات. الشعر يُعامل معاملة النثر، فلا وزن ولا قافية. لوزن الشعر استعن بموقع الفراهيدي (faraheedy.com) لمختار سيّد صالح.</p>
    <h3>الرخص</h3><p>شيفرة البرنامج حرة برخصة GPL الإصدار 2 أو ما بعده. <b>أما نماذج الصرف والإعراب المرفقة فللاستعمال غير التجاري وحده</b> (CC BY-NC-SA 4.0).</p>
    <h3>من عمل غيرنا</h3><p>اعتمد البرنامج على: معجم CALIMA وأدوات CAMeL (جامعة نيويورك أبوظبي)، ومعجم لين برقمنة Perseus، وقواميس Arramooz ومدوّنة تشكيلة لطه زروقي، والمدونة القرآنية (corpus.quran.com)، ومدوّنة MASAQ لإعراب القرآن، وإعراب محمد محيي الدين عبد الحميد لألفية ابن مالك، ونصوص OpenITI. والخطان: الأميري لخالد حسني، وIBM Plex Sans Arabic.</p>
    <p><a href="licences.html" target="_blank">نصوص الرخص</a>، <a href="https://github.com/Sentoss/Arabic-Stylometrics-Analyzer" target="_blank" rel="noopener">الشيفرة على GitHub</a></p></div>`;
}
$("#quit").onclick = attempt(async () => {
  if (!await ask("إغلاق البرنامج", state.worker.running ? "يتوقف التحليل الآن، ويكمل من حيث وقف حين تفتح البرنامج." : "مكتبتك وتحليلها محفوظة.", "أغلق البرنامج")) return;
  await api("quit", {}); document.body.innerHTML = `<div class="bye"><h2>أُغلق البرنامج</h2><p>يمكنك إغلاق هذه الصفحة.</p></div>`;
  for (let i = setInterval(() => {}); i > 0; i--) clearInterval(i);
});

const screens = {library, describe, compare, search, who, settings, about: aboutPage};
const route = () => { const r = location.hash.slice(1); return screens[r] ? r : "library"; };
function go() { const r = route(); $$("#side a").forEach(a => a.getAttribute("href") === "#" + r ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current")); screens[r](); scrollTo(0, 0); }
addEventListener("hashchange", go);
(async () => { about = await api("about"); await refresh(); go(); })().catch(e => say(e.message));
