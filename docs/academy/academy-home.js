(function () {
  "use strict";
  const nodes = Array.from(document.querySelectorAll("[data-atlas-node]"));
  const panels = Array.from(document.querySelectorAll("[data-atlas-panel]"));
  const routes = new Set(nodes.map(node => node.dataset.atlasNode));

  function selectFromUrl() {
    const candidate = window.location.hash.slice(1).replace(/^atlas-/, "");
    const active = routes.has(candidate) ? candidate : "qa";
    for (const node of nodes) {
      if (node.dataset.atlasNode === active) node.setAttribute("aria-current", "location");
      else node.removeAttribute("aria-current");
    }
    for (const panel of panels) panel.hidden = panel.dataset.atlasPanel !== active;
    if (routes.has(candidate)) {
      const target = document.getElementById("atlas-" + active);
      if (target) {
        target.focus({preventScroll: true});
        target.scrollIntoView({block: "nearest"});
      }
    }
  }
  selectFromUrl();
  window.addEventListener("hashchange", selectFromUrl);

  const section = document.querySelector("[data-case-one]");
  const start = document.querySelector("[data-atlas-start]");
  if (!section || !start) return;
  try {
    const prefix = "agent-skills:academy:";
    const completed = [section.dataset.caseOne, section.dataset.caseTwo, section.dataset.caseThree]
      .map(key => window.localStorage.getItem(prefix + key) === "verified");
    const count = completed.filter(Boolean).length;
    section.querySelector("[data-progress-count]").textContent = count + " / " + completed.length;
    section.querySelector("progress").value = count;
    if (count) {
      const next = completed.indexOf(false);
      start.href = next < 0 ? start.dataset.third : [start.dataset.first, start.dataset.next, start.dataset.third][next];
      start.textContent = (next < 0 ? start.dataset.revisit : start.dataset.continue) + " →";
    }
  } catch (_) { /* The start link and the map still work without storage. */ }
}());
