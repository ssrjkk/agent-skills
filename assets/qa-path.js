(function () {
  "use strict";
  const route = document.querySelector("[data-qa-path]");
  if (!route) return;
  const steps = Array.from(route.querySelectorAll("[data-qa-unit]"));
  const keys = steps.map(step => "agent-skills:academy:" + step.dataset.qaUnit);
  let checked;
  try { checked = keys.map(key => window.localStorage.getItem(key) === "verified"); }
  catch (_) { checked = keys.map(() => false); }

  const count = checked.filter(Boolean).length;
  route.querySelector("progress").value = count;
  route.querySelector("[data-qa-count]").textContent = count + " / " + steps.length;
  steps.forEach((step, index) => {
    if (checked[index]) {
      const badge = step.querySelector("[data-unit-state]");
      badge.textContent = route.dataset.verified;
      badge.classList.add("is-verified");
    }
  });
  const resume = route.querySelector("[data-qa-resume]");
  if (count) {
    const next = checked.indexOf(false);
    resume.href = steps[next < 0 ? steps.length - 1 : next].querySelector("a").href;
    resume.textContent = (next < 0 ? route.dataset.repeat : route.dataset.next) + " →";
  }
}());
