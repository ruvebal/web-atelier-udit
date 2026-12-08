(() => {
  const body = document.body;
  if (!body.classList.contains('cr-deck')) return;

  const STORAGE_KEY = 'cr-deck-bg-only';
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'cr-bg-toggle';
  button.setAttribute('aria-pressed', 'false');
  button.title = 'Show background only (B)';
  button.innerHTML =
    '<span class="cr-bg-toggle__icon" aria-hidden="true"></span>' +
    '<span class="cr-bg-toggle__label" data-label-show>Background</span>' +
    '<span class="cr-bg-toggle__label cr-bg-toggle__label--restore" data-label-hide hidden>Show UI</span>';

  const setMode = (on) => {
    body.classList.toggle('cr-deck--bg-only', on);
    button.setAttribute('aria-pressed', on ? 'true' : 'false');
    button.querySelector('[data-label-show]').hidden = on;
    button.querySelector('[data-label-hide]').hidden = !on;
    button.title = on ? 'Show slides and chrome (B)' : 'Show background only (B)';
    try {
      sessionStorage.setItem(STORAGE_KEY, on ? '1' : '0');
    } catch {
      /* ignore */
    }
  };

  button.addEventListener('click', () => {
    setMode(!body.classList.contains('cr-deck--bg-only'));
  });

  document.addEventListener('keydown', (event) => {
    if (event.defaultPrevented || event.metaKey || event.ctrlKey || event.altKey) return;
    const tag = (event.target && event.target.tagName) || '';
    if (/^(INPUT|TEXTAREA|SELECT)$/.test(tag) || event.target?.isContentEditable) return;
    if (event.key === 'b' || event.key === 'B') {
      event.preventDefault();
      setMode(!body.classList.contains('cr-deck--bg-only'));
    }
    if (event.key === 'Escape' && body.classList.contains('cr-deck--bg-only')) {
      setMode(false);
    }
  });

  document.body.append(button);

  try {
    if (sessionStorage.getItem(STORAGE_KEY) === '1') setMode(true);
  } catch {
    /* ignore */
  }
})();
