/* The route reads only marks already saved by the individual exercises. */
(function () {
  "use strict";
  const section = document.querySelector("[data-practice-journey]");
  if (!section) return;
  const steps = Array.from(section.querySelectorAll("[data-practice-key]"));
  const summary = section.querySelector("[data-practice-summary]");
  const action = section.querySelector("[data-practice-action]");
  const prefix = "agent-skills:academy:";
  function refresh() {
    let done;
    try {
      done = steps.map(step => localStorage.getItem(prefix + step.dataset.practiceKey) === "verified");
    } catch (_) {
      summary.textContent = section.dataset.unavailable;
      action.hidden = true;
      steps.forEach(step => {
        delete step.dataset.checked;
        const link = step.querySelector("a");
        link.setAttribute("aria-label", link.firstChild.textContent + " · " + link.dataset.practiceLabel);
      });
      return;
    }
    steps.forEach((step, i) => {
      step.dataset.checked = String(done[i]);
      const link = step.querySelector("a");
      link.setAttribute("aria-label", link.firstChild.textContent + " · " + link.dataset.practiceLabel + (done[i] ? " · " + section.dataset.checked : ""));
    });
    const next = steps[done.indexOf(false)];
    summary.textContent = next
      ? section.dataset.checked + ": " + done.filter(Boolean).length + " / " + steps.length
      : section.dataset.complete;
    if (next) {
      const link = next.querySelector("a");
      action.href = link.href;
      action.textContent = section.dataset.go + ": " + link.dataset.practiceLabel + " →";
      action.hidden = link.hasAttribute("aria-current");
    } else {
      action.href = section.dataset.portfolio;
      action.textContent = section.dataset.again + " →";
      action.hidden = false;
    }
  }
  refresh();
  window.addEventListener("academy:verified", refresh);
  window.addEventListener("pageshow", refresh);
  window.addEventListener("storage", event => {
    if (event.key === null || event.key.startsWith(prefix)) refresh();
  });
}());
