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
  const controls = ["q", "kind", "level", "language", "domain", "origin", "review"];
  const pageSize = 12;
  let page = 0;
  let documents = [];
  let evidence = null;
  let evidenceState = 'pending';
  const reviewFilter = form.elements.namedItem('review');
  reviewFilter.disabled = true;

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
      target.hash = url.hash;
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
  function auditDetails(row) {
    const review = evidence && evidence.by_id[row.id];
    if (!review) return null;
    const details = el("div");
    details.className = "lib-evidence";
    details.dataset.review = review.content;
    const status = labels.link_labels[review.link] +
      (["http", "source"].includes(review.link) && evidence.link_date ? " · " + evidence.link_date : "");
    const contentStatus = row.origin === "external" && review.content === "reviewed" ?
      labels.publisher_review : labels.content_labels[review.content];
    for (const message of [status, contentStatus,
      labels.run_labels[review.run], labels.effectiveness_labels[review.effectiveness]]) {
      details.append(el("span", message));
    }
    if (review.report && /^[a-z0-9-]+\.md$/.test(review.report)) {
      const notes = el("a", labels.evidence_report + " · " + review.date);
      notes.href = "https://github.com/ssrjkk/agent-skills/blob/main/docs/audit/" + review.report;
      notes.rel = "noreferrer";
      details.append(notes);
      if (review.content === "reviewed" && review.scope) {
        const scope = el("p", preferred(review.scope));
        scope.lang = review.scope[language] ? language : "en";
        details.append(scope);
      }
    }
    return details;
  }
  function matchesReview(row, filter) {
    if (!filter || !evidence) return true;
    const review = evidence.by_id[row.id];
    if (!review) return false;
    return filter === "run" ? review.run !== "none" : review.content === filter;
  }
  function listing(row, filters) {
    const item = el("li");
    item.className = "lib-row";
    item.dataset.kind = row.kind;
    item.dataset.materialId = row.id;
    const focus = el("div");
    const h2 = el("h2");
    const link = el("a", preferred(row.title));
    const readingLanguage = [filters.language, language, "en", "ru"].find(lang => row.links[lang]);
    const target = row.links[readingLanguage];
    const url = new URL(safeHref(target), window.location.href);
    if (row.origin === "library" && url.origin === window.location.origin &&
        ["roadmap", "skill", "conveyor"].includes(row.kind) && row.languages.includes(readingLanguage)) {
      url.searchParams.set("lang", readingLanguage);
    }
    link.href = url.href;
    link.lang = row.title[language] ? language : row.title.en ? "en" : "ru";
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
    if (!evidence && row.checked) details.push(labels.checked + ": " + row.checked);
    if (row.minutes) details.push(row.minutes + " " + labels.minutes);
    if (details.length) focus.append(el("small", details.join(" · ")));
    const badges = el("div");
    badges.className = "lib-meta";
    const materialLanguages = row.languages.map(lang => labels.langs[lang]).join(" / ");
    for (const value of [
      labels.kinds[row.kind], labels.domains[row.domain], labels.levels[row.level], materialLanguages, row.source
    ]) badges.append(el("span", value));
    item.append(focus, badges);
    const review = auditDetails(row);
    if (review) item.append(review);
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
      matchesReview(r, filters.review) &&
      terms.every(term => body.includes(term))
    );
    const score = row => (query && row.title.includes(query) ? 10 : 0) +
      terms.filter(term => row.title.includes(term)).length;
    return query ? matches.sort((a, b) => score(b) - score(a)) : matches;
  }
  function render() {
    const active = state();
    if (active.review && !evidence) {
      list.replaceChildren();
      status.textContent = evidenceState === 'pending' ? labels.review_filter_loading : labels.review_filter_unavailable;
      pager.hidden = true;
      saveFilters(active);
      return;
    }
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
  function readFile(file, timeoutMs) {
    const request = new AbortController();
    const timeout = window.setTimeout(() => request.abort(), timeoutMs);
    return fetch(file, {credentials: "omit", signal: request.signal}).then(response => {
      if (!response.ok) throw new Error("Index not available");
      return response.json();
    }).finally(() => window.clearTimeout(timeout));
  }
  // The search index is essential; the evidence ledger is an optional enhancement.
  const reviewData = readFile("library-review.json", 3000).catch(() => null);
  function validReview(row, audits) {
    const item = audits.by_id[row.id];
    return item && Object.hasOwn(labels.link_labels, item.link) &&
      Object.hasOwn(labels.content_labels, item.content) &&
      Object.hasOwn(labels.run_labels, item.run) &&
      Object.hasOwn(labels.effectiveness_labels, item.effectiveness);
  }
  readFile("library-index.json", 8000).then(data => {
    if (data.schema !== 1 || !Array.isArray(data.entries)) throw new Error("Invalid index");
    documents = data.entries.map(prepare);
    hydrate();
    form.hidden = false;
    results.hidden = false;
    render();
    if (location.hash === "#lib-results") results.focus();

    return reviewData.then(audits => {
      if (audits && audits.schema === 1 && audits.total === data.entries.length && audits.by_id &&
          data.entries.every(row => Object.hasOwn(audits.by_id, row.id) && validReview(row, audits))) {
        evidence = audits;
        evidenceState = 'ready';
        reviewFilter.disabled = false;
        if (state().review) {
          render();
        } else {
          // The results are already usable. Enhance existing nodes instead of losing keyboard focus.
          for (const item of list.children) {
            const row = data.entries.find(entry => entry.id === item.dataset.materialId);
            const details = row && auditDetails(row);
            if (details) item.append(details);
          }
        }
      } else {
        evidenceState = 'unavailable';
        reviewFilter.closest("label").hidden = true;
        document.querySelectorAll(".lib-review-link").forEach(link => { link.hidden = true; });
        document.getElementById("lib-review-error").hidden = false;
        if (state().review) render();
      }
    });
  }).catch(() => {
    results.hidden = false;
    if (location.hash === "#lib-results") results.focus();
    status.textContent = labels.error;
  });
}());
