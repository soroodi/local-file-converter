/* Local File Converter — multi-file front-end logic. */
(function () {
  const t = (k) => I18N.t(k);
  const $ = (s) => document.querySelector(s);

  // Preferred "popular" output formats per source category.
  const POPULAR = {
    image: ["jpg", "png", "webp", "pdf", "gif", "tiff", "bmp", "ico", "avif"],
    audio: ["mp3", "wav", "flac", "ogg", "m4a", "aac", "opus"],
    video: ["mp4", "webm", "mkv", "gif", "mp3", "mov", "avi"],
    document: ["pdf", "docx", "txt", "html", "md", "png", "jpg"],
    spreadsheet: ["xlsx", "csv", "pdf", "json", "html", "tsv"],
    presentation: ["pdf", "pptx", "png", "jpg", "odp"],
    ebook: ["epub", "pdf", "txt", "html", "md", "azw3", "mobi"],
    archive: ["zip", "tar", "tgz", "7z", "gz", "xz", "bz2"],
    data: ["json", "csv", "yaml", "xml", "html", "xlsx"],
    text: ["pdf", "html", "md", "txt", "docx"],
    font: ["woff2", "ttf", "otf", "woff"],
    vector: ["pdf", "png", "jpg", "svg"],
    encoding: ["txt", "bin", "base64", "hex"],
    other: ["zip", "gz", "xz", "bz2"],
  };
  const CAT_ICON = {
    image: "🖼️", audio: "🎵", video: "🎬", document: "📄", spreadsheet: "📊",
    presentation: "📽️", ebook: "📚", archive: "🗜️", data: "🧾", text: "📝",
    font: "🔤", vector: "✒️", encoding: "🔡", other: "📦",
  };
  const POPULAR_COUNT = 5;

  const state = {
    files: [],
    formats: {},
    categories: {},
    engines: [],
    zip: true,
    converting: false,
    theme: "light",
    installs: {},
    installTimers: {},
  };

  let modalEntryId = null;

  // ------------------------------------------------------------- init
  function init() {
    I18N.init();
    bindTheme();
    bindLang();
    bindDrop();
    bindButtons();
    loadMeta();
  }

  function bindTheme() {
    applyTheme(document.documentElement.getAttribute("data-theme") || "dark");
    $("#themeBtn").onclick = () => applyTheme(state.theme === "dark" ? "light" : "dark");
  }

  function applyTheme(theme) {
    state.theme = theme;
    document.documentElement.setAttribute("data-theme", theme);
    try { localStorage.setItem("converter.theme", theme); } catch (e) {}
    const b = $("#themeBtn");
    if (b) b.textContent = theme === "dark" ? "☀️" : "🌙";
  }

  function bindLang() {
    const btn = $("#langBtn");
    const refresh = () => { btn.textContent = I18N.lang === "fa" ? "EN" : "فا"; };
    refresh();
    btn.onclick = () => { I18N.setLang(I18N.lang === "fa" ? "en" : "fa"); refresh(); };
    document.addEventListener("langchange", () => {
      render();
      renderEngines();
      if (!$("#modal").classList.contains("hidden")) renderModal($("#modalSearch").value);
    });
  }

  async function loadMeta() {
    try {
      const res = await fetch("/api/formats");
      const data = await res.json();
      state.formats = {};
      (data.formats || []).forEach((f) => { state.formats[f.id] = f; });
      state.categories = data.categories || {};
      state.engines = data.engines || [];
      renderEngines();
    } catch (e) { /* ignore */ }
  }

  // ------------------------------------------------------------- drop
  function bindDrop() {
    const drop = $("#drop");
    const input = $("#file");
    drop.onclick = () => input.click();
    input.onchange = () => { if (input.files.length) { addFiles(input.files); input.value = ""; } };
    ["dragenter", "dragover"].forEach((ev) =>
      document.addEventListener(ev, (e) => { e.preventDefault(); drop.classList.add("drag"); }));
    ["dragleave", "dragend"].forEach((ev) =>
      document.addEventListener(ev, () => drop.classList.remove("drag")));
    document.addEventListener("drop", (e) => {
      e.preventDefault();
      drop.classList.remove("drag");
      if (e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files.length) {
        addFiles(e.dataTransfer.files);
      }
    });
  }

  function bindButtons() {
    $("#convertBtn").onclick = convertAll;
    $("#downloadZipBtn").onclick = downloadZip;
    $("#zipToggle").onchange = (e) => { state.zip = e.target.checked; };
    $("#engineBtn").onclick = () => {
      renderEngines();
      $("#engineModal").classList.remove("hidden");
      syncInstalls();
    };
    $("#engineModalClose").onclick = () => $("#engineModal").classList.add("hidden");
    $("#engineModal").onclick = (e) => {
      if (e.target.id === "engineModal") $("#engineModal").classList.add("hidden");
    };
    $("#modalClose").onclick = closeModal;
    $("#modal").onclick = (e) => { if (e.target.id === "modal") closeModal(); };
    $("#modalSearch").oninput = (e) => renderModal(e.target.value);
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        closeModal();
        $("#engineModal").classList.add("hidden");
      }
    });
  }

  // ------------------------------------------------------------- files
  async function addFiles(fileList) {
    const files = Array.from(fileList);
    if (!files.length) return;
    const entries = files.map((file) => ({
      id: uid(), file, info: null, targets: [], target: null,
      status: "detecting", result: null, error: null,
    }));
    state.files.push(...entries);
    render();
    await Promise.all(entries.map(detectEntry));
    render();
  }

  async function detectEntry(entry, keepTarget) {
    try {
      const res = await fetch("/api/detect?filename=" + encodeURIComponent(entry.file.name), {
        method: "POST",
        headers: { "Content-Type": "application/octet-stream" },
        body: entry.file,
      });
      if (!res.ok) throw new Error("detect");
      const data = await res.json();
      const prev = entry.target;
      entry.info = data.file;
      entry.targets = data.targets || [];
      if (keepTarget && prev && entry.targets.some((x) => x.id === prev)) {
        entry.target = prev;
      } else {
        entry.target = pickDefault(entry);
      }
      entry.status = "ready";
    } catch (e) {
      entry.status = "error";
      entry.error = t("errorGeneric");
    }
  }

  async function redetectAll() {
    const entries = state.files.filter((f) => f.info);
    if (!entries.length) return;
    await Promise.all(entries.map((e) => detectEntry(e, true)));
    render();
  }

  function pickDefault(entry) {
    const popular = popularFor(entry);
    return popular[0] || (entry.targets[0] && entry.targets[0].id) || null;
  }

  function popularFor(entry) {
    const pref = POPULAR[(entry.info && entry.info.cat) || "other"] || [];
    const ids = new Set(entry.targets.map((x) => x.id));
    const list = [];
    for (const p of pref) {
      if (ids.has(p)) { list.push(p); if (list.length >= POPULAR_COUNT) break; }
    }
    if (!list.length) entry.targets.slice(0, POPULAR_COUNT).forEach((x) => list.push(x.id));
    return list;
  }

  function findEntry(id) { return state.files.find((f) => f.id === id); }

  function setTarget(id, fmt) {
    if (state.converting) return;
    const entry = findEntry(id);
    if (!entry) return;
    entry.target = fmt;
    entry.result = null;
    entry.status = "ready";
    entry.error = null;
    render();
  }

  function removeFile(id) {
    if (state.converting) return;
    state.files = state.files.filter((f) => f.id !== id);
    render();
  }

  // ------------------------------------------------------------- render
  function render() {
    const has = state.files.length > 0;
    $("#drop").classList.toggle("hidden", has);
    $("#panel").classList.toggle("hidden", !has);
    if (!has) { $("#fileList").innerHTML = ""; return; }

    const html = state.files.map(rowHtml).join("") +
      `<button class="add-more" id="addMoreBtn"><span class="plus">＋</span> <span>${esc(t("addMoreFiles"))}</span></button>`;
    $("#fileList").innerHTML = html;

    $("#fileList").querySelectorAll("[data-target-format]").forEach((b) =>
      b.onclick = () => setTarget(b.getAttribute("data-entry"), b.getAttribute("data-target-format")));
    $("#fileList").querySelectorAll("[data-more]").forEach((b) =>
      b.onclick = () => openMore(b.getAttribute("data-more")));
    $("#fileList").querySelectorAll("[data-remove]").forEach((b) =>
      b.onclick = () => removeFile(b.getAttribute("data-remove")));
    $("#fileList").querySelectorAll("[data-download]").forEach((b) =>
      b.onclick = () => {
        const e = findEntry(b.getAttribute("data-download"));
        if (e && e.result) downloadBlob(e.result.blob, e.result.name);
      });
    const addMore = $("#addMoreBtn");
    if (addMore) addMore.onclick = () => $("#file").click();

    updateFooter();
  }

  function rowHtml(e) {
    const info = e.info;
    let targetHtml;
    if (e.status === "detecting") {
      targetHtml = `<span class="ct-label">${t("convertTo")}</span><span class="muted"><span class="spinner"></span> ${esc(t("detecting"))}</span>`;
    } else if (!info) {
      targetHtml = `<span class="st err">${esc(t("failed"))}</span>`;
    } else if (!e.targets.length) {
      targetHtml = `<span class="muted">${esc(t("noTargets"))}</span>`;
    } else {
      const pop = popularFor(e);
      const chips = pop.map((id) => chipHtml(e, id)).join("");
      const custom = (e.target && !pop.includes(e.target))
        ? chipHtml(e, e.target) : "";
      targetHtml =
        `<span class="ct-label">${esc(t("convertTo"))}</span>` +
        `<div class="chips">${chips}${custom}` +
        `<button class="chip more" data-more="${e.id}">${esc(t("moreFormats"))} <span class="chev">▾</span></button></div>`;
    }

    return `<div class="file-row">
      <div class="file-id">
        <div class="file-icon" data-cat="${info ? esc(info.cat) : "other"}">${iconFor(info)}</div>
        <div class="file-meta">
          <div class="file-name" title="${esc(e.file.name)}">${esc(e.file.name)}</div>
          <div class="file-sub">${info ? esc(info.id.toUpperCase()) + " · " : ""}${formatBytes(e.file.size)}</div>
        </div>
      </div>
      <div class="file-target">${targetHtml}</div>
      <div class="file-status">${statusHtml(e)}</div>
      <button class="icon-btn file-remove" title="${esc(t("remove"))}" data-remove="${e.id}">✕</button>
    </div>`;
  }

  function chipHtml(e, id) {
    const meta = e.targets.find((x) => x.id === id);
    const label = (meta ? meta.ext : id).toUpperCase();
    const sel = e.target === id ? " selected" : "";
    return `<button class="chip${sel}" data-entry="${e.id}" data-target-format="${esc(id)}">${esc(label)}</button>`;
  }

  function statusHtml(e) {
    if (e.status === "converting") return `<span class="spinner"></span> <span>${esc(t("converting"))}</span>`;
    if (e.status === "error") return `<span class="st err" title="${esc(e.error || "")}">${esc(t("failed"))}</span>`;
    if (e.result) {
      return `<span class="st ok">✓ ${esc(t("doneFile"))}</span>` +
        `<button class="icon-btn" title="${esc(t("download"))}" data-download="${e.id}">⬇</button>`;
    }
    return "";
  }

  function updateFooter() {
    const files = state.files;
    const done = files.filter((f) => f.result);
    const withTarget = files.filter((f) => f.target);
    const canConvert = withTarget.length > 0 && !state.converting;

    const btn = $("#convertBtn");
    btn.disabled = !canConvert;
    btn.innerHTML = state.converting
      ? `<span class="spinner"></span> ${esc(t("converting"))}`
      : (files.length > 1 ? esc(t("convertN").replace("{n}", String(withTarget.length))) : esc(t("convert")));

    $("#zipWrap").classList.toggle("hidden", files.length < 2);
    $("#zipToggle").checked = state.zip;

    const zipBtn = $("#downloadZipBtn");
    zipBtn.classList.toggle("hidden", done.length < 2);
    zipBtn.textContent = "⬇ " + t("downloadZip");
  }

  // ------------------------------------------------------------- modal
  function openMore(id) {
    modalEntryId = id;
    $("#modal").classList.remove("hidden");
    $("#modalTitle").textContent = t("chooseFormat");
    $("#modalSearch").value = "";
    renderModal("");
    setTimeout(() => $("#modalSearch").focus(), 40);
  }

  function closeModal() {
    $("#modal").classList.add("hidden");
    modalEntryId = null;
  }

  function renderModal(query) {
    const entry = findEntry(modalEntryId);
    if (!entry) return;
    const q = (query || "").toLowerCase().trim();
    const groups = {};
    entry.targets.forEach((f) => {
      const hay = (f.id + " " + f.name + " " + f.ext).toLowerCase();
      if (q && !hay.includes(q)) return;
      (groups[f.cat] = groups[f.cat] || []).push(f);
    });

    const order = Object.keys(state.categories);
    const cats = order.filter((c) => groups[c]).concat(Object.keys(groups).filter((c) => !order.includes(c)));
    let html = "";
    cats.forEach((cat) => {
      html += `<div class="cat-title">${esc(t("cat." + cat))}</div><div class="fmt-grid">` +
        groups[cat].map((f) =>
          `<button class="fmt${entry.target === f.id ? " selected" : ""}" data-fmt="${esc(f.id)}">` +
          `<b>${esc(f.ext.toUpperCase())}</b><span>${esc(f.name)}</span></button>`).join("") +
        "</div>";
    });
    if (!html) html = `<p class="muted">${esc(t("noMatch"))}</p>`;
    $("#modalBody").innerHTML = html;
    $("#modalBody").querySelectorAll("[data-fmt]").forEach((b) =>
      b.onclick = () => { setTarget(entry.id, b.getAttribute("data-fmt")); closeModal(); });
  }

  // ------------------------------------------------------------- convert
  async function convertAll() {
    const entries = state.files.filter((f) => f.target && f.status !== "detecting");
    if (!entries.length || state.converting) return;
    state.converting = true;
    render();

    for (const entry of entries) {
      entry.status = "converting";
      entry.result = null;
      entry.error = null;
      render();
      try {
        const url = "/api/convert?filename=" + encodeURIComponent(entry.file.name) +
          "&target=" + encodeURIComponent(entry.target) + "&options=" + encodeURIComponent("{}");
        const res = await fetch(url, {
          method: "POST",
          headers: { "Content-Type": "application/octet-stream" },
          body: entry.file,
        });
        if (!res.ok) {
          let msg = t("failed");
          try { msg = (await res.json()).error || msg; } catch (e) {}
          throw new Error(msg);
        }
        const blob = await res.blob();
        const name = filenameFromHeader(res.headers.get("Content-Disposition")) || defaultName(entry);
        entry.result = { blob, name };
        entry.status = "done";
      } catch (err) {
        entry.status = "error";
        entry.error = String((err && err.message) || err);
      }
      render();
    }

    state.converting = false;
    render();

    const done = state.files.filter((f) => f.result);
    if (done.length === 1) {
      downloadBlob(done[0].result.blob, done[0].result.name);
    } else if (done.length > 1 && state.zip) {
      downloadZip();
    }
  }

  async function downloadZip() {
    const done = state.files.filter((f) => f.result);
    if (!done.length) return;
    if (typeof JSZip === "undefined") {
      done.forEach((f) => downloadBlob(f.result.blob, f.result.name));
      return;
    }
    const zip = new JSZip();
    const used = {};
    done.forEach((f) => {
      let name = f.result.name || "file";
      if (used[name]) {
        used[name] += 1;
        const dot = name.lastIndexOf(".");
        name = dot > 0 ? name.slice(0, dot) + " (" + used[name] + ")" + name.slice(dot)
                       : name + " (" + used[name] + ")";
      } else {
        used[name] = 1;
      }
      zip.file(name, f.result.blob);
    });
    const blob = await zip.generateAsync({ type: "blob", compression: "DEFLATE" });
    downloadBlob(blob, "converted-" + stamp() + ".zip");
  }

  // ------------------------------------------------------------- engines
  function isInstalling(st) {
    return st === "downloading" || st === "extracting" || st === "finalizing";
  }

  function installControl(comp, inst, sizeMb) {
    const st = (inst && inst.state) || "idle";
    if (isInstalling(st)) {
      const pct = Math.max(0, Math.min(100, Math.round((inst && inst.progress) || 0)));
      const label = st === "downloading" ? t("downloading")
        : st === "extracting" ? t("extracting") : t("finalizing");
      return `<div class="inst">` +
        `<div class="inst-line"><span class="spinner"></span> <span>${esc(label)} ${pct}%</span></div>` +
        `<div class="inst-bar"><div style="width:${pct}%"></div></div></div>`;
    }
    if (st === "error") {
      return `<button class="btn inst-btn" data-install="${esc(comp)}">↻ ${esc(t("retry"))}</button>` +
        `<div class="inst-err" title="${esc((inst && inst.message) || "")}">${esc(t("installFailed"))}</div>`;
    }
    return `<button class="btn inst-btn" data-install="${esc(comp)}">⬇ ${esc(t("install"))} · ${sizeMb} MB</button>`;
  }

  function renderEngines() {
    const box = $("#engineList");
    if (!state.engines.length) { box.textContent = "—"; return; }
    const rows = state.engines.map((e) => {
      let statusCell;
      const comp = e.install && e.install.component;
      if (e.available) {
        statusCell = `<span style="color:var(--ok)">${esc(t("available"))}</span>`;
      } else if (comp) {
        const inst = state.installs[comp] || e.install;
        statusCell = `<span style="color:var(--danger)">${esc(t("unavailable"))}</span> ` +
          installControl(comp, inst, e.install.size_mb);
      } else {
        statusCell = `<span title="${esc(e.reason || "")}" style="color:var(--danger)">${esc(t("unavailable"))}</span>`;
      }
      return `<tr><td><span class="dot ${e.available ? "on" : "off"}"></span>${esc(e.label)}</td>` +
        `<td>${statusCell}</td><td>${e.inputs.length}</td><td>${e.outputs.length}</td></tr>`;
    }).join("");
    box.innerHTML =
      `<table class="engines-table"><thead><tr>` +
      `<th>${esc(t("engine"))}</th><th>${esc(t("status"))}</th>` +
      `<th>${esc(t("inputs"))}</th><th>${esc(t("outputs"))}</th>` +
      `</tr></thead><tbody>${rows}</tbody></table>`;
    box.querySelectorAll("[data-install]").forEach((b) =>
      b.onclick = () => startInstall(b.getAttribute("data-install")));
  }

  async function startInstall(component) {
    state.installs[component] = { state: "downloading", progress: 0 };
    renderEngines();
    try {
      const res = await fetch("/api/install?component=" + encodeURIComponent(component), { method: "POST" });
      const data = await res.json();
      if (data.install) state.installs[component] = data.install;
    } catch (e) {
      state.installs[component] = { state: "error", message: t("errorGeneric") };
    }
    renderEngines();
    pollInstall(component);
  }

  function pollInstall(component) {
    if (state.installTimers[component]) return;
    state.installTimers[component] = setInterval(async () => {
      try {
        const res = await fetch("/api/install/status?component=" + encodeURIComponent(component));
        const data = await res.json();
        const st = data.install || {};
        if (st.state === "done") {
          clearInterval(state.installTimers[component]);
          delete state.installTimers[component];
          delete state.installs[component];
          await loadMeta();
          await redetectAll();
          renderEngines();
        } else if (st.state === "error") {
          clearInterval(state.installTimers[component]);
          delete state.installTimers[component];
          state.installs[component] = st;
          renderEngines();
        } else {
          state.installs[component] = st;
          renderEngines();
        }
      } catch (e) { /* keep polling */ }
    }, 1000);
  }

  async function syncInstalls() {
    // Re-attach to any install that is already running (e.g. modal reopened).
    for (const e of state.engines) {
      const comp = e.install && e.install.component;
      if (!comp || state.installTimers[comp]) continue;
      try {
        const res = await fetch("/api/install/status?component=" + encodeURIComponent(comp));
        const data = await res.json();
        const st = data.install || {};
        if (isInstalling(st.state)) {
          state.installs[comp] = st;
          pollInstall(comp);
        } else if (st.state === "error" && state.installs[comp]) {
          state.installs[comp] = st;
        }
      } catch (e) { /* ignore */ }
    }
    renderEngines();
  }

  // ------------------------------------------------------------- helpers
  function iconFor(info) {
    if (!info) return "📦";
    return CAT_ICON[info.cat] || "📦";
  }

  function defaultName(entry) {
    const base = entry.file.name.replace(/\.[^.]+$/, "") || "output";
    return base + "." + entry.target;
  }

  function filenameFromHeader(header) {
    if (!header) return null;
    const m = /filename\*=UTF-8''([^;]+)/i.exec(header);
    if (m) { try { return decodeURIComponent(m[1]); } catch (e) {} }
    const m2 = /filename="([^"]+)"/i.exec(header);
    return m2 ? m2[1] : null;
  }

  function downloadBlob(blob, name) {
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = name;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    setTimeout(() => URL.revokeObjectURL(url), 5000);
  }

  function formatBytes(bytes) {
    if (bytes === undefined || bytes === null) return "—";
    const u = ["B", "KB", "MB", "GB", "TB"];
    let i = 0, n = bytes;
    while (n >= 1024 && i < u.length - 1) { n /= 1024; i++; }
    return n.toFixed(n >= 10 || i === 0 ? 0 : 1) + " " + u[i];
  }

  function uid() { return "f" + Date.now().toString(36) + Math.random().toString(36).slice(2, 7); }
  function stamp() { return new Date().toISOString().slice(0, 19).replace(/[:T]/g, "-"); }
  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
  }

  document.addEventListener("DOMContentLoaded", init);
})();
