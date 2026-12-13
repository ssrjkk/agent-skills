(function () {
  "use strict";
  const form = document.querySelector("[data-api-practice]");
  if (!form) return;
  const text = JSON.parse(form.dataset.messages);
  const status = document.getElementById("api-status");
  const results = document.getElementById("api-results");
  const submit = form.querySelector("button");
  const input = form.querySelector("input");
  const cases = [2999, 3000, 3001];
  const format = new Intl.NumberFormat(document.documentElement.lang);
  const currency = value => format.format(value) + " ₽";

  let pending = null;

  async function readFixture(url, signal) {
    const response = await fetch(url, {credentials: "omit", signal});
    if (!response.ok) throw new Error("Fixture HTTP " + response.status);
    const data = await response.json();
    if (data.schema !== 1 || data.case_id !== "qa-checkout-01" || data.version !== 1 ||
        !Array.isArray(data.cases) || data.cases.length !== cases.length ||
        !data.cases.every((row, index) => row && row.subtotal_rub === cases[index] &&
          Number.isInteger(row.shipping_rub) && row.shipping_rub >= 0)) {
      throw new Error("Unexpected fixture format");
    }
    return data.cases;
  }

  function compare(rows, expect) {
    return rows.map((row, index) => ({
      subtotal: row.subtotal_rub,
      expected: expect[index],
      actual: row.shipping_rub,
      ok: expect[index] === row.shipping_rub,
    }));
  }

  function addRows(title, comparisons) {
    const section = document.createElement("section");
    const heading = document.createElement("h2");
    heading.textContent = title;
    section.append(heading);
    const table = document.createElement("table");
    table.setAttribute("aria-label", title);
    const header = table.createTHead().insertRow();
    for (const label of [text.case, text.want, text.got, text.verdict]) {
      const th = document.createElement("th");
      th.scope = "col";
      th.textContent = label;
      header.append(th);
    }
    const body = table.createTBody();
    for (const row of comparisons) {
      const tr = body.insertRow();
      for (const value of [currency(row.subtotal), currency(row.expected), currency(row.actual), row.ok ? text.passed : text.failed]) {
        tr.insertCell().textContent = value;
      }
      tr.dataset.passed = String(row.ok);
    }
    section.append(table);
    results.append(section);
  }

  input.addEventListener("input", function () {
    if (pending) pending.abort();
    pending = null;
    results.replaceChildren();
    status.textContent = text.idle;
    submit.disabled = false;
  });

  form.addEventListener("submit", async function (event) {
    event.preventDefault();
    const expected = input.valueAsNumber;
    if (submit.disabled || !input.checkValidity() || !Number.isInteger(expected)) return;
    const attempt = new AbortController();
    pending = attempt;
    results.replaceChildren();
    submit.disabled = true;
    status.textContent = text.running;
    try {
      const [before, after] = await Promise.all([
        readFixture("qa-api-observed.json", attempt.signal),
        readFixture("qa-api-corrected.json", attempt.signal),
      ]);
      if (pending !== attempt) return;
      const expectedValues = [299, expected, 0];
      const observed = compare(before, expectedValues);
      const corrected = compare(after, expectedValues);
      addRows(text.observed, observed);
      addRows(text.corrected, corrected);
      const correctedPasses = corrected.every(row => row.ok);
      const verified = expected === 0 && correctedPasses && observed[0].ok && !observed[1].ok && observed[2].ok;
      status.textContent = expected !== 0 ? text.wrong : verified ? text.ok : text.error;
      if (verified) {
        try { window.localStorage.setItem("agent-skills:academy:" + form.dataset.apiPractice, "verified"); window.dispatchEvent(new Event("academy:verified")); }
        catch (_) { if (text.not_saved) status.textContent += " " + text.not_saved; }
      }
    } catch (_) {
      if (pending === attempt) {
        results.replaceChildren();
        status.textContent = text.error;
      }
    } finally {
      if (pending === attempt) {
        pending = null;
        submit.disabled = false;
      }
    }
  });
  form.hidden = false;
}());
