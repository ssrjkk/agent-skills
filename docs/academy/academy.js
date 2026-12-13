/* One small static lab. No network calls or user-entered data. */
(function () {
  "use strict";
  const form = document.querySelector("[data-qa-case]");
  if (!form) return;
  const messages = JSON.parse(form.dataset.messages);
  const feedback = document.getElementById("qa-feedback");
  const progress = document.getElementById("qa-progress");
  const download = form.querySelector(".ac-download");
  const key = "agent-skills:academy:" + form.dataset.qaCase;
  let verified = false;

  function complete(message) {
    verified = true;
    feedback.textContent = message;
    progress.textContent = messages.done;
    download.hidden = false;
  }
  try {
    if (window.localStorage.getItem(key) === "verified") {
      const answer = form.querySelector('input[data-fails="true"]');
      if (answer) {
        answer.checked = true;
        complete(messages.restore);
      }
    }
  } catch (_) { /* The exercise also works without storage. */ }

  form.addEventListener("change", function () {
    verified = false;
    feedback.textContent = "";
    download.hidden = true;
  });
  form.addEventListener("submit", function (event) {
    event.preventDefault();
    const selected = form.querySelector('input[name="basket"]:checked');
    if (!selected) { feedback.textContent = messages.none; return; }
    if (selected.dataset.fails !== "true") {
      feedback.textContent = messages.wrong;
      return;
    }
    try {
      window.localStorage.setItem(key, "verified");
      window.dispatchEvent(new Event("academy:verified"));
      complete(messages.correct);
    } catch (_) {
      complete(messages.correct + " " + messages.local_error);
    }
  });
  download.addEventListener("click", function () {
    if (!verified) return;
    const url = URL.createObjectURL(new Blob([form.dataset.report], {type: "text/markdown;charset=utf-8"}));
    const link = document.createElement("a");
    link.href = url;
    link.download = form.dataset.qaCase + ".md";
    document.body.appendChild(link);
    link.click();
    link.remove();
    setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
  });
  form.hidden = false;
}());
