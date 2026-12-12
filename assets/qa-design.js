(function () {
  "use strict";
  const form = document.querySelector("[data-qa-design]");
  if (!form) return;
  const messages = JSON.parse(form.dataset.messages);
  const labels = JSON.parse(form.dataset.outcomes);
  const minimum = Number(form.dataset.minimum);
  const discountFrom = Number(form.dataset.discountFrom);
  const maximum = Number(form.dataset.maximum);
  const needed = new Set([minimum - 1, minimum, discountFrom - 1, discountFrom, maximum, maximum + 1]);
  const rows = Array.from(form.querySelectorAll("select[data-quantity]"));
  const status = document.getElementById("design-status");
  const download = form.querySelector("[data-design-download]");
  const key = "agent-skills:academy:" + form.dataset.qaDesign;
  const answer = quantity => quantity < minimum || quantity > maximum ? "rejected" :
    quantity < discountFrom ? "regular" : "discount";
  const selection = () => rows.filter(row => row.value).map(row => [Number(row.dataset.quantity), row.value]);

  function setOutcome(message, accepted) {
    status.textContent = message;
    download.hidden = !accepted;
  }
  function verify() {
    const selected = selection();
    if (selected.length !== needed.size) return messages.count;
    if (selected.some(([quantity]) => !needed.has(quantity))) return messages.wrong_set;
    if (selected.some(([quantity, expected]) => expected !== answer(quantity))) return messages.wrong_outcome;
    return "";
  }

  form.addEventListener("change", function () { setOutcome("", false); });
  form.addEventListener("submit", function (event) {
    event.preventDefault();
    const issue = verify();
    if (issue) { setOutcome(issue, false); return; }
    let message = messages.success;
    try { window.localStorage.setItem(key, "verified"); window.dispatchEvent(new Event("academy:verified")); }
    catch (_) { message += " " + messages.not_saved; }
    setOutcome(message, true);
  });
  try {
    if (window.localStorage.getItem(key) === "verified") {
      for (const row of rows) {
        const quantity = Number(row.dataset.quantity);
        if (needed.has(quantity)) row.value = answer(quantity);
      }
      if (!verify()) setOutcome(messages.restored, true);
    }
  } catch (_) { /* Checking and download also work without storage. */ }

  download.addEventListener("click", function () {
    if (download.hidden || verify()) return;
    const body = [
      "# " + form.dataset.title, "", form.dataset.setup, "", form.dataset.qaDesign, "",
      form.dataset.ruleText, "", "| " + form.dataset.quantityLabel + " | " + form.dataset.resultLabel + " |",
      "| --- | --- |", ...selection().map(([quantity, expected]) => "| " + quantity + " | " + labels[expected] + " |"),
      "",
    ].join("\n");
    const url = URL.createObjectURL(new Blob([body], {type: "text/markdown;charset=utf-8"}));
    const link = document.createElement("a");
    link.href = url;
    link.download = form.dataset.qaDesign + ".md";
    document.body.appendChild(link);
    link.click();
    link.remove();
    setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
  });
  form.hidden = false;
}());
