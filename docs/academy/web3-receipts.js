// Read-only simulation. No wallet APIs, RPC or transactions. Only a local completion marker is saved.
(() => {
  'use strict';
  const form = document.querySelector('[data-receipt-exercise]');
  const solution = document.querySelector('[data-receipt-solution]');
  const result = form?.querySelector('[data-receipt-result]');
  if (!form || !solution || !result) return;
  const messages = JSON.parse(form.dataset.messages);
  const fields = Array.from(form.querySelectorAll('select[data-outcome]'));
  if (fields.length !== 3) return;
  function reset() {
    delete result.dataset.state;
    result.textContent = '';
    solution.open = false;
    solution.hidden = true;
  }
  form.addEventListener('change', reset);
  form.addEventListener('submit', (event) => {
    event.preventDefault();
    let state = 'correct';
    if (fields.some((field) => !field.value)) state = 'missing';
    else if (fields.some((field) => field.value !== field.dataset.outcome)) state = 'wrong';
    result.dataset.state = state;
    result.textContent = messages[state];
    solution.hidden = state !== 'correct';
    solution.open = state === 'correct';
    if (state === 'correct') {
      try { window.localStorage.setItem('agent-skills:academy:web3-receipts-01-v1', 'verified'); window.dispatchEvent(new Event("academy:verified")); }
      catch (_) { if (messages.not_saved) result.textContent += " " + messages.not_saved; }
    }
  });
  reset();
  form.hidden = false;
})();
