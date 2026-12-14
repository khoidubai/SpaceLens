// Engine-independent, versioned manual room contract. All distances are meters.
import {validFurniture} from './furniture.mjs';
export const SCHEMA = 'spacelens.parametric-room/1.0';
export const WALLS = ['front', 'back', 'left', 'right'];
export class RoomError extends Error {
  constructor(code, detail = '') { super(code); this.code = code; this.detail = detail; }
}
function requireValue(condition, code, detail) {
  if (!condition) throw new RoomError(code, detail);
}
function number(value, min, max, detail) {
  requireValue(typeof value === 'number' && Number.isFinite(value) && value >= min - 1e-8 && value <= max + 1e-8, 'range', detail);
}
export function wallLength(room, wall) { return wall === 'front' || wall === 'back' ? room.width : room.length; }
export function bounds(element) {
  return {x0: element.offset, x1: element.offset + element.width,
    y0: element.type === 'window' ? element.sill : 0,
    y1: (element.type === 'window' ? element.sill : 0) + element.height};
}
const intersects = (a0, a1, b0, b1) => Math.min(a1, b1) - Math.max(a0, b0) > 1e-7;
export function validate(document) {
  requireValue(document && document.schema_version === SCHEMA, 'schema');
  requireValue(document.units === 'm' && document.coordinate_system === 'right-handed-y-up', 'units');
  requireValue(['created_at', 'updated_at'].every(key => typeof document[key] === 'string' && Number.isFinite(Date.parse(document[key]))), 'json');
  requireValue(document.provenance?.mode === 'manual_phase_1a' && document.provenance?.dimensions_source === 'user_defined'
    && document.provenance?.shape === 'rectangular_assumption' && document.provenance?.observation_status === 'not_verified_from_images'
    && document.origin === 'interior-front-left-floor', 'provenance');
  const r = document.room;
  requireValue(r && typeof r.name === 'string' && r.name.length <= 100, 'name');
  number(r.width, .5, 50, 'width'); number(r.length, .5, 50, 'length');
  number(r.height, .5, 10, 'height'); number(r.wall_thickness, .05, .5, 'wall_thickness');
  requireValue(Array.isArray(document.elements) && document.elements.length <= 100, 'element_limit');
  const ids = new Set();
  for (const e of document.elements) {
    requireValue(e && typeof e.id === 'string' && /^[a-zA-Z0-9_-]{1,80}$/.test(e.id) && !ids.has(e.id), 'id'); ids.add(e.id);
    requireValue(['door', 'window', 'column'].includes(e.type), 'type');
    requireValue(e.source === 'user_defined', 'provenance');
    requireValue(typeof e.label === 'string' && e.label.length <= 80, 'name');
    number(e.width, .1, 50, e.label); number(e.height, .1, r.height, e.label);
    if (e.type === 'column') {
      number(e.depth, .1, 50, e.label);
      requireValue(e.position && typeof e.position === 'object', 'position', e.label);
      number(e.position.x, 0, r.width - e.width, e.label);
      number(e.position.z, 0, r.length - e.depth, e.label);
    } else {
      requireValue(WALLS.includes(e.wall), 'wall', e.label);
      number(e.offset, 0, wallLength(r, e.wall) - e.width, e.label);
      if (e.type === 'window') number(e.sill, 0, r.height - e.height, e.label);
    }
  }
  for (let i = 0; i < document.elements.length; i++) for (let j = i + 1; j < document.elements.length; j++) {
    const a = document.elements[i], b = document.elements[j];
    if (a.type === 'column' && b.type === 'column') {
      requireValue(!(intersects(a.position.x, a.position.x + a.width, b.position.x, b.position.x + b.width)
        && intersects(a.position.z, a.position.z + a.depth, b.position.z, b.position.z + b.depth)), 'overlap', a.label + ' / ' + b.label);
    } else if (a.type !== 'column' && b.type !== 'column' && a.wall === b.wall) {
      const x = bounds(a), y = bounds(b);
      requireValue(!(intersects(x.x0, x.x1, y.x0, y.x1) && intersects(x.y0, x.y1, y.y0, y.y1)), 'overlap', a.label + ' / ' + b.label);
    }
  }
  requireValue(Array.isArray(document.reference_images) && document.reference_images.length <= 12, 'photos');
  const photoHashes = new Set();
  for (const photo of document.reference_images) {
    requireValue(typeof photo.name === 'string' && photo.name.length <= 255 && /^[a-f0-9]{64}$/.test(photo.sha256)
      && ['image/jpeg', 'image/png'].includes(photo.mime_type) && Number.isInteger(photo.size_bytes)
      && photo.size_bytes > 0 && photo.size_bytes <= 20 * 1024 * 1024, 'photos');
    requireValue(!photoHashes.has(photo.sha256), 'photos'); photoHashes.add(photo.sha256);
  }
  requireValue(document.furniture === undefined || (Array.isArray(document.furniture) && document.furniture.length <= 100), 'furniture');
  for (const item of document.furniture || []) {
    requireValue(validFurniture(item, r) && !ids.has(item.id), 'furniture'); ids.add(item.id);
  }
  return document;
}
export function createRoom(room) {
  const timestamp = new Date().toISOString();
  return validate({schema_version: SCHEMA, units: 'm', coordinate_system: 'right-handed-y-up',
    origin: 'interior-front-left-floor', room, elements: [], reference_images: [],
    provenance: {mode: 'manual_phase_1a', dimensions_source: 'user_defined',
      shape: 'rectangular_assumption', observation_status: 'not_verified_from_images'},
    created_at: timestamp, updated_at: timestamp});
}
export function change(document, mutate) {
  const draft = structuredClone(document); mutate(draft); draft.updated_at = new Date().toISOString();
  if (draft.reconstruction_proposal) {
    for (const key of ['width', 'length', 'height', 'wall_thickness']) if (draft.room[key] !== document.room[key]) {
      draft.reconstruction_proposal.editor_overrides ||= {};
      draft.reconstruction_proposal.editor_overrides[key] = {value: draft.room[key], source: 'user_edited_in_1a'};
    }
  }
  return validate(draft); // Atomic: an invalid edit never mutates the current room.
}
export function parseRoom(text) {
  requireValue(text.length <= 1024 * 1024, 'file_size');
  let value; try { value = JSON.parse(text); } catch { throw new RoomError('json'); }
  return validate(value);
}
export function serialize(document) { return JSON.stringify(validate(document), null, 2) + '\n'; }
// Partition each wall into non-overlapping rectangles around every opening.
// This avoids fragile runtime boolean subtraction and never bridges an opening.
export function wallPanels(document, wall) {
  const r = document.room, length = wallLength(r, wall);
  const openings = document.elements.filter(e => e.type !== 'column' && e.wall === wall).map(bounds);
  const xs = [...new Set([0, length, ...openings.flatMap(e => [e.x0, e.x1])])].sort((a, b) => a - b);
  const panels = [];
  let previous = new Map();
  for (let i = 0; i < xs.length - 1; i++) {
    const x0 = xs[i], x1 = xs[i + 1], x = (x0 + x1) / 2;
    const blocked = openings.filter(e => x > e.x0 && x < e.x1).sort((a, b) => a.y0 - b.y0);
    const gaps = []; let bottom = 0;
    for (const opening of blocked) { if (opening.y0 > bottom) gaps.push([bottom, opening.y0]); bottom = Math.max(bottom, opening.y1); }
    if (bottom < r.height) gaps.push([bottom, r.height]);
    const current = new Map();
    for (const [y0, y1] of gaps) {
      const key = `${y0}:${y1}`, adjacent = previous.get(key);
      if (adjacent) { adjacent.x1 = x1; current.set(key, adjacent); }
      else { const panel = {x0, x1, y0, y1}; panels.push(panel); current.set(key, panel); }
    }
    previous = current;
  }
  return panels;
}
