(() => {
  const $ = id => document.getElementById(id);
  const state = {groups: [], selected: null, visible: []};
  const text = (node, value) => { node.textContent = value == null ? '' : String(value); };
  const esc = value => String(value).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const yesNo = value => value === true ? 'YES' : value === false ? 'NO' : 'Not parsed';
  const safeStatus = value => value === 'ok' ? 'Recorded' : ['format_error','parse_failure'].includes(value) ? 'Format error' : ['transport_error','infrastructure_failure'].includes(value) ? 'Connection error' : value || 'Not recorded';
  let overview = null;

  async function getJSON(path) {
    const response = await fetch(path, {cache: 'no-store'});
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || `Request failed (${response.status})`);
    return data;
  }

  function setMetric(summary) {
    overview = summary;
    text($('metric-groups'), summary.groups);
    text($('metric-images'), 162);
    text($('metric-responses'), summary.core_responses + summary.gui_responses);
    text($('metric-core'), `${summary.core_responses} / ${summary.core_slots}`);
    text($('metric-gui'), `${summary.gui_responses} / ${summary.gui_slots}`);
    text($('metric-model'), summary.model);
    renderMetrics('core');
  }

  function renderMetrics(suite) {
    if (!overview) return;
    const gui = suite === 'gui';
    const metrics = gui ? overview.gui_metrics : overview.core_metrics;
    const rows = [
      ['image','Full screenshot'],
      ['dom_text','Visible DOM text'],
      ['question_only','Question only'],
    ];
    $('evaluation-rows').replaceChildren();
    for (const [key,label] of rows) {
      const m = metrics[key] || {};
      const attempts = Number(m.attempts || 0), valid = Number(m.valid || 0);
      const correct = Math.round(Number(m.accuracy || 0) * valid);
      const parsedRate = valid ? `${(Number(m.accuracy || 0) * 100).toFixed(1)}%` : '—';
      const allRate = attempts ? `${(Number(m.accuracy_all_attempts || 0) * 100).toFixed(1)}%` : '—';
      const row = document.createElement('tr');
      row.innerHTML = `<td>${esc(label)}</td><td>${correct} / ${attempts}</td><td class="rate">${allRate}</td><td>${parsedRate}<span class="secondary-rate">among ${valid} parsed</span></td><td>${Number(m.parse_failures || 0)}</td><td>${Number(m.infrastructure_failures || 0)}</td>`;
      $('evaluation-rows').append(row);
    }
    $('show-core-metrics').classList.toggle('selected', !gui);
    $('show-gui-metrics').classList.toggle('selected', gui);
    text($('evaluation-footnote'), gui ? 'GUI extension: 18 screenshots × 3 controls, only 6 triplets. Treat these small-sample rates as descriptive; format failures count as incorrect in all-attempt accuracy.' : 'Core benchmark: 144 screenshots × 3 controls. Accuracy treats format failures as incorrect; infrastructure failures are shown separately.');
  }

  function applyFilters() {
    const domain = $('domain-filter').value;
    const family = $('family-filter').value;
    const query = $('search-filter').value.trim().toLowerCase();
    state.visible = state.groups.filter(group => {
      const normalizedDomain = group.domain.toLowerCase().replace('gui ', '');
      return (domain === 'all' || normalizedDomain === domain) &&
        (family === 'all' || group.family === family) &&
        (!query || `${group.id} ${group.question} ${group.domain} ${group.family}`.toLowerCase().includes(query));
    });
    renderGroupList();
  }

  function renderGroupList() {
    const list = $('group-list');
    list.replaceChildren();
    text($('visible-count'), `${state.visible.length}`);
    text($('group-count'), `${state.visible.length} triplets`);
    if (!state.visible.length) {
      const p = document.createElement('p'); p.className = 'filter-help'; p.textContent = 'No cases match these filters. Try clearing the search or choosing another case type.'; list.append(p); return;
    }
    for (const group of state.visible) {
      const button = document.createElement('button');
      button.className = 'group-option'; button.type = 'button'; button.setAttribute('role', 'option');
      button.setAttribute('aria-selected', String(state.selected === group.id));
      const title = document.createElement('strong'); title.textContent = group.id;
      const meta = document.createElement('span'); meta.textContent = `${group.domain} · ${group.family} · ${group.cases.length} screens`;
      button.append(title, meta); button.addEventListener('click', () => chooseGroup(group.id)); list.append(button);
    }
  }

  function makeVariantCard(item) {
    const card = document.createElement('article'); card.className = 'variant-card';
    const head = document.createElement('div'); head.className = 'variant-head';
    const title = document.createElement('strong'); title.textContent = item.variant;
    const badge = document.createElement('span'); badge.textContent = item.id;
    head.append(title, badge);
    const image = document.createElement('img'); image.src = item.image_url; image.alt = `${item.variant} synthetic ${item.domain.toLowerCase()} console screenshot`; image.loading = 'lazy';
    const output = document.createElement('div'); output.className = 'case-output';
    const label = document.createElement('h4'); label.textContent = 'RECORDED GEMINI RESPONSES'; output.append(label);
    for (const [key, name] of [['image','Image'],['dom_text','DOM text'],['question_only','Question only']]) {
      const record = item.controls[key]; const line = document.createElement('div'); line.className = 'output-line';
      const left = document.createElement('span'); left.textContent = name;
      const right = document.createElement('b');
      if (record?.status === 'ok') { right.textContent = yesNo(record.prediction); right.className = record.prediction ? 'yes' : 'no'; }
      else { right.textContent = safeStatus(record?.status); right.className = record?.status ? 'err' : ''; right.title = record?.raw || ''; }
      line.append(left,right); output.append(line);
    }
    card.append(head,image,output); return card;
  }

  async function chooseGroup(id) {
    const group = state.groups.find(item => item.id === id); if (!group) return;
    state.selected = id; renderGroupList();
    $('empty-state').hidden = true; $('case-detail').hidden = false; $('reference-panel').hidden = true; $('reference-panel').replaceChildren();
    text($('case-domain'), group.domain); text($('case-family'), group.family); text($('case-title'), group.id); text($('case-question'), group.question);
    const interactive = $('case-interactive');
    const link = group.cases.find(item => item.interactive_url && !item.interactive_url.endsWith('/'));
    interactive.hidden = !link; if (link) interactive.href = link.interactive_url;
    const grid = $('variant-grid'); grid.replaceChildren();
    for (const item of group.cases) grid.append(makeVariantCard(item));
    $('reveal-reference').dataset.caseId = group.cases[0]?.id || '';
  }

  async function loadGroups() {
    state.selected = null; $('case-detail').hidden = true; $('empty-state').hidden = false;
    const {groups} = await getJSON(`/api/groups?track=${encodeURIComponent($('track-filter').value)}`);
    state.groups = groups;
    const families = [...new Set(groups.map(g => g.family))].sort();
    const select = $('family-filter'); const before = select.value; select.replaceChildren(new Option('All case types','all'));
    for (const family of families) select.append(new Option(family, family));
    if (families.includes(before)) select.value = before;
    applyFilters();
    if (state.visible.length) chooseGroup(state.visible[0].id);
  }

  $('reveal-reference').addEventListener('click', async () => {
    const button = $('reveal-reference'); button.disabled = true;
    try {
      const reference = await getJSON(`/api/reference?id=${encodeURIComponent(button.dataset.caseId)}`);
      const panel = $('reference-panel'); panel.replaceChildren();
      const verdict = document.createElement('strong'); verdict.textContent = `Reference answer: ${yesNo(reference.answer)}`; panel.append(verdict);
      if (reference.decisive_field) { const p = document.createElement('p'); p.textContent = `Decisive state field: ${reference.decisive_field}`; panel.append(p); }
      const facts = Object.entries(reference.visible_facts || {});
      if (facts.length) { const dl = document.createElement('dl'); for (const [key,value] of facts) { const div=document.createElement('div'),dt=document.createElement('dt'),dd=document.createElement('dd');dt.textContent=key;dd.textContent=String(value);div.append(dt,dd);dl.append(div); } panel.append(dl); }
      else { const p=document.createElement('p');p.textContent='This GUI reference uses a declarative oracle over browser-visible facts; no separate visible-facts summary is stored for this screen.';panel.append(p); }
      panel.hidden = false;
    } catch (error) { alert(`Could not load reference: ${error.message}`); }
    finally { button.disabled = false; }
  });

  $('track-filter').addEventListener('change', loadGroups);
  $('domain-filter').addEventListener('change', applyFilters);
  $('family-filter').addEventListener('change', applyFilters);
  $('search-filter').addEventListener('input', applyFilters);

  async function updateCheckStatus() {
    const status = await getJSON('/api/check-status'); const run = status.run;
    const dot = $('check-dot'), button = $('run-checks'), log = $('check-log');
    dot.className = `status-dot ${run.running ? 'running' : run.exit_code === 0 ? 'success' : run.exit_code !== null ? 'failed' : 'idle'}`;
    button.disabled = run.running;
    text(button, run.running ? 'Verification is running…' : 'Run full offline verification');
    text($('check-title'), run.running ? 'Running offline verification' : run.exit_code === 0 ? 'Verification passed' : run.exit_code !== null ? 'Verification needs attention' : 'Ready to verify');
    text($('check-subtitle'), run.running ? 'Tests and browser audits are in progress' : run.exit_code === 0 ? 'Tests, mutations, and exports completed successfully' : run.exit_code !== null ? `Exit code ${run.exit_code}` : 'Full local visual and test suite · about one minute');
    log.hidden = !run.log; log.textContent = run.log || '';
    if (run.running) { log.scrollTop = log.scrollHeight; setTimeout(updateCheckStatus, 1200); }
  }

  async function runChecks() {
    try {
      const response = await fetch('/api/run-checks', {method:'POST'});
      const data = await response.json();
      if (!response.ok && response.status !== 409) throw new Error(data.error || `Request failed (${response.status})`);
      await updateCheckStatus();
    } catch (error) { text($('check-title'), 'Could not start verification'); text($('check-subtitle'), error.message); }
  }
  $('run-checks').addEventListener('click', runChecks);
  $('run-checks-top').addEventListener('click', () => { location.hash = 'verification'; $('verification').scrollIntoView({behavior:'smooth'}); runChecks(); });
  $('show-core-metrics').addEventListener('click', () => renderMetrics('core'));
  $('show-gui-metrics').addEventListener('click', () => renderMetrics('gui'));

  Promise.all([getJSON('/api/summary'), loadGroups()]).then(([summary]) => { setMetric(summary); updateCheckStatus(); }).catch(error => {
    const p=document.createElement('p');p.className='filter-help';p.textContent=`Could not load project evidence: ${error.message}`;$('group-list').append(p);
  });
})();
