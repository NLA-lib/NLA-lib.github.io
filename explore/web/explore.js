'use strict';
(async function () {
  const root = document.body.dataset.root || './';
  const api = root + 'api/v1/';
  import(new URL(root+'definition-previews.js',location.href).href).catch(()=>{});
  const read = async name => {
    const version = name === 'search-index.json' ? document.body.dataset.searchVersion : document.body.dataset.snapshot;
    const response = await fetch(api + name + '?v=' + version);
    if (!response.ok) throw new Error('Could not load ' + name);
    const data = await response.json();
    if (data.snapshot && data.snapshot.extraction_sha256 !== document.body.dataset.snapshot)
      throw new Error('Search snapshot differs from this page. Reload to use one release.');
    return data;
  };
  const picker = document.querySelector('.model-guarantee-picker');
  if (picker && location.pathname.endsWith('/matrix-vector-oracle/') && location.hash === '#pairwise-matvec-oracle') {
    location.replace('../level-one-blas/#pairwise-blas');
    return;
  }
  if (picker) {
    const choices = Array.from(picker.querySelectorAll('a'));
    const select = () => {
      const selected = choices.find(link => link.hash === location.hash) || choices[0];
      for (const link of choices) {
        document.getElementById(link.hash.slice(1)).hidden = link !== selected;
        if (link === selected) link.setAttribute('aria-current', 'true');
        else link.removeAttribute('aria-current');
      }
    };
    picker.addEventListener('click', event => {
      const link = event.target.closest('a');
      if (!link || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || event.button !== 0) return;
      event.preventDefault();
      if (location.hash !== link.hash) history.replaceState(history.state, '', link.hash);
      select();
    });
    window.addEventListener('hashchange', select);
    window.addEventListener('popstate', select);
    select();
  }
  const params = new URLSearchParams(location.search);
  if (location.hash.startsWith('#open/')) {
    try {
      const links = await read('legacy-links.json');
      const key = decodeURIComponent(location.hash.slice(6));
      location.replace(links.modules[key] || root + 'library/modules/');
    } catch (_) { location.replace(root + 'library/modules/'); }
    return;
  }
  const old = /^#([rdma])\/([^?]+)(?:\?(.*))?$/.exec(location.hash);
  if (old) {
    try {
      const links = await read('legacy-links.json');
      const kinds = {r: 'results', d: 'declarations', m: 'modules', a: 'algorithms'};
      const picked = new URLSearchParams(old[3] || '').get('s');
      const key = decodeURIComponent(old[2]);
      const target = (picked && links.declarations[picked]) ||
        (old[1] === 'r' && links.result_focus[key]) || links[kinds[old[1]]][key];
      if (target) { location.replace(target); return; }
    } catch (_) { /* The static page remains readable when metadata is unavailable. */ }
  }
  function renderMath(math) {
    if (window.katex) window.katex.render(math.textContent, math, {
      // One semantic tree keeps theorem formulas intact when selected or pasted as rich text.
      output: math.closest('.theorem-viewer') ? 'mathml' : 'htmlAndMathml',
      displayMode: math.classList.contains('display'), throwOnError: false, trust: false
    });
  }
  for (const math of document.querySelectorAll('.math')) renderMath(math);
  function revealSection() {
    let target;
    try { target = document.getElementById(decodeURIComponent(location.hash.slice(1))); } catch (_) { return; }
    if (!target) return;
    if (target.classList.contains('explorer-result-reference')) {
      const statement = target.querySelector(':scope > details');
      if (statement) statement.open = true;
    }
    for (let node = target; node; node = node.parentElement) if (node.tagName === 'DETAILS') node.open = true;
    target.scrollIntoView();
  }
  revealSection();
  window.addEventListener('hashchange', revealSection);
  function titleLink(item) {
    const link = document.createElement('a'); link.href = item.url;
    for (const part of item.title.split(/(\$\$.*?\$\$|\$[^$\n]+\$|`[^`]+`)/)) {
      if (part.startsWith('$')) {
        const math = document.createElement('span'); math.className = 'math';
        math.textContent = part.replace(/^\$+|\$+$/g, ''); renderMath(math); link.append(math);
      } else if (part.startsWith('`')) {
        const code = document.createElement('code'); code.textContent = part.slice(1, -1); link.append(code);
      } else link.append(document.createTextNode(part));
    }
    return link;
  }
  let searchPromise;
  function getSearch() {
    if (!searchPromise) searchPromise = read('search-index.json').then(data => window.NlaSearch.create(data.entries, data.synonyms)).catch(error => { searchPromise = null; throw error; });
    return searchPromise;
  }
  const headerInput = document.getElementById('site-query');
  const quick = document.getElementById('quick-search');
  if (headerInput && quick) {
    headerInput.addEventListener('focus', () => { getSearch().catch(() => {}); }, {once: true});
    // The full search index is large. Fetch it only when someone uses search.
    let timer, revision = 0;
    headerInput.addEventListener('input', () => {
      clearTimeout(timer);
      const current = ++revision;
      if (!headerInput.value.trim()) { quick.hidden = true; return; }
      timer = setTimeout(async () => {
        const query = headerInput.value.trim();
        quick.textContent = 'Searching…'; quick.hidden = false;
        try {
          const searchIndex = await getSearch();
          if (current !== revision) return;
          const results = searchIndex(query);
          const list = document.createElement('ul');
          for (const item of results.entries.slice(0, 6)) {
            const li = document.createElement('li');
            const link = titleLink(item);
            li.append(link); list.append(li);
          }
          const note = document.createElement('p');
          const all = document.createElement('a'); all.href = root + 'search/?q=' + encodeURIComponent(query);
          all.textContent = results.entries.length ? `See all ${results.entries.length} ${results.related ? 'related ' : ''}results` : 'No results. Try a shorter term.';
          note.append(all); quick.replaceChildren(list, note); quick.hidden = false;
        } catch (_) { quick.textContent = 'Search could not load. Submit to retry.'; quick.hidden = false; }
      }, 180);
    });
    headerInput.addEventListener('keydown', event => { if (event.key === 'Escape') { clearTimeout(timer); revision++; quick.hidden = true; } });
  }
  const form = document.getElementById('library-search');
  if (!form) return;
  const status = document.getElementById('search-status');
  const output = document.getElementById('search-results');
  const more = document.getElementById('more-results');
  form.elements.q.value = params.get('q') || '';
  form.elements.kind.value = params.get('kind') || '';
  const facetFilters = [...form.querySelectorAll('select[data-facet]')];
  for (const filter of facetFilters) filter.value = params.get(filter.dataset.facet) || '';
  let index;
  try { index = await getSearch(); }
  catch (_) { status.textContent = 'Search data could not be loaded. Reload to retry.'; return; }
  let matched = [], shown = 0, related = false;
  function append() {
    for (const item of matched.slice(shown, shown + 40)) {
      const li = document.createElement('li');
      const link = titleLink(item);
      const summary = document.createElement('p'); summary.textContent = item.summary || item.kind;
      li.append(link, summary); output.append(li);
    }
    shown = Math.min(shown + 40, matched.length); more.hidden = shown >= matched.length;
    status.textContent = !form.elements.q.value.trim() && !facetFilters.some(filter => filter.value) ? 'Enter a mathematical term or Lean name.' : `${matched.length} ${related ? 'related ' : ''}results; showing ${shown}.`;
  }
  function search() {
    const q = form.elements.q.value.trim();
    const kind = form.elements.kind.value;
    const chosen = facetFilters.filter(filter => filter.value);
    const result = index(q, kind, chosen.map(filter => filter.dataset.facet + ':' + filter.value)); matched = result.entries; related = result.related;
    output.replaceChildren(); shown = 0; append();
    const query = new URLSearchParams(); if (q) query.set('q', q); if (kind) query.set('kind', kind);
    for (const filter of chosen) query.set(filter.dataset.facet, filter.value);
    history.replaceState(null, '', location.pathname + (query.size ? '?' + query : ''));
  }
  let timer;
  form.addEventListener('input', () => { clearTimeout(timer); timer = setTimeout(search, 180); });
  form.addEventListener('submit', e => { e.preventDefault(); clearTimeout(timer); search(); });
  more.addEventListener('click', append);
  search();
})();

// Keep the full outline available without JS. Filtering preserves the path to each match.
(() => {
  const map = document.querySelector('.explorer-map');
  if (!map) return;
  const controls = map.querySelector('.map-controls');
  const input = controls.querySelector('input');
  const sections = [...map.querySelectorAll('section')];
  const nodes = parent => [...parent.querySelectorAll(':scope > [data-map-node]')];
  const titles = new Map([...map.querySelectorAll('[data-map-node]')].map(node =>
    [node, (node.firstElementChild.textContent + ' ' + node.dataset.aliases).toLowerCase()]));
  function filter() {
    const query = input.value.trim().toLowerCase();
    function visit(node, inherited) {
      const match = inherited || titles.get(node).includes(query);
      const branch = node.querySelector(':scope > .map-children');
      const childMatch = branch && nodes(branch).map(child => visit(child, match)).some(Boolean);
      node.hidden = !match && !childMatch;
      if (branch) node.open = !!query && !node.hidden;
      return !node.hidden;
    }
    for (const section of sections) {
      const match = section.querySelector('h2').textContent.toLowerCase().includes(query);
      section.hidden = !nodes(section).map(node => visit(node, match)).some(Boolean);
    }
    map.querySelector('[role=status]').hidden = sections.some(section => !section.hidden);
  }
  controls.hidden = false;
  input.value = new URL(location.href).searchParams.get('filter') || '';
  input.addEventListener('input', () => {
    const url = new URL(location.href);
    if (input.value.trim()) url.searchParams.set('filter', input.value.trim());
    else url.searchParams.delete('filter');
    history.replaceState(history.state, '', url);
    filter();
  });
  for (const button of controls.querySelectorAll('button')) {
    button.addEventListener('click', () => {
      for (const node of map.querySelectorAll('details:not([hidden])')) node.open = button.hasAttribute('data-expand');
    });
  }
  filter();
})();
