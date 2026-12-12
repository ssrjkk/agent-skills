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
    const first = window.localStorage.getItem(prefix + section.dataset.caseOne) === "verified";
    const second = window.localStorage.getItem(prefix + section.dataset.caseTwo) === "verified";
    const count = Number(first) + Number(second);
    section.querySelector("[data-progress-count]").textContent = count + " / 2";
    section.querySelector("progress").value = count;
    if (first) {
      start.href = start.dataset.next;
      start.textContent = (second ? start.dataset.revisit : start.dataset.continue) + " →";
    }
  } catch (_) { /* The start link and the map still work without storage. */ }
}());
