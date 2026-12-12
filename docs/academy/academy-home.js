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
  const milestones = document.querySelector("[data-milestones]");
  const prefix = "agent-skills:academy:";
  function updateProgress() {
    try {
      const has = key => window.localStorage.getItem(prefix + key) === "verified";
      const completed = [section.dataset.caseOne, section.dataset.caseTwo, section.dataset.caseThree].map(has);
      const count = completed.filter(Boolean).length;
      section.querySelector("[data-progress-count]").textContent = count + " / " + completed.length;
      section.querySelector("progress").value = count;
      const next = completed.indexOf(false);
      start.href = !count ? start.dataset.path : next < 0 ? start.dataset.third
        : [start.dataset.first, start.dataset.next, start.dataset.third][next];
      start.textContent = (!count ? start.dataset.start : next < 0 ? start.dataset.revisit : start.dataset.continue) + " →";
      if (!milestones) return;
      const units = new Set();
      for (const badge of milestones.querySelectorAll("[data-milestone]")) {
        const keys = badge.dataset.keys.trim().split(/\s+/);
        keys.forEach(key => units.add(key));
        const earned = keys.length > 0 && keys.every(has);
        badge.dataset.earned = String(earned);
        badge.querySelector("[data-badge-status]").textContent = earned ? milestones.dataset.earned : milestones.dataset.unearned;
      }
      milestones.querySelector("[data-total-count]").textContent = Array.from(units).filter(has).length + " / " + units.size;
      milestones.hidden = false;
    } catch (_) { if (milestones) milestones.hidden = true; }
  }
  updateProgress();
  window.addEventListener("pageshow", updateProgress);
  window.addEventListener("storage", event => {
    if (!event.key || event.key.startsWith(prefix)) updateProgress();
  });
}());
