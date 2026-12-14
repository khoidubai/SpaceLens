import {createRoom, change, parseRoom, serialize, RoomError} from './model.mjs?v=1';
import {RoomViewer} from './scene.js';
import {strings} from './strings.js';
import {storageForReview} from './transfer.mjs';
import {setupFurniture} from './furniture-ui.js';
strings.en.furniture = 'Invalid furniture: check dimensions, rotated bounds, elevation, color and room limits.';
strings.vi.furniture = 'Đồ vật không hợp lệ: kiểm tra kích thước, góc xoay, độ cao, màu và giới hạn phòng.';
strings.en.subtitle = 'Build a room from your measurements. Add architecture and furniture, then explore every angle.';
strings.vi.subtitle = 'Dựng phòng từ số đo của bạn. Thêm cửa, cửa sổ, cột và đồ nội thất, rồi xem từ mọi góc.';

const $ = id => document.getElementById(id);
const requestedReview = new URLSearchParams(location.search).get('review');
let STORAGE;
try { STORAGE = storageForReview(requestedReview); } catch { STORAGE = 'spacelens.phase1b.invalid'; }
if (requestedReview === null && new URLSearchParams(location.search).get('demo') === 'furniture') STORAGE = 'spacelens.phase1a.furniture-demo';
let room = null, viewer, furnitureUI, selected = null, draft = null, roomDirty = false, elementDirty = false, exporting = false;
let language = 'vi', noticeKey = '', errorValue = null, autosaved = true;
let undo = [], redo = []; const previews = new Map();
try { language = localStorage.getItem('spacelens.language') === 'en' ? 'en' : 'vi'; } catch {}
const t = key => strings[language][key] || key;
const numeric = id => $(id).value.trim() === '' ? NaN : Number($(id).value);
const pending = () => roomDirty || elementDirty || furnitureUI?.pending();
function error(value = null) {
  errorValue = value;
  const key = value?.code === 'photos' ? 'photos_error' : value?.code === 'wall' ? 'wall_error' : value?.code;
  $('error').textContent = value ? (t(key || 'import_failed') + (value.detail ? ` (${value.detail})` : '')) : '';
  $('error').hidden = !value;
}
function notify(key) { noticeKey = key; $('notice').textContent = t(key); }
function needApplied() {
  if (exporting) throw new RoomError('exporting');
  if (pending()) throw new RoomError('apply_first');
}
function availability() {
  $('save-json').disabled = !room || pending() || exporting;
  $('save-glb').disabled = !room || !viewer || pending() || exporting;
  $('undo').disabled = !undo.length || pending() || exporting;
  $('redo').disabled = !redo.length || pending() || exporting;
  $('save-state').textContent = pending() ? t('pending') : room ? t(autosaved ? 'saved' : 'storage') : t('not_saved');
  $('draft-badge').hidden = !elementDirty;
  $('cancel-room').hidden = !room || !roomDirty;
}
function photoList() {
  $('photo-list').replaceChildren();
  for (const item of room?.reference_images || []) {
    const row = document.createElement('div'); row.className = 'photo-row';
    if (previews.has(item.sha256)) { const image = new Image(); image.src = previews.get(item.sha256); image.alt = item.name; row.append(image); }
    const text = document.createElement('span'); text.textContent = item.name + (previews.has(item.sha256) ? '' : ' · ' + t('metadata_only'));
    const button = document.createElement('button'); button.type = 'button'; button.textContent = '×'; button.setAttribute('aria-label', t('delete') + ' ' + item.name);
    button.onclick = () => act(() => { needApplied(); commit(change(room, d => { d.reference_images = d.reference_images.filter(p => p.sha256 !== item.sha256); })); notify('photo_removed'); });
    row.append(text, button); $('photo-list').append(row);
  }
}
function listElements() {
  $('elements').replaceChildren(); $('element-count').textContent = room?.elements.length || 0;
  if (!room?.elements.length) { const p = document.createElement('p'); p.className = 'hint'; p.textContent = t('no_elements'); $('elements').append(p); return; }
  for (const element of room.elements) {
    const button = document.createElement('button'); button.type = 'button'; button.dataset.elementId = element.id;
    button.classList.toggle('active', element.id === selected);
    const name = document.createElement('span'); name.textContent = element.label;
    const type = document.createElement('small'); type.textContent = t(element.type); button.append(name, type);
    button.onclick = () => act(() => { needApplied(); edit(element); }); $('elements').append(button);
  }
}
function roomForm() {
  if (!room) return;
  for (const [id, key] of [['width', 'width'], ['length', 'length'], ['height', 'height'], ['wall-thickness', 'wall_thickness'], ['room-name', 'name']]) $(id).value = room.room[key];
}
function offsetHint() {
  $('offset-hint').textContent = t(['front', 'back'].includes($('element-wall').value) ? 'offset_x' : 'offset_z');
}
function languageUI() {
  document.documentElement.lang = language;
  for (const item of document.querySelectorAll('[data-i18n]')) item.textContent = t(item.dataset.i18n);
  $('language').textContent = language === 'vi' ? 'English' : 'Tiếng Việt';
  $('language').setAttribute('aria-label', language === 'vi' ? 'Switch to English' : 'Chuyển sang Tiếng Việt');
  $('apply-room').textContent = t(room ? 'update_room' : 'create_room');
  if (draft) $('element-heading').textContent = `${t(room.elements.some(e => e.id === draft.id) ? 'edit_element' : 'new_element')} ${t(draft.type)}`;
  offsetHint(); listElements(); photoList(); availability(); error(errorValue);
  furnitureUI?.render();
  if (noticeKey) notify(noticeKey);
  proposalOrigin();
}
function proposalOrigin() {
  const source = room?.reconstruction_proposal;
  $('proposal-origin').hidden = !source;
  if (source) $('proposal-origin').textContent = t('proposal_note') + source.source_run_id;
}
function persist() {
  try { localStorage.setItem(STORAGE, serialize(room)); autosaved = true; } catch { autosaved = false; notify('storage'); }
}
function render(reset = false) {
  proposalOrigin();
  const activePhotos = new Set(room?.reference_images.map(item => item.sha256) || []);
  for (const [hash, url] of previews) if (!activePhotos.has(hash)) { URL.revokeObjectURL(url); previews.delete(hash); }
  roomForm(); listElements(); photoList();
  for (const button of document.querySelectorAll('[data-add]')) button.disabled = !room;
  $('empty').hidden = !!room; $('apply-room').textContent = t(room ? 'update_room' : 'create_room');
  if (room) {
    viewer?.update(room, reset); viewer?.select(selected);
    const r = room.room;
    $('floor-area').textContent = (r.width * r.length).toFixed(2) + ' m²';
    $('room-size').textContent = `${r.width} × ${r.length} × ${r.height} m`;
    $('component-summary').textContent = ['door', 'window', 'column'].map(type => room.elements.filter(e => e.type === type).length).join(' / ');
    $('room-json').textContent = serialize(room);
  }
  furnitureUI?.render(); availability();
}
function commit(next, reset = false) {
  if (room) undo.push(serialize(room)); if (undo.length > 30) undo.shift(); redo = [];
  room = next; roomDirty = false; elementDirty = false;
  persist(); render(reset);
}
function act(fn) { error(); try { if (exporting) throw new RoomError('exporting'); return fn(); } catch (failure) { error(failure); } }
function closeElement() {
  draft = null; selected = null; elementDirty = false; $('element-form').hidden = true;
  viewer?.select(null); listElements(); availability();
}
function edit(element, isNew = false) {
  furnitureUI?.clear();
  draft = structuredClone(element); selected = isNew ? null : element.id; elementDirty = isNew;
  $('element-form').hidden = false;
  $('element-heading').textContent = `${t(isNew ? 'new_element' : 'edit_element')} ${t(element.type)}`;
  $('element-label').value = element.label;
  for (const key of ['width', 'height', 'offset', 'sill', 'depth']) $('element-' + key).value = element[key] ?? '';
  $('element-wall').value = element.wall || 'back';
  $('element-x').value = element.position?.x ?? ''; $('element-z').value = element.position?.z ?? '';
  $('opening-fields').hidden = element.type === 'column'; $('position-fields').hidden = element.type !== 'column';
  $('sill-field').hidden = element.type !== 'window'; $('depth-field').hidden = element.type !== 'column';
  // Hidden numeric fields must not participate in native form validation.
  for (const id of ['offset', 'sill', 'depth', 'x', 'z']) $('element-' + id).disabled =
    id === 'sill' ? element.type !== 'window' : ['depth', 'x', 'z'].includes(id) ? element.type !== 'column' : element.type === 'column';
  $('delete-element').hidden = isNew; offsetHint(); viewer?.select(selected); listElements(); availability();
}
$('room-form').onsubmit = event => {
  event.preventDefault(); act(() => {
    if (elementDirty || furnitureUI?.pending()) throw new RoomError('apply_first');
    const dimensions = {name: $('room-name').value.trim(), width: numeric('width'), length: numeric('length'), height: numeric('height'), wall_thickness: numeric('wall-thickness')};
    const next = room ? change(room, d => { d.room = dimensions; }) : createRoom(dimensions);
    const initial = !room; commit(next, initial); notify('ready');
  });
};
$('room-form').oninput = () => { roomDirty = true; availability(); };
$('cancel-room').onclick = () => { roomDirty = false; roomForm(); availability(); error(); };
for (const button of document.querySelectorAll('[data-add]')) button.onclick = () => act(() => {
  needApplied(); if (!room) return;
  const r = room.room, type = button.dataset.add;
  const element = {id: crypto.randomUUID(), type, label: `${t(type)} ${room.elements.filter(e => e.type === type).length + 1}`, source: 'user_defined',
    width: Math.min(type === 'column' ? .4 : type === 'door' ? .9 : 1.2, r.width / 2),
    height: Math.min(type === 'window' ? 1.2 : type === 'door' ? 2.1 : r.height, r.height)};
  if (type === 'column') { element.depth = Math.min(.4, r.length / 2); element.position = {x: 0, z: 0}; }
  else { element.wall = 'back'; element.offset = 0; if (type === 'window') element.sill = Math.min(.9, r.height - element.height); }
  edit(element, true);
});
$('element-form').oninput = () => { elementDirty = true; offsetHint(); availability(); };
$('element-form').onsubmit = event => {
  event.preventDefault(); act(() => {
    if (roomDirty) throw new RoomError('apply_first');
    const element = {...draft, label: $('element-label').value.trim() || t(draft.type), width: numeric('element-width'), height: numeric('element-height')};
    if (element.type === 'column') { element.depth = numeric('element-depth'); element.position = {x: numeric('element-x'), z: numeric('element-z')}; }
    else { element.wall = $('element-wall').value; element.offset = numeric('element-offset'); if (element.type === 'window') element.sill = numeric('element-sill'); }
    const next = change(room, d => { const index = d.elements.findIndex(e => e.id === element.id); if (index < 0) d.elements.push(element); else d.elements[index] = element; });
    selected = element.id; commit(next); edit(element); notify('ready');
  });
};
$('cancel-element').onclick = () => { closeElement(); error(); };
$('delete-element').onclick = () => act(() => {
  if (roomDirty) throw new RoomError('apply_first');
  const next = change(room, d => { d.elements = d.elements.filter(e => e.id !== draft.id); }); closeElement(); commit(next); notify('removed');
});
for (const [id, stack, other] of [['undo', () => undo, () => redo], ['redo', () => redo, () => undo]]) $(id).onclick = () => act(() => {
  needApplied(); if (!stack().length) return;
  const next = parseRoom(stack().at(-1)); stack().pop(); other().push(serialize(room)); room = next;
  closeElement(); persist(); render(); notify('ready');
});
function download(data, mime, filename) {
  const url = URL.createObjectURL(new Blob([data], {type: mime}));
  const link = document.createElement('a'); link.href = url; link.download = filename; document.body.append(link); link.click(); link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 30000);
}
$('save-json').onclick = () => act(() => { needApplied(); download(serialize(room), 'application/json', 'room.json'); notify('exported_json'); });
$('save-glb').onclick = async () => {
  error(); try {
    needApplied(); exporting = true; availability(); notify('exporting');
    const data = await viewer.exportGLB(); download(data, 'model/gltf-binary', 'room.glb'); notify('exported_glb');
  } catch (failure) { error(new RoomError('glb_failed')); console.error(failure); }
  finally { exporting = false; availability(); }
};
$('open-json').onchange = async event => {
  const file = event.target.files[0]; if (!file) return;
  error(); try {
    needApplied(); if (file.size > 1024 * 1024) throw new RoomError('file_size');
    const previous = room, next = parseRoom(await file.text()); needApplied();
    if (room !== previous) throw new RoomError('apply_first');
    closeElement(); commit(next, true); notify('imported');
  } catch (failure) { error(failure); } finally { event.target.value = ''; }
};
$('photos').onchange = async event => {
  const files = [...event.target.files]; if (!files.length) return;
  error(); const addedURLs = [];
  try {
    needApplied(); if (!room) throw new RoomError('photo_need_room');
    if (files.length > 12) throw new RoomError('photos');
    const previous = room;
    const additions = [];
    for (const file of files) {
      if (!['image/jpeg', 'image/png'].includes(file.type) || !file.size || file.size > 20 * 1024 * 1024) throw new RoomError('photos');
      const bytes = await file.arrayBuffer(), signature = new Uint8Array(bytes, 0, Math.min(bytes.byteLength, 8));
      const expected = file.type === 'image/jpeg' ? [255, 216, 255] : [137, 80, 78, 71, 13, 10, 26, 10];
      if (!expected.every((byte, index) => signature[index] === byte)) throw new RoomError('photos');
      const url = URL.createObjectURL(file); addedURLs.push(url); const image = new Image(); image.src = url;
      try { await image.decode(); } catch { throw new RoomError('photos'); }
      if (image.naturalWidth * image.naturalHeight > 50_000_000) throw new RoomError('photos');
      const digest = await crypto.subtle.digest('SHA-256', bytes);
      const sha256 = [...new Uint8Array(digest)].map(n => n.toString(16).padStart(2, '0')).join('');
      additions.push({metadata: {name: file.name, mime_type: file.type, size_bytes: file.size, sha256}, url});
    }
    needApplied(); if (room !== previous) throw new RoomError('apply_first');
    const next = change(room, d => { for (const item of additions) if (!d.reference_images.some(p => p.sha256 === item.metadata.sha256)) d.reference_images.push(item.metadata); });
    for (const item of additions) { if (previews.has(item.metadata.sha256)) URL.revokeObjectURL(previews.get(item.metadata.sha256)); previews.set(item.metadata.sha256, item.url); }
    commit(next); notify('photos_saved');
  } catch (failure) { addedURLs.forEach(url => URL.revokeObjectURL(url)); error(failure); }
  finally { event.target.value = ''; }
};
$('language').onclick = () => { language = language === 'vi' ? 'en' : 'vi'; try { localStorage.setItem('spacelens.language', language); } catch {} languageUI(); };
for (const label of document.querySelectorAll('label[role="button"]')) label.onkeydown = event => {
  if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); $(label.htmlFor).click(); }
};
for (const button of document.querySelectorAll('[data-camera]')) button.onclick = () => {
  viewer?.view(button.dataset.camera); for (const item of document.querySelectorAll('[data-camera]')) item.classList.toggle('active', item === button);
};
$('reset-camera').onclick = () => viewer?.view('iso');
$('cutaway').onchange = () => { if (viewer) { viewer.cutaway = $('cutaway').checked; viewer.dirty = true; } };
$('ceiling').onchange = () => { if (viewer) { viewer.ceiling = $('ceiling').checked; viewer.dirty = true; } };
furnitureUI = setupFurniture({room:()=>room,viewer:()=>viewer,language:()=>language,error,availability,
  canEdit:needApplied,canApply:()=>{if(roomDirty||elementDirty||exporting)throw new RoomError('apply_first');},
  apply:next=>{closeElement();commit(next);notify('ready');}});
languageUI();
try { viewer = new RoomViewer($('viewer'), id => act(() => { needApplied();
  if(room.furniture?.some(f=>f.id===id)){closeElement();furnitureUI.select(id);return;}
  const element = room.elements.find(e => e.id === id); if (element) edit(element);
}),item=>furnitureUI.move(item),()=>!!room&&!pending()&&!exporting); }
catch { error(new RoomError('webgl')); }
async function restore() {
  $('apply-room').disabled = requestedReview !== null;
  try {
    if (requestedReview !== null) {
      storageForReview(requestedReview);
      const response = await fetch('/api/phase1b/reviews/' + requestedReview);
      if (!response.ok) throw new RoomError('review_invalid');
      const record = await response.json();
      room = parseRoom(serialize(record.editor_document));
    }
    let stored = null;
    try { stored = localStorage.getItem(STORAGE); } catch { notify('storage'); }
    if (stored) { room = parseRoom(stored); notify('restored'); }
    if (requestedReview !== null) persist();
    $('apply-room').disabled = false;
  } catch (failure) { error(requestedReview !== null ? new RoomError('review_invalid') : failure); }
  render(true);
}
restore();
window.addEventListener('beforeunload', event => { if (pending()) { event.preventDefault(); event.returnValue = ''; } });
