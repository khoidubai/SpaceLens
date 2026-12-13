import {EvidenceViewer} from './viewer.js';
import {strings} from './strings.js';

const $ = id => document.getElementById(id), dimensionKeys = ['width', 'length', 'height'];
const roles = ['unassigned', 'ignore', 'left', 'right', 'front', 'back', 'floor', 'ceiling'];
let language = readLocal('spacelens.language') === 'en' ? 'en' : 'vi';
let inputs = [], cases = [], activeCase = null, proposal = null, result = null, review = null;
let assignments = {}, sources = {}, estimates = {}, busy = false, assigning = false, viewer, currentView = 'simplified_mesh', notice = '';
const t = key => strings[language][key] || key;
function readLocal(key) { try { return localStorage.getItem(key); } catch { return null; } }
function writeLocal(key, value) { try { if (value === null) localStorage.removeItem(key); else localStorage.setItem(key, value); } catch {} }
const num = id => $(id).value.trim() === '' ? null : Number($(id).value);
function showError(message = '') { $('error').textContent = message; $('error').hidden = !message; }
function notify(key) { notice = key; $('notice').textContent = t(key); }
async function request(path, body) {
  const isForm = body instanceof FormData;
  const response = await fetch(path, body === undefined ? {} : {method: 'POST', headers: isForm ? {} : {'Content-Type': 'application/json'}, body: isForm ? body : JSON.stringify(body)});
  if (!response.ok) { const value = await response.json().catch(() => ({})); throw new Error(typeof value.detail === 'string' ? value.detail : `HTTP ${response.status}`); }
  return response.json();
}
function controls() {
  const locked = busy || assigning;
  for (const id of ['case', 'upload', 'same-scene', 'upright', 'runs', 'from-run', 'history', 'reload-history', 'download-proposal']) $(id).disabled = locked;
  $('generate').disabled = locked || !inputs.length || inputs.length > 4;
  $('same-scene').parentElement.hidden = inputs.length < 2;
  $('pipeline').textContent = inputs.length > 1 ? `${inputs.length} ${t('pipeline_multi')}` : inputs.length ? t('pipeline_single') : t('choose_input');
  $('prepare-editor').disabled = locked || !proposal;
  for (const button of document.querySelectorAll('[data-view]')) button.disabled = locked || !result;
  for (const input of document.querySelectorAll('#review-form input,#review-form select,#planes select')) input.disabled = locked;
}
async function guard(action) {
  if (busy || assigning) return;
  busy = true; controls(); showError();
  try { await action(); } catch (error) {
    showError(error.message);
    if ($('raw-viewer').dataset.state === 'loading') { $('raw-viewer').dataset.state = 'unavailable'; if (viewer) viewer.label.textContent = t('open_failure'); }
  }
  finally { busy = false; controls(); }
}
function gallery(container, images, onClick) {
  $(container).replaceChildren();
  images.forEach((image, index) => {
    const button = document.createElement('button'); button.type = 'button'; button.title = image.name;
    const img = new Image(); img.src = image.rgb || image.url; img.alt = image.name;
    button.append(img, document.createTextNode(`View ${index + 1}`)); button.onclick = () => onClick(image); $(container).append(button);
  });
}
function imageView(image) {
  $('rgb').src = image.rgb || image.url; $('rgb').hidden = false;
  $('depth').hidden = !image.depth; if (image.depth) $('depth').src = image.depth;
}
function setInputs(images, testCase = null) {
  inputs = images; activeCase = testCase; proposal = null; result = null; review = null;
  writeLocal('spacelens.phase1b.current', null); $('proposal-panel').hidden = true;
  $('same-scene').checked = !!testCase?.same_scene;
  $('metrics').textContent = ''; $('result-gallery').replaceChildren(); $('depth').hidden = true;
  viewer?.clear(); viewer?.draw(); $('raw-viewer').dataset.state = 'empty'; if (viewer) viewer.label.textContent = t('no_result');
  gallery('input-gallery', inputs, imageView); if (inputs.length) imageView(inputs[0]); controls();
}
function reviewBody() {
  return {name: $('room-name').value.trim(), assignments,
    dimensions: Object.fromEntries(dimensionKeys.map(key => [key, {value: num(key), source: sources[key] || 'unknown'}])),
    wall_thickness: num('wall-thickness'), confirm_rectangular_shell: $('confirm-shell').checked, accept_uncalibrated_scale: $('accept-scale').checked};
}
function invalidateReview() {
  review = null; $('open-editor').hidden = true; $('download-editor').hidden = true;
  $('draft-status').textContent = t('draft_saved');
}
function saveDraft() {
  if (proposal) { writeLocal('spacelens.phase1b.draft.' + proposal.id, JSON.stringify(reviewBody())); invalidateReview(); }
}
function restoreDraft() {
  let draft = null;
  try { draft = JSON.parse(readLocal('spacelens.phase1b.draft.' + proposal.id)); } catch {}
  assignments = draft?.assignments || {}; sources = {};
  $('room-name').value = draft?.name ?? '';
  for (const key of dimensionKeys) {
    $(key).value = draft?.dimensions?.[key]?.value ?? '';
    sources[key] = draft?.dimensions?.[key]?.source || 'unknown';
  }
  $('wall-thickness').value = draft?.wall_thickness ?? '';
  $('confirm-shell').checked = !!draft?.confirm_rectangular_shell; $('accept-scale').checked = !!draft?.accept_uncalibrated_scale;
  invalidateReview();
}
function reason(entry) {
  if (entry?.reason?.startsWith('Relative scale')) return t('relative');
  if (entry?.reason?.includes('not sufficiently parallel')) return t('not_parallel');
  if (entry?.reason?.startsWith('Separation outside')) return t('too_close');
  return t('need_pair');
}
function dimensionStatus() {
  for (const key of dimensionKeys) {
    $(key + '-source').textContent = t(sources[key] || 'unknown'); $(key).placeholder = t('unknown');
    const button = document.querySelector(`[data-estimate="${key}"]`), estimate = estimates[key];
    button.hidden = estimate?.value == null;
    if (estimate?.value != null) button.textContent = `${t('use_estimate')} ≈ ${estimate.value.toFixed(3)} m`;
  }
  $('wall-thickness').placeholder = t('unknown');
  $('suggestion-notes').textContent = dimensionKeys.map(key => `${t(key).split(' (')[0]}: ${estimates[key]?.value != null ? '≈ ' + estimates[key].value.toFixed(3) + ' m · ' + t('source_note') : reason(estimates[key])}`).join(' ');
}
async function updateSuggestions() {
  estimates = await request(`/api/phase1b/proposals/${proposal.id}/suggestions`, {assignments}); dimensionStatus();
}
function selectPlane(id) {
  viewer?.selectPlane(id);
  for (const card of $('planes').children) card.classList.toggle('active', card.dataset.planeId === id);
}
function renderPlanes() {
  $('planes').replaceChildren(); if (!proposal) return;
  if (!proposal.planes.length) { const text = document.createElement('p'); text.className = 'hint'; text.textContent = t('no_planes'); $('planes').append(text); }
  for (const plane of proposal.planes) {
    const card = document.createElement('div'); card.className = 'plane-card'; card.dataset.planeId = plane.id;
    const button = document.createElement('button'); button.type = 'button'; button.textContent = `${plane.id} · ${t('geometry_' + plane.geometric_category)}`;
    button.onclick = () => selectPlane(plane.id);
    const support = document.createElement('p'); support.textContent = `${t('support')}: ${plane.support_count ?? 'N/A'} · ${t('residual')}: ${plane.median_residual_model_units?.toFixed(4) ?? 'N/A'}`;
    const label = document.createElement('label'); label.textContent = t('role');
    const select = document.createElement('select'); select.dataset.planeId = plane.id;
    for (const role of roles) select.add(new Option(t(role), role)); select.value = assignments[plane.id] || 'unassigned';
    select.onchange = async () => {
      if (busy || assigning) { select.value = assignments[plane.id] || 'unassigned'; return; }
      assigning = true; controls(); invalidateReview();
      const previous = {...assignments}; assignments = {...assignments, [plane.id]: select.value}; showError();
      try {
        await updateSuggestions();
        for (const key of dimensionKeys) if (sources[key] === 'accepted_plane_separation') { $(key).value = ''; sources[key] = 'unknown'; }
        dimensionStatus(); saveDraft(); selectPlane(plane.id);
      } catch (error) { assignments = previous; select.value = previous[plane.id] || 'unassigned'; showError(error.message); }
      finally { assigning = false; controls(); }
    };
    label.append(select); card.append(button, support, label); $('planes').append(card);
  }
}
async function loadProposal(id, message = 'loaded') {
  proposal = null; result = null; review = null; viewer?.clear(); viewer?.draw();
  $('raw-viewer').dataset.state = 'loading'; $('raw-viewer').dataset.proposalId = '';
  $('proposal-panel').hidden = true; $('metrics').textContent = '';
  $('rgb').hidden = true; $('depth').hidden = true; $('result-gallery').replaceChildren();
  if (viewer) viewer.label.textContent = t('creating');
  const data = await request('/api/phase1b/proposals/' + id);
  const raw = await request('/api/demo/runs/' + encodeURIComponent(data.source.run_id));
  proposal = data; result = raw; review = null;
  restoreDraft(); renderPlanes(); await updateSuggestions();
  $('proposal-json').textContent = JSON.stringify(proposal, null, 2);
  const views = raw.views?.length ? raw.views : [{input_id: 'official-houseindoor', rgb: raw.files.rgb, depth: raw.files.depth_preview, name: raw.name}];
  gallery('result-gallery', views, imageView); imageView(views[0]);
  inputs = views.map(v => ({...v, id: v.input_id, url: v.rgb}));
  activeCase = cases.find(c => c.id === raw.case_id) || null; $('case').value = activeCase?.id || '';
  gallery('input-gallery', inputs, imageView); $('same-scene').checked = views.length > 1;
  renderMetrics();
  $('source-note').textContent = t('source_note') + ' · ' + data.source.scale;
  if (viewer) await viewer.result(result, proposal, currentView);
  $('raw-viewer').dataset.proposalId = id; $('proposal-panel').hidden = false;
  writeLocal('spacelens.phase1b.current', id); $('history').value = id; notify(message); controls();
}
function renderMetrics() {
  if (!result || !proposal) return;
  const m = result.metrics;
  $('metrics').textContent = `${proposal.source.model_id} · ${t('inference')}: ${m.timings_seconds.inference.toFixed(3)} s · ${t('total')}: ${result.total_processing_seconds.toFixed(3)} s · ${t('memory')}: ${(m.gpu_peak_allocated_bytes / 1073741824).toFixed(2)} GiB · ${t('points')}: ${m.geometry.valid_points.toLocaleString()}`;
  $('metrics').title = result.total_processing_scope;
}
async function refresh() {
  const [runs, history] = await Promise.all([request('/api/demo/runs'), request('/api/phase1b/proposals')]);
  $('runs').replaceChildren(new Option(t('select_run'), ''));
  for (const run of runs) $('runs').add(new Option(`${run.mode === 'multi' ? 'Multi' : 'Quick'} · ${run.name} · ${run.id.slice(0, 8)}`, run.id));
  $('history').replaceChildren(new Option(t('select_proposal'), ''));
  for (const item of history) $('history').add(new Option(`${item.source.model_id} · ${item.plane_count} planes · ${item.id.slice(0, 8)}`, item.id));
  if (proposal) $('history').value = proposal.id;
}
async function createProposal(runId) {
  notify('creating'); const created = await request('/api/phase1b/proposals', {run_id: runId});
  await refresh(); await loadProposal(created.id, 'completed'); return created;
}
async function finishJob(id) {
  const start = Date.now();
  for (;;) {
    const job = await request('/api/jobs/' + id);
    $('job-status').textContent = `${t('running')} · ${job.stage} · ${((Date.now() - start) / 1000).toFixed(0)} s`;
    if (job.status === 'failed') { writeLocal('spacelens.phase1b.active_job', null); throw new Error(job.error); }
    if (job.status === 'completed') break;
    await new Promise(resolve => setTimeout(resolve, 800));
  }
  await createProposal(id); writeLocal('spacelens.phase1b.active_job', null); $('job-status').textContent = t('completed');
}
$('generate').onclick = () => guard(async () => {
  if (!inputs.length || inputs.length > 4) throw new Error(t('choose_input'));
  if (inputs.length > 1 && !$('same-scene').checked) throw new Error(t('same_required'));
  const mode = inputs.length > 1 ? 'multi' : 'quick';
  const job = await request('/api/phase1b/jobs', {input_ids: inputs.map(i => i.id), mode, same_scene: $('same-scene').checked, assume_upright: $('upright').checked, case_id: activeCase?.id || null});
  writeLocal('spacelens.phase1b.active_job', job.id); $('raw-viewer').dataset.jobId = job.id;
  await finishJob(job.id);
});
$('case').onchange = () => {
  if (busy) return; const item = cases.find(c => c.id === $('case').value);
  if (item) setInputs(item.input_ids.map((id, index) => ({id, name: `${item.name} · ${index + 1}`, url: `/api/inputs/${id}/image`})), item);
};
$('upload').onchange = event => {
  const files = [...event.target.files]; event.target.value = ''; if (!files.length) return;
  guard(async () => {
    if (files.length > 4 || files.some(f => f.size > 20 * 1024 * 1024)) throw new Error(t('choose_input'));
    notify('uploading'); const images = [], hashes = new Set();
    for (const file of files) {
      const bytes = await crypto.subtle.digest('SHA-256', await file.arrayBuffer());
      const hash = [...new Uint8Array(bytes)].map(n => n.toString(16).padStart(2, '0')).join('');
      if (hashes.has(hash)) throw new Error(t('duplicate')); hashes.add(hash);
      const form = new FormData(); form.append('file', file); images.push(await request('/api/uploads', form));
    }
    $('case').value = ''; setInputs(images); $('job-status').textContent = t('choose_input');
  });
};
for (const label of document.querySelectorAll('label[role="button"]')) label.onkeydown = e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); $(label.htmlFor).click(); } };
$('from-run').onclick = () => guard(async () => { if (!$('runs').value) throw new Error(t('select_run')); await createProposal($('runs').value); });
$('history').onchange = () => { if ($('history').value) guard(() => loadProposal($('history').value)); };
$('reload-history').onclick = () => guard(refresh);
for (const button of document.querySelectorAll('[data-view]')) button.onclick = () => guard(async () => { currentView = button.dataset.view; if (viewer && result) await viewer.result(result, proposal, currentView); });
$('reset').onclick = () => viewer?.reset(); $('outlines').onchange = () => viewer?.setOutlines($('outlines').checked);
$('review-form').oninput = event => {
  if (busy || !proposal) return;
  if (dimensionKeys.includes(event.target.id)) sources[event.target.id] = num(event.target.id) === null ? 'unknown' : 'user_entered';
  dimensionStatus(); saveDraft();
};
for (const button of document.querySelectorAll('[data-estimate]')) button.onclick = () => {
  if (busy) return; const key = button.dataset.estimate, estimate = estimates[key];
  if (estimate?.value != null) { $(key).value = estimate.value.toFixed(6); sources[key] = 'accepted_plane_separation'; dimensionStatus(); saveDraft(); }
};
$('review-form').onsubmit = event => {
  event.preventDefault(); guard(async () => {
    const body = reviewBody();
    if (!body.confirm_rectangular_shell || body.wall_thickness === null || dimensionKeys.some(key => body.dimensions[key].value === null)) throw new Error(t('fill_missing'));
    if (!body.accept_uncalibrated_scale && dimensionKeys.some(key => body.dimensions[key].source === 'accepted_plane_separation')) throw new Error(t('scale_required'));
    review = await request(`/api/phase1b/proposals/${proposal.id}/reviews`, body);
    $('open-editor').href = review.editor_url; $('open-editor').hidden = false; $('download-editor').hidden = false;
    $('draft-status').textContent = t('reviewed'); notify('reviewed');
  });
};
function download(value, name) {
  const url = URL.createObjectURL(new Blob([JSON.stringify(value, null, 2) + '\n'], {type: 'application/json'}));
  const link = document.createElement('a'); link.href = url; link.download = name; link.click(); setTimeout(() => URL.revokeObjectURL(url), 30000);
}
$('download-proposal').onclick = () => { if (proposal) { download({...proposal, user_review_draft: reviewBody(), optional_separations: estimates}, 'proposal.json'); notify('saved_json'); } };
$('download-editor').onclick = () => { if (review) download(review.editor_document, 'room.json'); };
function translate() {
  document.documentElement.lang = language;
  for (const element of document.querySelectorAll('[data-i18n]')) element.textContent = t(element.dataset.i18n);
  $('language').textContent = language === 'vi' ? 'English' : 'Tiếng Việt';
  if (notice) notify(notice); renderPlanes(); dimensionStatus(); controls();
  renderMetrics();
  if (!busy && proposal) $('job-status').textContent = t('completed');
  if (proposal) $('source-note').textContent = t('source_note') + ' · ' + proposal.source.scale;
}
$('language').onclick = () => { language = language === 'vi' ? 'en' : 'vi'; writeLocal('spacelens.language', language); translate(); };
translate();
try { viewer = new EvidenceViewer($('raw-viewer')); viewer.label.textContent = t('no_result'); } catch { showError(t('webgl')); }
guard(async () => {
  cases = await request('/api/cases'); $('case').replaceChildren(new Option(t('select_case'), ''));
  for (const item of cases) $('case').add(new Option(`${item.name} (${item.image_count})`, item.id));
  await refresh();
  const activeJob = readLocal('spacelens.phase1b.active_job'), current = readLocal('spacelens.phase1b.current');
  if (activeJob) await finishJob(activeJob);
  else if (current && /^[a-f0-9]{32}$/.test(current)) await loadProposal(current);
  else { const initial = cases.find(c => c.id === 'official-houseindoor'); if (initial) { $('case').value = initial.id; setInputs(initial.input_ids.map(id => ({id, name: initial.name, url: `/api/inputs/${id}/image`})), initial); } }
});
