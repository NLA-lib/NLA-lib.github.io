'use strict';
(() => {
  const picker = document.getElementById('computation-model');
  const models = picker ? Array.from(picker.options, option => option.value) : [];
  // A retired model id selects the model that replaced it; an unknown one selects the first.
  const retired = new Map(picker ? Array.from(picker.options).flatMap(option =>
    (option.dataset.aliases || '').split(' ').filter(Boolean).map(alias => [alias, option.value])) : []);
  const primaryViewer = document.querySelector('.theorem-viewer');
  const primaryParam = primaryViewer && 'model.' + primaryViewer.dataset.resultId;
  const theoremModels = Array.from(document.querySelectorAll('[data-theorem-picker]'), (fieldset) => {
    const viewer = fieldset.closest('.theorem-viewer');
    const resultId = viewer.dataset.resultId;
    const name = 'model.' + resultId;
    const choices = Array.from(fieldset.querySelectorAll('input[type="radio"]'));
    const panels = viewer.querySelectorAll('[data-theorem-model]');
    const corollaries = document.querySelectorAll('[data-corollary-for="' + CSS.escape(resultId) + '"]');
    const permalink = document.getElementById(resultId).querySelector('.statement-permalink');
    fieldset.hidden = false;
    viewer.querySelector('[data-theorem-fallback]').hidden = true;
    for (const label of viewer.querySelectorAll('.theorem-model-name')) label.hidden = true;

    fieldset.addEventListener('change', ({ target }) => {
      const url = new URL(location.href);
      if (url.searchParams.get(name) === target.value) return;
      url.searchParams.set(name, target.value);
      history.replaceState(history.state, '', url);
      applyModel();
    });

    return (url) => {
      const target = fragmentTarget()?.closest('[data-corollary-for]');
      const corollaryModel = target?.dataset.corollaryFor === resultId ? target.dataset.corollaryModel : null;
      const asked = url.searchParams.get(name) ?? (viewer === primaryViewer ?
        url.searchParams.get('model') || fragmentTarget()?.closest('[data-cg-model]')?.dataset.cgModel : null) ?? corollaryModel;
      const selected = choices.find(choice => choice.value === asked ||
        (choice.dataset.aliases || '').split(' ').includes(asked)) || choices[0];
      selected.checked = true;
      for (const panel of panels) panel.hidden = panel.dataset.theoremModel !== selected.value;
      const query = new URLSearchParams([[name, selected.value]]);
      if (permalink) permalink.href = '?' + query + '#' + resultId;
      for (const card of corollaries) {
        card.hidden = !!card.dataset.corollaryModel && card.dataset.corollaryModel !== selected.value;
        card.querySelector('.statement-permalink').href = '?' + query + '#' + card.id;
      }
    };
  });
  document.addEventListener('click', async (event) => {
    const link = event.target.closest('[data-copy-link]');
    if (!link || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    try {
      await navigator.clipboard.writeText(new URL(link.getAttribute('href'), location.href).href);
      const status = link.parentElement.querySelector('.copy-link-status');
      status.textContent = 'Link copied';
      setTimeout(() => { status.textContent = ''; }, 2000);
    } catch {
      location.assign(link.href);
    }
  });
  for (const card of document.querySelectorAll('.statement-overview')) {
    const details = card.querySelector('.explorer-result-details');
    const summary = details.querySelector('summary');
    const toggle = summary.querySelector('.statement-expand');
    const link = summary.querySelector('a');
    toggle.addEventListener('click', event => {
      event.preventDefault(); event.stopPropagation(); details.open = !details.open;
    });
    details.addEventListener('toggle', () => {
      toggle.setAttribute('aria-expanded', String(details.open));
      toggle.setAttribute('aria-label', details.open ? 'Collapse statement' : 'Expand statement');
      toggle.querySelector('span').textContent = details.open ? '↑' : '↓';
    });
    card.addEventListener('click', event => {
      if (event.defaultPrevented || event.target.closest('button,a,input,select,textarea') || window.getSelection()?.toString()) return;
      if (event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      location.assign(link.href);
    });
    // Keep native links (including modified clicks) and buttons independent.
    summary.addEventListener('click', event => {
      if (event.target.closest('a,button,input,select,textarea')) return;
      event.preventDefault();
      if (!event.ctrlKey && !event.metaKey && !event.shiftKey && !event.altKey) location.assign(link.href);
    });
  }
  function fragmentTarget() {
    try { return document.getElementById(decodeURIComponent(location.hash.slice(1))); }
    catch { return null; }
  }
  function revealFragment() {
    const target = fragmentTarget();
    for (let node = target; node; node = node.parentElement) {
      if (node.tagName === 'DETAILS') node.open = true;
    }
    return target;
  }
  function applyModel() {
    const url = new URL(location.href);
    for (const update of theoremModels) update(url);
    const targetModel = fragmentTarget()?.closest('[data-cg-model]')?.dataset.cgModel;
    const requested = (primaryParam && url.searchParams.get(primaryParam)) || url.searchParams.get('model');
    const viewerModel = primaryViewer?.querySelector('[data-theorem-picker] input:checked')?.value ||
      primaryViewer?.querySelector('[data-single-model]')?.dataset.singleModel;
    const asked = retired.get(requested) || requested;
    const value = viewerModel || (models.includes(asked) ? asked : (targetModel || models[0]));
    for (const link of document.querySelectorAll('[data-peer-models]')) {
      const target = new URL(link.href);
      if (value && link.dataset.peerModels.split(' ').includes(value)) target.searchParams.set('model', value);
      else target.searchParams.delete('model');
      link.href = target.pathname + target.search;
    }
    if (picker) {
      picker.value = value;
      document.getElementById('model-status').textContent = 'Showing ' + picker.selectedOptions[0].textContent;
    }
    if (value) for (const section of document.querySelectorAll('[data-cg-model]')) section.hidden = section.dataset.cgModel !== value;
    if (value) for (const link of document.querySelectorAll('[data-model-link]')) {
      const target = new URL(link.href);
      target.searchParams.set('model', value);
      link.href = target.pathname + target.search + target.hash;
    }
    revealFragment();
  }
  if (picker) picker.addEventListener('change', () => {
    const url = new URL(location.href);
    if (primaryParam) url.searchParams.delete(primaryParam);
    url.searchParams.set('model', picker.value);
    history.replaceState(history.state, '', url);
    applyModel();
  });
  // Browsers restore saved form values after popstate; let the URL win afterward.
  window.addEventListener('popstate', () => setTimeout(applyModel, 0));
  window.addEventListener('pageshow', applyModel);
  window.addEventListener('hashchange', () => {
    applyModel();
    revealFragment()?.scrollIntoView({ block: 'start' });
  });
  applyModel();
})();
