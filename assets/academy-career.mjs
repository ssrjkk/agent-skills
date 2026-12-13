const IDS = ["api", "production", "mobile", "sql"];
const LEVELS = ["direct", "related", "gap"];

export function grade(expected, selected) {
  if (!Array.isArray(expected) || expected.length !== IDS.length ||
      !Array.from(expected).every(x => LEVELS.includes(x)) || !Array.isArray(selected) ||
      selected.length !== IDS.length || !Array.from(selected).every(x => LEVELS.includes(x))) {
    throw new TypeError("A classified decision is required for every claim.");
  }
  const checks = IDS.map((id, i) => ({id, passed: expected[i] === selected[i]}));
  return {schema: 1, lab: "career-claim-evidence", version: 1, scope: "local_synthetic_exercise",
    checks, passed: checks.every(check => check.passed)};
}

if (typeof document !== "undefined") {
  const form = document.querySelector("[data-career]");
  if (form) {
    const fields = Array.from(form.querySelectorAll("select[data-expected]"));
    const summaries = Array.from(form.querySelectorAll("[data-explanation]"));
    const status = form.querySelector("[role=status]");
    const download = form.querySelector("[data-download]");
    let report = null;
    form.hidden = false;
    form.addEventListener("change", () => {
      report = null;
      status.textContent = "";
      summaries.forEach((summary, i) => {
        summary.hidden = true;
        fields[i].removeAttribute("aria-describedby");
      });
      download.hidden = true;
    });
    form.addEventListener("submit", event => {
      event.preventDefault();
      report = grade(fields.map(field => field.dataset.expected), fields.map(field => field.value));
      const correct = report.checks.filter(check => check.passed).length;
      status.textContent = form.dataset.score.replace("{correct}", String(correct))
        .replace("{total}", String(fields.length));
      summaries.forEach((summary, i) => {
        summary.querySelector("[data-claim-verdict]").textContent =
          report.checks[i].passed ? form.dataset.claimCorrect : form.dataset.claimReview;
        summary.hidden = false;
        fields[i].setAttribute("aria-describedby", summary.id);
      });
      download.hidden = false;
    });
    download.addEventListener("click", () => {
      if (!report) return;
      const link = document.createElement("a");
      const url = URL.createObjectURL(new Blob([JSON.stringify(report, null, 2) + "\n"],
        {type: "application/json;charset=utf-8"}));
      link.href = url;
      link.download = "academy-career-evidence.json";
      document.body.append(link);
      link.click();
      link.remove();
      setTimeout(() => URL.revokeObjectURL(url), 30000);
    });
  }
}
