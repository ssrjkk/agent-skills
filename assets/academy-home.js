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
  function setupBackup() {
    const backup = document.querySelector("[data-progress-backup]");
    if (!backup || !milestones) return;
    const known = new Set(Array.from(milestones.querySelectorAll("[data-milestone]"))
      .flatMap(badge => badge.dataset.keys.trim().split(/\s+/)));
    const format = "agent-skills-academy-progress";
    const version = 1;
    const status = backup.querySelector("[data-backup-status]");
    const input = backup.querySelector('input[type="file"]');
    const importButton = backup.querySelector("[data-backup-import]");
    const say = (kind, values = {}) => {
      status.dataset.state = kind;
      status.textContent = backup.dataset[kind].replace(/\{([a-z]+)\}/g, (_, key) => String(values[key]));
    };
    backup.hidden = false;

    backup.querySelector("[data-backup-export]").addEventListener("click", () => {
      try {
        const completed = Array.from(known).filter(key => localStorage.getItem(prefix + key) === "verified");
        const blob = new Blob([JSON.stringify({format, version, completed}, null, 2) + "\n"],
          {type: "application/json"});
        const href = URL.createObjectURL(blob);
        const link = document.createElement("a");
        link.href = href;
        link.download = "agent-skills-progress-v1.json";
        document.body.append(link);
        link.click();
        link.remove();
        setTimeout(() => URL.revokeObjectURL(href), 1000);
        say("saved", {count: completed.length});
      } catch (_) { say("failed"); }
    });

    importButton.addEventListener("click", async () => {
      const file = input.files[0];
      if (!file) { say("selected"); return; }
      if (file.size > 8192) { say("invalid"); return; }
      importButton.disabled = true;
      try {
        let data;
        try { data = JSON.parse(await file.text()); } catch (_) { say("invalid"); return; }
        if (!data || Object.keys(data).length !== 3 || data.format !== format || data.version !== version ||
            !Array.isArray(data.completed) || data.completed.length > 64 ||
            !data.completed.every(key => typeof key === "string" && /^[a-z0-9-]{1,80}$/.test(key))) {
          say("invalid");
          return;
        }
        const keys = [...new Set(data.completed)];
        const changes = [];
        try {
          for (const key of keys.filter(key => known.has(key))) {
            const storedKey = prefix + key;
            const previous = localStorage.getItem(storedKey);
            if (previous === "verified") continue;
            localStorage.setItem(storedKey, "verified");
            changes.push([storedKey, previous]);
          }
        } catch (_) {
          for (const [key, previous] of changes.reverse()) {
            try {
              if (previous === null) localStorage.removeItem(key);
              else localStorage.setItem(key, previous);
            } catch (_) { /* The browser may have disabled storage mid-import. */ }
          }
          say("failed");
          return;
        }
        updateProgress();
        input.value = "";
        say("restored", {added: changes.length, skipped: keys.filter(key => !known.has(key)).length});
      } finally { importButton.disabled = false; }
    });
  }

  updateProgress();
  setupBackup();
  window.addEventListener("pageshow", updateProgress);
  window.addEventListener("storage", event => {
    if (!event.key || event.key.startsWith(prefix)) updateProgress();
  });
}());
