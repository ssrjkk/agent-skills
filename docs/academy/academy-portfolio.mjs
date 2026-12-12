// Deliberately retain only fixed labels, validated numbers and verdicts.
export const MAX_BYTES = 65536;
export const MAX_REPORTS = 12;
const object = value => value !== null && typeof value === "object" && !Array.isArray(value);
const integer = (value, min = 0, max = 10000) => Number.isSafeInteger(value) && value >= min && value <= max;
const QUALIX = "4b095ef1109e707256c86a305596e746330f2725";
const WEB3 = ["first_seen", "after_fork", "seen_again", "threshold_reached", "foreign_chain"];
const ORDER = ["qa", "qualix", "ml", "ml-threshold", "web3", "web3-ledger", "career"];

function accuracy(metrics, total) {
  const fields = ["true_positive", "true_negative", "false_positive", "false_negative"];
  if (!object(metrics) || !fields.every(key => integer(metrics[key])) ||
      fields.reduce((sum, key) => sum + metrics[key], 0) !== total) {
    throw new Error("Invalid evaluation counts");
  }
  const correct = metrics.true_positive + metrics.true_negative;
  if (typeof metrics.accuracy !== "number" || Math.abs(metrics.accuracy - correct / total) > 1e-9) {
    throw new Error("Inconsistent accuracy");
  }
  return correct;
}

export function summarize(report) {
  if (!object(report)) throw new Error("Expected a report");
  if (report.source_commit === QUALIX && report.operation === "GET /api/v1/users" &&
      report.scope === "offline synthetic response, required fields and strict types only") {
    if (typeof report.valid !== "boolean" || !Array.isArray(report.errors) || report.errors.length > 100 ||
        !report.errors.every(error => typeof error === "string" && error.length > 0) ||
        report.valid !== (report.errors.length === 0)) throw new Error("Invalid Qualix report");
    return {id: "qualix", passed: report.valid, errors: report.errors.length};
  }
  if (report.schema !== 1 || report.scope !== "local_synthetic_exercise") {
    throw new Error("Unsupported report");
  }
  if (report.lab === "qa-order-lifecycle" && report.version === 1) {
    const checks = report.checks;
    if (!["correct", "regression"].includes(report.fixture) || !Array.isArray(checks) ||
        !integer(checks.length, 1, 256) || !checks.every(check => object(check) &&
          typeof check.id === "string" && check.id.length > 0 &&
          ["pass", "fail", "error", "skip", "expected_failure"].includes(check.status))) {
      throw new Error("Invalid QA report");
    }
    const passed = checks.filter(check => check.status === "pass").length;
    if (report.passed !== (passed === checks.length)) throw new Error("Inconsistent QA outcome");
    return {id: "qa", fixture: report.fixture, passed, total: checks.length};
  }
  if (report.lab === "career-claim-evidence" && report.version === 1) {
    const ids = ["api", "production", "mobile", "sql"];
    const checks = report.checks;
    if (!Array.isArray(checks) || checks.length !== ids.length ||
        !checks.every((check, i) => object(check) && check.id === ids[i] && typeof check.passed === "boolean")) {
      throw new Error("Invalid career practice report");
    }
    const passed = checks.filter(check => check.passed).length;
    if (report.passed !== (passed === checks.length)) throw new Error("Inconsistent career outcome");
    return {id: "career", passed, total: checks.length};
  }
  if (report.lab === "web3-event-reconciliation" && report.fixture === "training-event-ledger-v1") {
    const checks = report.checks;
    if (!Array.isArray(checks) || !integer(checks.length, 1, 256) || !checks.every(check =>
        object(check) && typeof check.id === "string" && ["pass", "fail", "error"].includes(check.status))) {
      throw new Error("Invalid Web3 reconciliation report");
    }
    const passed = checks.filter(check => check.status === "pass").length;
    if (report.passed !== (passed === checks.length)) throw new Error("Inconsistent reconciliation outcome");
    return {id: "web3-ledger", passed, total: checks.length};
  }
  if (report.lab === "web3-receipt-finality") {
    const checks = report.checks;
    if (!Array.isArray(checks) || checks.length !== WEB3.length ||
        !checks.every((check, i) => object(check) && check.id === WEB3[i] && typeof check.passed === "boolean")) {
      throw new Error("Invalid Web3 report");
    }
    const passed = checks.filter(check => check.passed).length;
    if (report.passed !== (passed === checks.length)) throw new Error("Inconsistent Web3 outcome");
    return {id: "web3", passed, total: checks.length};
  }
  if (report.lab === "ml-decision-threshold" && report.version === 1) {
    function checkedRow(row) {
      const fields = ["true_positive", "true_negative", "false_positive", "false_negative"];
      if (!object(row) || !fields.every(key => integer(row[key], 0, 10)) ||
          fields.reduce((sum, key) => sum + row[key], 0) !== 10 ||
          row.reviews !== row.true_positive + row.false_positive ||
          row.cost !== 4 * row.false_negative + row.false_positive) throw new Error("Invalid threshold metrics");
      return row;
    }
    const chosen = checkedRow(report.holdout), baseline = checkedRow(report.baseline);
    if (![40, 50, 60, 70, 80].includes(report.chosen_threshold) || chosen.threshold !== report.chosen_threshold ||
        baseline.threshold !== 70 || report.review_budget !== 5 ||
        report.holdout_budget_met !== (chosen.reviews <= 5)) throw new Error("Invalid threshold result");
    return {id: "ml-threshold", threshold: chosen.threshold, reviews: chosen.reviews,
      budget: 5, cost: chosen.cost, baselineCost: baseline.cost};
  }
  if (report.lab === "ml-evaluation-leakage" && report.version === 1) {
    if (!Number.isSafeInteger(report.split_seed) || !integer(report.test_count, 1) ||
        report.valid_demo?.feature !== "queue_busy" || report.valid_demo?.available_at_dispatch !== true ||
        report.leaked_demo?.feature !== "closure_flag" || report.leaked_demo?.available_at_dispatch !== false) {
      throw new Error("Invalid ML report");
    }
    const total = report.test_count;
    return {id: "ml", seed: report.split_seed, total,
      baseline: accuracy(report.majority_baseline, total),
      valid: accuracy(report.valid_demo.metrics, total),
      leaked: accuracy(report.leaked_demo.metrics, total)};
  }
  throw new Error("Unsupported lab or report version");
}

function labels(ru) {
  return {
    qa: ru ? "QA: жизненный цикл заказа" : "QA: order lifecycle",
    qualix: ru ? "Qualix: контракт API" : "Qualix: API contract",
    ml: ru ? "ML: утечка данных" : "ML: data leakage",
    "ml-threshold": ru ? "ML: порог решения" : "ML: decision threshold",
    web3: ru ? "Web3: квитанции и финальность" : "Web3: receipts and finality",
    career: ru ? "Карьера: доказательства навыков" : "Career: evidence for claims",
    "web3-ledger": ru ? "Web3: сверка событий" : "Web3: event reconciliation"
  };
}

export function line(row, ru) {
  const pct = value => new Intl.NumberFormat(ru ? "ru" : "en", {
    style: "percent", maximumFractionDigits: 1
  }).format(value / row.total);
  if (row.id === "ml") return ru
    ? `seed ${row.seed}, ${row.total} примеров: база ${pct(row.baseline)}, допустимый признак ${pct(row.valid)}, утечка ${pct(row.leaked)} (невалидный результат)`
    : `seed ${row.seed}, ${row.total} samples: baseline ${pct(row.baseline)}, valid feature ${pct(row.valid)}, leakage ${pct(row.leaked)} (invalid result)`;
  if (row.id === "ml-threshold") return ru
    ? `порог ${row.threshold}: ${row.reviews} проверок при лимите ${row.budget}, цена ${row.cost} против ${row.baselineCost} у базового порога`
    : `threshold ${row.threshold}: ${row.reviews} reviews with a budget of ${row.budget}, cost ${row.cost} vs baseline ${row.baselineCost}`;
  if (row.id === "qualix") return row.passed
    ? (ru ? "контракт пройден" : "contract passed")
    : (ru ? `нарушений: ${row.errors}` : `violations: ${row.errors}`);
  const variant = row.id === "qa" ? (row.fixture === "correct"
    ? (ru ? "исправленный пример: " : "corrected fixture: ")
    : (ru ? "пример с регрессией: " : "regression fixture: ")) : "";
  return variant + (ru ? `пройдено ${row.passed} из ${row.total}` : `${row.passed} of ${row.total} passed`);
}

export function markdown(rows, ru) {
  const title = ru ? "Портфолио практик Academy" : "Academy practice portfolio";
  const notice = ru
    ? "Локальная сводка по учебным отчётам. Не сертификат: происхождение файлов и личность автора не подтверждены."
    : "Local summary of practice reports. Not a credential: file provenance and author identity are not verified.";
  const names = labels(ru);
  const sorted = [...rows].sort((a,b) => ORDER.indexOf(a.id) - ORDER.indexOf(b.id));
  return `# ${title}\n\n${notice}\n\n${sorted.map(row => `- **${names[row.id]}**: ${line(row, ru)}`).join("\n")}\n`;
}

if (typeof document !== "undefined") {
  const app = document.querySelector("[data-portfolio]");
  if (app) {
    const ru = document.documentElement.lang === "ru";
    const names = labels(ru);
    const input = app.querySelector("input");
    const list = app.querySelector("ul");
    const status = app.querySelector("[role=status]");
    const download = app.querySelector("[data-export]");
    const clear = app.querySelector("[data-clear]");
    let rows = [];
    app.hidden = false;
    input.addEventListener("change", async () => {
      const files = Array.from(input.files);
      input.value = "";
      if (!files.length) return;
      if (files.length > MAX_REPORTS || rows.length + files.length > MAX_REPORTS) {
        status.textContent = ru ? "До 12 отчётов за одну сессию." : "Up to 12 reports per session.";
        return;
      }
      input.disabled = true;
      clear.disabled = true;
      let added = 0, skipped = 0, duplicates = 0;
      for (const file of files) {
        try {
          if (!integer(file.size, 1, MAX_BYTES)) throw new Error("File size");
          const row = summarize(JSON.parse(await file.text()));
          if (rows.some(known => JSON.stringify(known) === JSON.stringify(row))) {
            duplicates++;
            continue;
          }
          rows.push(row);
          const item = document.createElement("li");
          item.textContent = `${names[row.id]}: ${line(row, ru)}`;
          list.append(item);
          added++;
        } catch {
          skipped++;
        }
      }
      status.textContent = ru
        ? `Добавлено: ${added}. Повторных: ${duplicates}. Не принято: ${skipped}.`
        : `Added: ${added}. Duplicates: ${duplicates}. Rejected: ${skipped}.`;
      input.disabled = false;
      input.focus();
      download.disabled = clear.disabled = rows.length === 0;
    });
    clear.addEventListener("click", () => {
      rows = [];
      list.replaceChildren();
      status.textContent = ru ? "Список очищен." : "List cleared.";
      download.disabled = clear.disabled = true;
      input.focus();
    });
    download.addEventListener("click", () => {
      if (!rows.length) return;
      const link = document.createElement("a");
      const url = URL.createObjectURL(new Blob([markdown(rows, ru)], {type: "text/markdown;charset=utf-8"}));
      link.href = url;
      link.download = "academy-portfolio.md";
      document.body.append(link);
      link.click();
      link.remove();
      setTimeout(() => URL.revokeObjectURL(url), 30000);
    });
  }
}
