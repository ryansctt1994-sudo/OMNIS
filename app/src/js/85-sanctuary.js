/* SANCTUARY · the Interior Cathedral (v0.6). Six chambers over one private vault (80-vault-engine.js).
   The vault lives only in this closure's memory. Nothing here writes to the graph, to browser storage, to the URL or to
   the network; nothing here is passed to ORACULUM, the Choir or Correspondentia. It leaves the page only when the person
   exports it. Everything a person writes is escaped before it touches HTML, or set as plain text. */
(function () {
  "use strict";
  const { G, $, $$, esc } = LUX;
  const SA = G.sanctuary;
  const knows = (type, id) => (type === "passage" ? LUX.extract.has(id) : LUX.node.has(id));
  const V = window.LUX_VAULT({ knows });
  const CH = new Map(SA.chambers.map((c) => [c.id, c]));
  const st = { chamber: "chronicle", editing: null, q: "", draftAssoc: [], confirm: null, pendingImport: null };
  // Drafts are keyed by the editor they belong to and live in this closure only.
  const drafts = new Map(), selection = new Map();
  const fieldIds = ["ent-title", "ent-body", "ent-tags", "ent-stage", "ent-theme"];
  let currentEditor = null, baseline = new Map();
  const entryKey = () => `entry:${st.chamber}:${st.editing || "new"}`;
  const bookmarkKey = (id) => "bookmark:" + id;
  const fields = () => Object.fromEntries(fieldIds.filter((id) => $("#" + id)).map((id) => [id, $("#" + id).value]));
  const entryDraft = () => ({ fields: fields(), associations: st.draftAssoc.map((a) => ({ ...a })) });
  function track(key, value) {
    if (JSON.stringify(value) === baseline.get(key)) drafts.delete(key);
    else drafts.set(key, value);
  }
  function capture() {
    if (currentEditor) track(currentEditor, entryDraft());
    $$("[data-bmnote]", $("#sanct-chamber")).forEach((t) => track(bookmarkKey(t.dataset.bmnote), t.value));
  }
  function bindDrafts(c) {
    baseline = new Map();
    currentEditor = c.kind ? entryKey() : null;
    if (currentEditor) {
      baseline.set(currentEditor, JSON.stringify(entryDraft()));
      const saved = drafts.get(currentEditor);
      if (saved) {
        for (const [id, value] of Object.entries(saved.fields)) $("#" + id).value = value;
        st.draftAssoc = saved.associations.map((a) => ({ ...a }));
      }
    }
    $$("[data-bmnote]").forEach((t) => {
      const key = bookmarkKey(t.dataset.bmnote);
      baseline.set(key, JSON.stringify(t.value));
      if (drafts.has(key)) t.value = drafts.get(key);
    });
  }
  function resetDrafts() {
    drafts.clear(); selection.clear(); st.editing = null; st.draftAssoc = []; st.draftAssocFor = null;
  }
  const day = (iso) => iso.slice(0, 10);
  const when = (iso) => iso.slice(0, 16).replace("T", " ") + " UTC";
  const xbtn = (xid) => { const x = LUX.extract.get(xid); return x ? `<button class="loc" data-extract="${esc(xid)}">${esc(LUX.source.get(x.source).title)} · ${esc(x.locator)}</button>` : ""; };
  const nodeBtn = (id) => (LUX.node.has(id) ? `<button class="tag" data-node="${esc(id)}">${esc(LUX.node.get(id).label)}</button>` : "");
  const wire = (root) => {
    $$("[data-extract]", root).forEach((b) => (b.onclick = () => LUX.inspect(b.dataset.extract)));
    $$("[data-node]", root).forEach((b) => (b.onclick = () => LUX.openNode(b.dataset.node)));
  };
  const say = (msg) => { const t = $("#vault-msg"); if (t) t.textContent = msg; };

  // ---------------------------------------------------------------- frame: header, vault bar, chamber switcher
  $("#sanctuary-body").innerHTML = `
    <header class="axhead"><p class="eyebrow">Sphere II · Interior Cathedral</p><h2>Sanctuary</h2>
      <p class="lede">A private place to reflect on what you read here. The Sacred Library is shared knowledge; what you write in the Sanctuary is yours, and it stays apart from the library.</p></header>
    <section class="vaultbar" aria-label="Your private vault">
      <div class="vstat"><b id="vault-status" role="status" aria-live="polite"></b>
        <details class="privacy" id="vault-privacy"><summary>Where your writing goes</summary>
          <p>${esc(SA.privacy.statement)}</p><p><b>${esc(SA.privacy.export)}</b></p><p>${esc(SA.privacy.deletion)}</p></details></div>
      <div class="row vbtns">
        <button class="btn" type="button" id="vault-export">Export vault</button>
        <button class="btn quiet" type="button" id="vault-import-btn">Import vault</button>
        <input type="file" id="vault-file" accept="application/json,.json" hidden>
        <button class="btn quiet" type="button" id="vault-text-btn">Copy or paste as text</button>
        <button class="btn quiet" type="button" id="vault-clear">Clear vault</button>
      </div>
      <button class="btn quiet" type="button" id="vault-confirm-file" hidden>Confirm I have the downloaded file</button>
      <p class="note" id="vault-msg" role="status" aria-live="polite"></p>
      <div id="vault-dialog"></div>
    </section>
    <nav class="sanctnav" aria-label="Sanctuary chambers"><div class="chambers">${SA.chambers.map((c) =>
      `<a href="#sanctuary/${esc(c.id)}" data-chamber="${esc(c.id)}"><b>${esc(c.label)}</b><small>${esc(c.sub)}</small></a>`).join("")}</div></nav>
    <div id="sanct-chamber"></div>
    <div id="quiet" hidden></div>`;

  function status() {
    const b = V.listBookmarks().length, n = V.size - b;
    $("#vault-status").textContent = `In this page's memory only · ${n} ${n === 1 ? "entry" : "entries"} · ${b} ${b === 1 ? "bookmark" : "bookmarks"}${V.dirty ? " · backup unconfirmed" : ""}`;
    $("#vault-status").classList.toggle("dirty", V.dirty);
  }
  // leaving with unexported writing: the browser asks first. Nothing is saved on the way out.
  addEventListener("beforeunload", (e) => { capture(); if (V.dirty || drafts.size) { e.preventDefault(); e.returnValue = ""; } });

  // ---------------------------------------------------------------- export and import
  const fileName = () => `lux-ordo-sanctuary-${day(new Date().toISOString())}.json`;
  $("#vault-export").onclick = () => {
    if (!V.size) { say("The vault is empty. There is nothing to export."); return; }
    if (!LUX.canSave) { textDialog(); return; }
    const confirm = $("#vault-confirm-file");
    confirm.hidden = true;
    try {
      const at = new Date().toISOString();
      const text = V.exportText(at);
      LUX.saveFile(fileName(), text);
      capture();
      say(`Download requested for ${fileName()}. ${SA.privacy.export}${drafts.size ? " Unsubmitted drafts are excluded." : ""}`);
      confirm.hidden = false;
      confirm.onclick = () => {
        if (V.exportText(at) !== text) {
          say("The vault changed after this download request. Export again to back up the current vault.");
        } else {
          V.markSaved(); status(); capture();
          say("You confirmed the downloaded file." + (drafts.size ? " Unsubmitted drafts are still only in this page." : ""));
        }
        confirm.hidden = true;
        confirm.onclick = null;
      };
    } catch {
      say("The download could not be initiated. You can copy the vault as text.");
    }
  };
  function clearFileConfirmation() {
    $("#vault-confirm-file").hidden = true;
    $("#vault-confirm-file").onclick = null;
  }
  $("#vault-import-btn").onclick = () => $("#vault-file").click();
  $("#vault-file").onchange = (e) => {
    const f = e.target.files && e.target.files[0]; e.target.value = "";
    if (!f) return;
    if (f.size > V.LIMITS.file_bytes) { importResult({ ok: false, error: `The file is larger than ${V.LIMITS.file_bytes / 1024 / 1024} MB.` }); return; }
    const r = new FileReader();
    r.onload = () => importResult(V.parse(String(r.result)));
    r.onerror = () => importResult({ ok: false, error: "The file could not be read." });
    r.readAsText(f);
  };
  function importResult(res) {
    const box = $("#vault-dialog");
    if (!res.ok) { st.pendingImport = null; box.innerHTML = `<div class="vdlg bad" role="alert"><p><b>Not imported.</b> ${esc(res.error)}</p><p class="note">Your current vault is unchanged.</p><button class="btn quiet" type="button" data-vclose>Close</button></div>`; wireDlg(); return; }
    st.pendingImport = res;

    box.innerHTML = `<div class="vdlg" role="dialog" aria-label="Import vault">
      <p><b>${res.entries.length} ${res.entries.length === 1 ? "entry" : "entries"} and ${res.bookmarks.length} ${res.bookmarks.length === 1 ? "bookmark" : "bookmarks"} can be imported.</b></p>
      ${res.rejected.length ? `<p>${res.rejected.length} ${res.rejected.length === 1 ? "record was" : "records were"} rejected and will not be imported:</p>
        <ul class="rej">${res.rejected.slice(0, 20).map((r) => `<li>${esc(r.kind)} ${r.index + 1}: ${esc(r.reason)}</li>`).join("")}${res.rejected.length > 20 ? `<li>… and ${res.rejected.length - 20} more</li>` : ""}</ul>` : ""}
      ${res.warnings.length ? `<ul class="warn">${res.warnings.slice(0, 20).map((w) => `<li>${esc(w)}</li>`).join("")}</ul>` : ""}
      <p class="note">Importing replaces the current vault and discards all unsubmitted drafts.</p>
      <div class="row"><button class="btn" type="button" id="vault-import-go">Replace and import</button><button class="btn quiet" type="button" data-vclose>Cancel</button></div></div>`;
    $("#vault-import-go").onclick = () => {
      const n = V.load(st.pendingImport); st.pendingImport = null; resetDrafts(); clearFileConfirmation();
      box.innerHTML = ""; status(); render(false); say(`Imported ${n.entries} entries and ${n.bookmarks} bookmarks into this page's memory.`);
    };
    wireDlg();
  }
  function textDialog() {
    capture();
    const box = $("#vault-dialog");
    box.innerHTML = `<div class="vdlg" role="dialog" aria-label="Vault as text">
      <p class="note">${esc(SA.privacy.export)} Anywhere you paste it can read it. Unsubmitted drafts are excluded.</p>
      <label class="lbl" for="vault-text">Vault as JSON</label>
      <textarea id="vault-text" class="json" spellcheck="false"></textarea>
      <div class="row"><button class="btn quiet" type="button" id="vault-copy">Copy</button>
        <button class="btn quiet" type="button" id="vault-paste-go">Import the text above</button>
        <button class="btn quiet" type="button" data-vclose>Close</button></div></div>`;
    const ta = $("#vault-text"); ta.value = V.size ? V.exportText() : "";
    $("#vault-copy").onclick = () => {
      const ok = () => say("Copied. The copy is not encrypted.");
      const fb = () => { ta.focus(); ta.select(); say("Selected. Press Ctrl+C or ⌘C to copy."); };
      try { navigator.clipboard.writeText(ta.value).then(ok, fb); } catch (e) { fb(); }
    };
    $("#vault-paste-go").onclick = () => importResult(V.parse(ta.value));
    wireDlg();
  }
  const wireDlg = () => $$("#vault-dialog [data-vclose]").forEach((b) => (b.onclick = () => { $("#vault-dialog").innerHTML = ""; st.pendingImport = null; }));
  $("#vault-text-btn").onclick = textDialog;
  $("#vault-clear").onclick = () => {
    const box = $("#vault-dialog");
    capture();
    if (!V.size && !drafts.size) { say("The vault is already empty."); return; }
    box.innerHTML = `<div class="vdlg" role="alertdialog" aria-label="Clear vault"><p><b>Clear everything in the Sanctuary?</b> ${V.dirty ? "Your current backup is unconfirmed. " : ""}This discards all unsubmitted drafts. Files you exported earlier are not affected.</p>
      <div class="row"><button class="btn danger" type="button" id="vault-clear-go">Clear</button><button class="btn quiet" type="button" data-vclose>Keep</button></div></div>`;
    $("#vault-clear-go").onclick = () => { V.clear(); resetDrafts(); clearFileConfirmation(); box.innerHTML = ""; status(); render(false); say("Cleared from this page's memory."); };
    wireDlg();
  };

  // ---------------------------------------------------------------- chamber header: what it is, and what in the library describes it
  function head(c) {
    return `<header class="chead"><h3>${esc(c.label)}</h3><p>${esc(c.about)}</p>
      <p class="srcs"><span class="lbl">In the library</span> ${c.nodes.map(nodeBtn).join(" ")} ${c.extracts.map(xbtn).join(" ")}</p></header>`;
  }
  const prompt = (text) => `<p class="prompt"><span class="ed">${esc(SA.prompts_label)}</span>${esc(text)}</p>`;

  // ---------------------------------------------------------------- entry chambers: chronicle, dreams, the Great Work, PENIEL
  function entryChamber(c) {
    const kind = c.kind, cur = st.editing ? V.get(st.editing) : null;
    if (cur && cur.kind !== kind) st.editing = null;
    const e = st.editing ? cur : null;
    let extra = "", above = "";
    if (kind === "work") {
      above = `<div class="stages">${SA.great_work.map((s) => {
        const x = LUX.extract.get(s.extract);
        return `<article class="stage" data-stage="${esc(s.id)}"><h4>${esc(x.text.split(/\s+—\s+/)[0])}</h4>
          <p class="names"><span>${esc(s.proposal_label)} <small>proposal</small></span>${s.brief_label !== s.proposal_label ? `<span>${esc(s.brief_label)} <small>v0.6 brief</small></span>` : ""}</p>
          ${prompt(s.prompt)}<p>${xbtn(s.extract)}</p><button class="btn quiet" type="button" data-usestage="${esc(s.id)}">Write with this theme</button></article>`; }).join("")}</div>
        <p class="note">${esc(SA.great_work_note)} The themes are shown in the proposal's order; you may use any, in any order, or none.</p>`;
      extra = `<label class="lbl" for="ent-stage">Theme (optional)</label><select id="ent-stage"><option value="">No theme</option>${SA.great_work.map((s) =>
        `<option value="${esc(s.id)}" ${e && e.stage === s.id ? "selected" : ""}>${esc(s.id[0].toUpperCase() + s.id.slice(1))}</option>`).join("")}</select>`;
    }
    if (kind === "peniel") {
      const gates = LUX.extract.get("sym:readme:6");
      above = `<div class="stages">${SA.peniel.map((t) => `<article class="stage" data-theme="${esc(t.id)}"><h4>${esc(t.label)}</h4>${prompt(t.prompt)}
          <div class="row"><button class="btn quiet" type="button" data-usetheme="${esc(t.id)}">Write about this</button>
          <button class="btn quiet" type="button" data-choir="${esc(t.id)}">Read “${esc(t.id)}” through the Choir</button></div></article>`).join("")}</div>
        <p class="note">The Choir button sends only the word, never your writing.</p>
        <details class="gates"><summary>The six gates, in the README's own words</summary><blockquote class="q">${esc(gates.text)}</blockquote><p>${xbtn("sym:readme:6")}</p><p class="note">${esc(SA.peniel_note)}</p></details>`;
      extra = `<label class="lbl" for="ent-theme">Theme (optional)</label><select id="ent-theme"><option value="">No theme</option>${SA.peniel.map((t) =>
        `<option value="${esc(t.id)}" ${e && e.theme === t.id ? "selected" : ""}>${esc(t.label)}</option>`).join("")}</select>`;
    }
    if (kind === "dream") {
      if (e && !st.draftAssocFor) { st.draftAssoc = e.associations.map((a) => ({ ...a })); st.draftAssocFor = e.id; }
      extra = `<fieldset class="assoc"><legend>Symbols you associate with this dream</legend>
        <p class="note">You choose these. Nothing reads your dream or suggests a meaning; the library entry keeps its own meaning and standing.</p>
        <div id="assoc-list"></div>
        <label class="lbl" for="assoc-q">Find a library entry by name</label><input id="assoc-q" type="search" maxlength="60" autocomplete="off" placeholder="serpent, Sophia, water">
        <div id="assoc-results" class="chips"></div></fieldset>`;
    }
    return `${head(c)}${above}
      <div class="egrid">
        <form id="ent-form" class="eform" autocomplete="off" aria-label="${e ? "Edit entry" : "New entry"}">
          <p class="eyebrow">${e ? `Editing · written ${esc(when(e.created))}${e.updated !== e.created ? ` · changed ${esc(when(e.updated))}` : ""}` : "New entry"}</p>
          <label class="lbl" for="ent-title">Title</label><input id="ent-title" maxlength="${V.LIMITS.title}">
          <label class="lbl" for="ent-body">${kind === "dream" ? "The dream" : "Your writing"}</label><textarea id="ent-body" rows="9" maxlength="${V.LIMITS.body}"></textarea>
          <label class="lbl" for="ent-tags">Tags <small>(comma-separated, optional)</small></label><input id="ent-tags" maxlength="400">
          ${extra}
          <div class="row"><button class="btn" type="submit" id="ent-save">${e ? "Save changes" : "Save entry"}</button>
            ${e ? `<button class="btn quiet" type="button" id="ent-new">New entry</button><button class="btn quiet danger" type="button" id="ent-delete">Delete</button>` : ""}</div>
          <p class="note" id="ent-msg" role="status" aria-live="polite"></p>
        </form>
        <section class="elist" aria-label="${esc(c.label)} entries">
          <label class="lbl" for="ent-q">Search your ${kind === "dream" ? "dreams" : "entries"} here</label>
          <input id="ent-q" type="search" maxlength="${V.LIMITS.query}" autocomplete="off">
          <div id="ent-list">${listHTML(kind)}</div>
        </section>
      </div>`;
  }
  // the list redraws on its own, so searching never disturbs an unsaved draft in the form
  function listHTML(kind) {
    const items = V.search(st.q, kind), all = V.list(kind).length;
    return `<p class="note" id="ent-count">${items.length} of ${all}</p>
      <ul class="ents">${items.slice().reverse().map((r) => `<li><button type="button" class="ent ${r.id === st.editing ? "sel" : ""}" data-ent="${esc(r.id)}">
        <b>${esc(r.title || r.body.split("\n")[0].slice(0, 80) || "Untitled")}</b>
        <small>${esc(day(r.created))}${r.stage ? " · " + esc(r.stage) : ""}${r.theme ? " · " + esc(r.theme) : ""}${r.associations && r.associations.length ? ` · ${r.associations.length} symbol${r.associations.length > 1 ? "s" : ""}` : ""}${r.tags.length ? " · " + esc(r.tags.join(", ")) : ""}</small>
        ${r.body ? `<span class="pv">${esc(r.body.slice(0, 160))}${r.body.length > 160 ? "…" : ""}</span>` : ""}</button></li>`).join("") || `<li class="empty">${all ? "Nothing matches." : "Nothing written here yet."}</li>`}</ul>`;
  }
  function wireList() {
    $$("[data-ent]").forEach((b) => (b.onclick = () => { st.editing = b.dataset.ent; st.draftAssocFor = null; st.draftAssoc = []; render(); $("#ent-title").focus(); }));
  }
  function wireEntry(c) {
    const kind = c.kind, e = st.editing ? V.get(st.editing) : null;
    $("#ent-title").value = e ? e.title : ""; $("#ent-body").value = e ? e.body : ""; $("#ent-tags").value = e ? e.tags.join(", ") : "";
    $("#ent-q").value = st.q;
    $("#ent-q").oninput = (ev) => {
      st.q = ev.target.value;
      try { $("#ent-list").innerHTML = listHTML(kind); } catch (e) { $("#ent-list").innerHTML = `<p class="note">${esc(e.message)}</p>`; }
      wireList();
    };
    wireList();
    $$("[data-usestage]").forEach((b) => (b.onclick = () => { $("#ent-stage").value = b.dataset.usestage; $("#ent-body").placeholder = SA.great_work.find((s) => s.id === b.dataset.usestage).prompt; $("#ent-body").focus(); }));
    $$("[data-usetheme]").forEach((b) => (b.onclick = () => { $("#ent-theme").value = b.dataset.usetheme; $("#ent-body").placeholder = SA.peniel.find((t) => t.id === b.dataset.usetheme).prompt; $("#ent-body").focus(); }));
    $$("[data-choir]").forEach((b) => (b.onclick = () => LUX.convene(`What does ${b.dataset.choir} ask of us?`)));
    bindDrafts(c);
    if (kind === "dream") wireAssoc();
    $("#ent-form").onsubmit = (ev) => {
      ev.preventDefault();
      const f = { title: $("#ent-title").value.trim(), body: $("#ent-body").value, tags: $("#ent-tags").value.split(",").map((t) => t.trim()).filter(Boolean) };
      if (kind === "work") f.stage = $("#ent-stage").value || null;
      if (kind === "peniel") f.theme = $("#ent-theme").value || null;
      if (kind === "dream") f.associations = st.draftAssoc.map((a) => ({ node: a.node, note: a.note || "" }));
      try {
        const r = st.editing ? V.update(st.editing, f) : V.create(kind, f);
        drafts.delete(currentEditor); st.editing = r.id; st.draftAssocFor = null; status(); render(false); $("#ent-msg").textContent = "Saved in this page's memory. Export the vault to keep it.";
      } catch (err) { $("#ent-msg").textContent = "Not saved: " + err.message + "."; }
    };
    if ($("#ent-new")) $("#ent-new").onclick = () => { st.editing = null; st.draftAssocFor = null; st.draftAssoc = []; render(); $("#ent-title").focus(); };
    if ($("#ent-delete")) $("#ent-delete").onclick = () => {
      const row = $("#ent-delete").parentElement;
      row.innerHTML = `<span class="confirm" role="alert">Delete this entry and its unsubmitted draft? This cannot be undone here.</span>
        <button class="btn danger" type="button" id="ent-delete-go">Delete</button><button class="btn quiet" type="button" id="ent-delete-no">Keep</button>`;
      $("#ent-delete-go").onclick = () => { V.remove(st.editing); drafts.delete(currentEditor); st.editing = null; st.draftAssocFor = null; st.draftAssoc = []; status(); render(false); $("#ent-msg").textContent = "Deleted from this page's memory. Copies you exported earlier are not affected."; };
      $("#ent-delete-no").onclick = () => render();
      $("#ent-delete-go").focus();
    };
  }
  // dream associations: the person searches, the person picks; the engine never proposes one
  function wireAssoc() {
    const list = () => {
      $("#assoc-list").innerHTML = st.draftAssoc.length ? `<ul class="alist">${st.draftAssoc.map((a, i) => {
        const n = LUX.node.get(a.node);
        return `<li><div>${n ? `<button class="tag" type="button" data-node="${esc(a.node)}">${esc(n.label)}</button> ${LUX.chip("register", n.register)}${LUX.chip("canon_standing", n.canon_standing)}` : `<span class="tag missing">${esc(a.node)}</span> <span class="note">not in this library version</span>`}</div>
          <label class="lbl" for="assoc-note-${i}">Your note</label><input id="assoc-note-${i}" data-anote="${i}" maxlength="${V.LIMITS.note}">
          <button class="btn quiet" type="button" data-adel="${i}">Remove</button></li>`; }).join("")}</ul>` : `<p class="empty">No symbols associated.</p>`;
      $$("[data-anote]").forEach((inp) => { inp.value = st.draftAssoc[+inp.dataset.anote].note || ""; inp.oninput = () => (st.draftAssoc[+inp.dataset.anote].note = inp.value); });
      $$("[data-adel]").forEach((b) => (b.onclick = () => { st.draftAssoc.splice(+b.dataset.adel, 1); list(); }));
      wire($("#assoc-list"));
    };
    list();
    $("#assoc-q").oninput = (ev) => {
      const q = LUX.oraculum.fold(ev.target.value.trim());
      const hits = q.length < 2 ? [] : G.nodes.filter((n) => LUX.oraculum.fold(n.label).includes(q) && !st.draftAssoc.some((a) => a.node === n.id)).slice(0, 8);
      $("#assoc-results").innerHTML = hits.map((n) => `<button class="tag" type="button" data-aadd="${esc(n.id)}">+ ${esc(n.label)}</button>`).join("") || (q.length >= 2 ? `<span class="empty">No library entry has that name.</span>` : "");
      $$("[data-aadd]").forEach((b) => (b.onclick = () => {
        if (st.draftAssoc.length >= V.LIMITS.associations) return;
        st.draftAssoc.push({ node: b.dataset.aadd, note: "" }); $("#assoc-q").value = ""; $("#assoc-results").innerHTML = ""; list(); $("#assoc-q").focus();
      }));
    };
  }

  // ---------------------------------------------------------------- Contemplative Library: bookmarks over passages and entries
  function refHTML(ref) {
    if (ref.type === "passage") {
      const x = LUX.extract.get(ref.id);
      if (!x) return `<p class="missing">Passage ${esc(ref.id)} is not in this library version.</p>`;
      return `<p class="eyebrow">${esc(LUX.source.get(x.source).title)} · ${esc(x.locator)}</p><blockquote class="q">${esc(x.text.length > 700 ? x.text.slice(0, 700) : x.text)}</blockquote>${x.text.length > 700 ? `<p class="note">Shortened here; the full passage opens below.</p>` : ""}<p>${xbtn(ref.id)}</p>`;
    }
    const n = LUX.node.get(ref.id);
    if (!n) return `<p class="missing">Entry ${esc(ref.id)} is not in this library version.</p>`;
    return `<p class="eyebrow">Library entry</p><p><b>${esc(n.label)}</b> ${LUX.chip("register", n.register)}${LUX.chip("canon_standing", n.canon_standing)}</p>${n.gloss ? `<p>${esc(n.gloss)}</p>` : ""}<p>${nodeBtn(ref.id)}</p>`;
  }
  function libraryChamber(c) {
    const bms = V.listBookmarks();
    return `${head(c)}
      <section class="clsearch"><label class="lbl" for="cl-q">Find a passage or entry to keep</label>
        <input id="cl-q" type="search" maxlength="120" autocomplete="off" placeholder="silence, reconciliation, Sophia"><div id="cl-results"></div></section>
      <section aria-label="Your bookmarks"><h4 class="sub">Kept · ${bms.length}</h4>
      <ul class="bms">${bms.slice().reverse().map((b) => `<li class="bm" data-bm="${esc(b.id)}">${refHTML(b.ref)}
        <div class="mine"><label class="lbl" for="bm-note-${esc(b.id)}">Your note <small>(yours, kept apart from the source)</small></label>
          <textarea id="bm-note-${esc(b.id)}" rows="3" maxlength="${V.LIMITS.note}" data-bmnote="${esc(b.id)}"></textarea>
          <div class="row"><button class="btn quiet" type="button" data-bmsave="${esc(b.id)}">Save note</button>
            ${b.ref.type === "passage" && LUX.extract.has(b.ref.id) ? `<button class="btn quiet" type="button" data-quiet="${esc(b.ref.id)}">Read in the Quiet Room</button>` : ""}
            <button class="btn quiet danger" type="button" data-bmdel="${esc(b.id)}">Remove</button></div></div></li>`).join("") || `<li class="empty">Nothing kept yet. Keep passages from here, from any library entry, or from any passage you open.</li>`}</ul></section>`;
  }
  function wireLibrary() {
    const bms = new Map(V.listBookmarks().map((b) => [b.id, b]));
    $$("[data-bmnote]").forEach((t) => (t.value = bms.get(t.dataset.bmnote).note));
    bindDrafts(CH.get("library"));
    $$("[data-bmsave]").forEach((b) => (b.onclick = () => { try { const key = bookmarkKey(b.dataset.bmsave);
      const value = $(`#bm-note-${CSS.escape(b.dataset.bmsave)}`).value;
      V.annotate(b.dataset.bmsave, value); drafts.delete(key); baseline.set(key, JSON.stringify(value)); status(); say("Note saved in this page's memory."); } catch (e) { say("Not saved: " + e.message + "."); } }));
    $$("[data-bmdel]").forEach((b) => (b.onclick = () => {
      const row = b.parentElement, id = b.dataset.bmdel;
      row.innerHTML = `<span class="confirm" role="alert">Remove this bookmark, its note and any unsubmitted changes?</span><button class="btn danger" type="button" data-bmdelgo>Remove</button><button class="btn quiet" type="button" data-bmdelno>Keep</button>`;
      $("[data-bmdelgo]", row).onclick = () => { capture(); V.unbookmark(id); drafts.delete(bookmarkKey(id)); status(); render(false); say("Removed from this page's memory."); };
      $("[data-bmdelno]", row).onclick = () => render();
    }));
    $$("[data-quiet]").forEach((b) => (b.onclick = () => openQuiet(b.dataset.quiet)));
    $("#cl-q").oninput = (ev) => {
      const q = ev.target.value.trim(), host = $("#cl-results");
      if (q.length < 2) { host.innerHTML = ""; return; }
      const kept = new Set(V.listBookmarks().map((b) => `${b.ref.type}:${b.ref.id}`));
      const fq = LUX.oraculum.fold(q);
      const nodes = G.nodes.filter((n) => LUX.oraculum.fold(n.label).includes(fq)).slice(0, 5);
      const xs = LUX.oraculum.searchPassages(q, 6).map((r) => LUX.extract.get(r.id)).filter(Boolean);
      host.innerHTML = `<ul class="hits">${nodes.map((n) => `<li><span><b>${esc(n.label)}</b> <small>library entry</small></span>${kept.has("entry:" + n.id) ? `<span class="note">kept</span>` : `<button class="btn quiet" type="button" data-keep="entry" data-id="${esc(n.id)}">Keep</button>`}</li>`).join("")}
        ${xs.map((x) => `<li><span><b>${esc(LUX.source.get(x.source).title)} · ${esc(x.locator)}</b><small>${esc(x.text.slice(0, 140))}${x.text.length > 140 ? "…" : ""}</small></span>${kept.has("passage:" + x.id) ? `<span class="note">kept</span>` : `<button class="btn quiet" type="button" data-keep="passage" data-id="${esc(x.id)}">Keep</button>`}</li>`).join("")}</ul>
        ${nodes.length + xs.length ? "" : `<p class="empty">Nothing in the library matches.</p>`}`;
      $$("[data-keep]", host).forEach((b) => (b.onclick = () => { keep(b.dataset.keep, b.dataset.id); render(); $("#cl-q").value = q; $("#cl-q").dispatchEvent(new Event("input")); }));
    };
  }
  function keep(type, id) {
    if (V.listBookmarks().some((b) => b.ref.type === type && b.ref.id === id)) { say("Already kept."); return false; }
    try { V.addBookmark(type, id, ""); status(); say("Kept in your Contemplative Library, in this page's memory."); return true; }
    catch (e) { say("Not kept: " + e.message + "."); return false; }
  }

  // ---------------------------------------------------------------- Quiet Room: one passage, and an optional tone the person starts
  const quiet = { vol: LUX.tone.LIMITS.DEFAULT_VOL, f: 128, r: "3/2", secs: 30, xid: null };
  function quietChamber(c) {
    const own = V.listBookmarks().filter((b) => b.ref.type === "passage" && LUX.extract.has(b.ref.id));
    const offered = [...new Set([...own.map((b) => b.ref.id), ...c.extracts, "sym:readme:6"])];
    return `${head(c)}<section class="qpick" aria-label="Choose a passage"><h4 class="sub">Choose a passage</h4>
      <ul class="hits">${offered.map((xid) => { const x = LUX.extract.get(xid); return `<li><span><b>${esc(LUX.source.get(x.source).title)} · ${esc(x.locator)}</b><small>${esc(x.text.slice(0, 140))}${x.text.length > 140 ? "…" : ""}</small></span>
        <button class="btn quiet" type="button" data-quiet="${esc(xid)}">Enter</button></li>`; }).join("")}</ul>
      <p class="note">${own.length ? "Your kept passages come first." : "Passages you keep in the Contemplative Library appear here too."}</p></section>`;
  }
  let quietReturn = null;
  function openQuiet(xid) {
    const x = LUX.extract.get(xid); if (!x) return;
    quiet.xid = xid; quietReturn = document.activeElement;
    const box = $("#quiet"); box.hidden = false; document.body.classList.add("quiet-on");
    box.innerHTML = `<div class="qroom" role="dialog" aria-modal="true" aria-labelledby="q-loc">
      <div class="qtext"><p class="eyebrow" id="q-loc">${esc(LUX.source.get(x.source).title)} · ${esc(x.locator)}</p><pre class="qpass">${esc(x.display || x.text)}</pre></div>
      <div class="qctl">
        <details><summary>Tone (optional)</summary>
          <div class="qtone"><label for="q-f">Fundamental Hz</label><input id="q-f" type="number" min="20" max="2000" step="1" value="${quiet.f}">
          <label for="q-r">Ratio</label><select id="q-r">${["1/1", "3/2", "4/3", "5/4", "2/1"].map((r) => `<option ${r === quiet.r ? "selected" : ""}>${r}</option>`).join("")}</select>
          <label for="q-secs">Length</label><select id="q-secs">${[10, 30, 60].map((s) => `<option value="${s}" ${s === quiet.secs ? "selected" : ""}>${s} s</option>`).join("")}</select>
          <label for="q-vol">Volume <span id="q-volv">${Math.round(quiet.vol * 100)}%</span></label><input id="q-vol" type="range" min="0" max="${LUX.tone.LIMITS.MAX_VOL * 100}" value="${Math.round(quiet.vol * 100)}">
          <button class="btn quiet" type="button" id="q-play" aria-pressed="false">Play</button></div>
          <p class="note" id="q-msg">Plays only when you press Play: sine tones, quiet by default, at most ${LUX.tone.LIMITS.MAX_VOL * 100}% volume and 60 seconds. It stops when you leave. No effect on body or mind is claimed.</p></details>
        <button class="btn" type="button" id="q-close">Leave the Quiet Room</button></div></div>`;
    const resetQ = () => { const b = $("#q-play"); if (b) { b.textContent = "Play"; b.setAttribute("aria-pressed", "false"); } };
    $("#q-play").onclick = () => {
      if ($("#q-play").getAttribute("aria-pressed") === "true") { LUX.tone.stop(); return; }
      quiet.f = +$("#q-f").value; quiet.r = $("#q-r").value; quiet.secs = +$("#q-secs").value;
      let iv; try { iv = LUX.axis.M.interval(quiet.f, quiet.r); } catch (e) { $("#q-msg").textContent = "Nothing to play: " + e.message; return; }
      const freqs = quiet.r === "1/1" ? [iv.f1] : [iv.f1, iv.f2];
      const err = LUX.tone.start({ freqs, seconds: quiet.secs, vol: quiet.vol, onstop: resetQ });
      if (err) { $("#q-msg").textContent = err; return; }
      $("#q-play").textContent = "Stop"; $("#q-play").setAttribute("aria-pressed", "true");
    };
    $("#q-vol").oninput = (e) => { quiet.vol = +e.target.value / 100; $("#q-volv").textContent = e.target.value + "%"; LUX.tone.setVolume(quiet.vol); };
    $("#q-close").onclick = closeQuiet;
    $("#q-close").focus();
  }
  function closeQuiet() {
    const box = $("#quiet"); if (box.hidden) return;
    LUX.tone.stop(); box.hidden = true; box.innerHTML = ""; document.body.classList.remove("quiet-on");
    if (quietReturn && quietReturn.isConnected && quietReturn.focus) quietReturn.focus();
  }
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && !$("#quiet").hidden) closeQuiet(); });

  // ---------------------------------------------------------------- render and routing
  function render(preserve = true) {
    if (preserve) capture();
    selection.set(st.chamber, st.editing);
    st.draftAssocFor = null; st.draftAssoc = [];
    currentEditor = null;
    const c = CH.get(st.chamber);
    $$(".sanctnav a").forEach((a) => (a.dataset.chamber === st.chamber ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current")));
    const host = $("#sanct-chamber");
    host.dataset.chamber = c.id;
    host.innerHTML = c.kind ? entryChamber(c) : c.id === "library" ? libraryChamber(c) : quietChamber(c);
    wire(host);
    if (c.kind) wireEntry(c); else if (c.id === "library") wireLibrary(); else $$("[data-quiet]", host).forEach((b) => (b.onclick = () => openQuiet(b.dataset.quiet)));
  }
  LUX.views.sanctuary = {
    show(_, sub) {
      const next = CH.has(sub) ? sub : st.chamber;
      if (next !== st.chamber) { st.chamber = next; st.q = ""; st.editing = selection.get(next) || null; }
      document.title = `${CH.get(st.chamber).label} · Sanctuary · LUX ORDO`;
      status(); render();
    },
    hide() { closeQuiet(); LUX.tone.stop(); },
  };
  // the only way in from elsewhere: keep a library entry or passage (an identifier, never text)
  LUX.sanctuary = { keep: (type, id) => keep(type, id), get dirty() { return V.dirty; } };
  status();
})();
