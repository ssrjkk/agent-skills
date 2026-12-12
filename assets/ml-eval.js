// Static practice. Submissions are evaluated locally and never sent or stored.
(() => {
  'use strict';
  const form = document.querySelector('[data-ml-exercise]');
  const solution = document.querySelector('[data-ml-solution]');
  const result = form?.querySelector('[data-ml-result]');
  if (!form || !solution || !result) return;
  const messages = JSON.parse(form.dataset.messages);
  const integer = /^[0-9]{1,3}$/;

  function clearFeedback() {
    result.textContent = '';
    delete result.dataset.state;
    solution.open = false;
    solution.hidden = true;
  }

  form.addEventListener('input', clearFeedback);
  form.addEventListener('submit', (event) => {
    event.preventDefault();
    const inputs = new FormData(form);
    const a = String(inputs.get('mae-a') ?? '').trim();
    const b = String(inputs.get('mae-b') ?? '').trim();
    const model = inputs.get('model');
    let state = 'correct';
    if (!integer.test(a) || !integer.test(b) || !['a', 'b'].includes(model)) {
      state = 'missing';
    } else if (Number(a) !== Number(form.dataset.a) || Number(b) !== Number(form.dataset.b)) {
      state = 'calculation';
    } else if (model !== form.dataset.winner) {
      state = 'selection';
    }
    result.dataset.state = state;
    result.textContent = messages[state];
    solution.hidden = state !== 'correct';
    solution.open = state === 'correct';
  });
  clearFeedback();
  form.hidden = false;
})();
