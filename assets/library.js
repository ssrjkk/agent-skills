(function () {
  "use strict";
  const app = document.querySelector("[data-library-labels]");
  if (!app) return;
  const labels = JSON.parse(app.dataset.libraryLabels);
  const language = document.documentElement.lang;
  const form = document.getElementById("lib-controls");
  const results = document.getElementById("lib-results");
  const list = document.getElementById("lib-list");
  const status = document.getElementById("lib-status");
  const more = document.getElementById("lib-more");
  const previous = document.getElementById("lib-prev");
  const pager = document.getElementById("lib-pager");
  const pageLabel = document.getElementById("lib-page");
  const controls = ["q", "kind", "level", "language", "domain", "origin"];
  const pageSize = 12;
  let page = 0;
  let documents = [];

  const normalize = value => value.normalize("NFKC").toLowerCase().replace(/ё/g, "е")
    .replace(/[^\p{L}\p{N}]+/gu, " ").trim();
  const preferred = value => value[language] || value.en || value.ru || "";
  function state() {
    return Object.fromEntries(controls.map(key => [key, form.elements.namedItem(key).value.trim()]));
  }
  function hydrate() {
    const url = new URL(window.location.href);
    for (const key of controls) {
      const item = form.elements.namedItem(key);
      const value = url.searchParams.get(key) || "";
      if (key === "q") item.value = value.slice(0, 160);
      else if (Array.from(item.options).some(option => option.value === value)) item.value = value;
      else item.value = "";
    }
  }
  function saveFilters(filters) {
    const url = new URL(window.location.href);
    for (const key of controls) {
      if (filters[key]) url.searchParams.set(key, filters[key]);
      else url.searchParams.delete(key);
    }
    if (url.href !== window.location.href) window.history.replaceState(null, "", url);
    for (const link of document.querySelectorAll(".ac-mast a[hreflang]")) {
      const target = new URL(link.href);
      target.search = url.search;
      link.href = target.href;
    }
  }
  function safeHref(link) {
    const target = new URL(link, window.location.href);
    if (target.origin === window.location.origin && !target.username && !target.password) return target.href;
    if (target.protocol === "https:" && !target.username && !target.password) return target.href;
    return "#library";
  }
  function el(tag, value) {
    const node = document.createElement(tag);
    if (value !== undefined) node.textContent = value;
    return node;
  }
  function listing(row, filters) {
    const item = el("li");
    item.className = "lib-row";
    item.dataset.kind = row.kind;
    const focus = el("div");
    const h2 = el("h2");
    const link = el("a", preferred(row.title));
    const target = row.links[filters.language] || row.links[language] || row.links.en || row.links.ru;
    link.href = safeHref(target);
    if (row.origin === "external") link.rel = "noreferrer";
    h2.append(link);
    focus.append(h2);
    const summary = preferred(row.summary);
    if (summary) {
      const text = el("p", summary);
      text.lang = row.summary[language] ? language : row.summary.en ? "en" : "ru";
      focus.append(text);
    }
    const details = [];
    if (row.updated) details.push(labels.updated + ": " + row.updated);
    if (row.checked) details.push(labels.checked + ": " + row.checked);
    if (row.minutes) details.push(row.minutes + " " + labels.minutes);
    if (details.length) focus.append(el("small", details.join(" · ")));
    const badges = el("div");
    badges.className = "lib-meta";
    const materialLanguages = row.languages.map(lang => labels.langs[lang]).join(" / ");
    for (const value of [
      labels.kinds[row.kind], labels.domains[row.domain], labels.levels[row.level], materialLanguages, row.source
    ]) badges.append(el("span", value));
    item.append(focus, badges);
    return item;
  }
  function prepare(entry) {
    const title = normalize(Object.values(entry.title).join(" "));
    const body = normalize([title, ...Object.values(entry.summary), ...entry.tags,
      entry.source, entry.domain, labels.domains[entry.domain], labels.kinds[entry.kind]].join(" "));
    return {entry, title, body};
  }
  function search(filters) {
    const query = normalize(filters.q);
    const terms = query ? [...new Set(query.split(" "))] : [];
    const matches = documents.filter(({entry: r, body}) =>
      (!filters.kind || r.kind === filters.kind) &&
      (!filters.level || r.level === filters.level) &&
      (!filters.language || r.languages.includes(filters.language)) &&
      (!filters.domain || r.domain === filters.domain) &&
      (!filters.origin || r.origin === filters.origin) &&
      terms.every(term => body.includes(term))
    );
    const score = row => (query && row.title.includes(query) ? 10 : 0) +
      terms.filter(term => row.title.includes(term)).length;
    return query ? matches.sort((a, b) => score(b) - score(a)) : matches;
  }
  function render() {
    const active = state();
    const matches = search(active);
    const pages = Math.max(1, Math.ceil(matches.length / pageSize));
    page = Math.min(page, pages - 1);
    const start = page * pageSize;
    const visible = matches.slice(start, start + pageSize);
    list.replaceChildren(...visible.map(row => listing(row.entry, active)));
    const count = labels.count.replace("{shown}", matches.length ? (start + 1) + "–" + (start + visible.length) : "0").replace("{total}", matches.length);
    status.textContent = matches.length ?
      count + (matches.length < documents.length ? ". " + labels.matches.replace("{matches}", documents.length) : "") :
      labels.empty;
    pager.hidden = pages < 2;
    previous.disabled = page === 0;
    more.disabled = page + 1 >= pages;
    pageLabel.textContent = (page + 1) + " / " + pages;
    saveFilters(active);
  }
  function restart() { page = 0; render(); }

  form.addEventListener("input", restart);
  form.addEventListener("submit", event => { event.preventDefault(); restart(); });
  form.addEventListener("reset", () => { window.setTimeout(restart, 0); });
  function advance(step) {
    page += step;
    render();
    const first = list.querySelector("h2 a");
    if (first) first.focus();
  }
  previous.addEventListener("click", () => advance(-1));
  more.addEventListener("click", () => advance(1));
  window.addEventListener("popstate", () => { hydrate(); restart(); });
  fetch("library-index.json", {credentials: "omit"}).then(response => {
    if (!response.ok) throw new Error("Index not available");
    return response.json();
  }).then(data => {
    if (data.schema !== 1 || !Array.isArray(data.entries)) throw new Error("Invalid index");
    documents = data.entries.map(prepare);
    hydrate();
    render();
    form.hidden = false;
    results.hidden = false;
  }).catch(() => {
    results.hidden = false;
    status.textContent = labels.error;
  });
}());
