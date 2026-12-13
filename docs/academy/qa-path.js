(function () {
  "use strict";
  const route = document.querySelector("[data-qa-path]");
  if (!route) return;
  const steps = Array.from(route.querySelectorAll("[data-qa-unit]"));
  const keys = steps.map(step => "agent-skills:academy:" + step.dataset.qaUnit);
  const badges = steps.map(step => step.querySelector("[data-unit-state]"));
  const counter = route.querySelector("[data-qa-count]");
  const meter = route.querySelector("[data-qa-meter]");
  const progress = meter.querySelector("progress");
  const unavailable = route.querySelector("[data-qa-unavailable]");
  const resume = route.querySelector("[data-qa-resume]");

  function render() {
    let checked;
    try { checked = keys.map(key => window.localStorage.getItem(key) === "verified"); }
    catch (_) { checked = null; }

    meter.hidden = !checked;
    unavailable.hidden = Boolean(checked);
    badges.forEach((badge, index) => {
      const verified = Boolean(checked && checked[index]);
      badge.hidden = !checked;
      badge.textContent = verified ? route.dataset.verified : route.dataset.baseline;
      badge.classList.toggle("is-verified", verified);
    });

    let nextHref = steps[0].querySelector("a").getAttribute("href");
    let nextLabel = route.dataset.start;
    if (checked) {
      const count = checked.filter(Boolean).length;
      const label = count + " / " + steps.length;
      if (counter.textContent !== label) counter.textContent = label;
      progress.value = count;
      if (count && count < steps.length) {
        const next = checked.indexOf(false);
        nextHref = steps[next].querySelector("a").getAttribute("href");
        nextLabel = route.dataset.next + " " + (next + 1);
      } else if (count === steps.length) {
        nextHref = route.dataset.capstone;
        nextLabel = route.dataset.completed;
      }
    }
    resume.setAttribute("href", nextHref);
    resume.textContent = nextLabel + " →";
  }

  render();
  window.addEventListener("pageshow", event => { if (event.persisted) render(); });
  window.addEventListener("storage", event => {
    if (event.key === null || keys.includes(event.key)) render();
  });
  window.addEventListener("academy:verified", render);
}());
