// Explicit parametric geometry fixtures; no AI predictions or benchmark data.
import test from 'node:test';
import assert from 'node:assert/strict';
import {createRoom, validate, change, parseRoom, serialize, wallPanels} from '../services/api/visual_demo/static/room-editor/model.mjs';
import {storageForReview, MANUAL_STORAGE} from '../services/api/visual_demo/static/room-editor/transfer.mjs';

const room = () => createRoom({name: 'Protocol fixture', width: 5, length: 4, height: 3, wall_thickness: .15});
const door = (extra = {}) => ({id: 'door-1', type: 'door', source: 'user_defined', label: 'Fixture door', wall: 'back', offset: .5, width: .9, height: 2.1, ...extra});
const window = (extra = {}) => ({id: 'window-1', type: 'window', source: 'user_defined', label: 'Fixture window', wall: 'back', offset: 2, width: 1.2, height: 1, sill: 1, ...extra});
const column = (extra = {}) => ({id: 'column-1', type: 'column', source: 'user_defined', label: 'Fixture column', width: .4, depth: .5, height: 3, position: {x: 2, z: 2}, ...extra});
test('JSON roundtrip preserves editable parameters and manual provenance', () => {
  const value = change(room(), d => d.elements.push(door(), window(), column()));
  assert.deepEqual(parseRoom(serialize(value)), value);
  assert.equal(value.provenance.dimensions_source, 'user_defined');
  assert.equal(value.provenance.observation_status, 'not_verified_from_images');
  assert.throws(() => parseRoom('{"estimated_room_dimensions_m":{}}'));
  assert.throws(() => parseRoom('null')); assert.throws(() => parseRoom('{'));
});
test('dimensions reject nonfinite values, empty/coerced numbers and invalid bounds', () => {
  for (const width of [0, -.1, 51, NaN, Infinity, '5', null]) assert.throws(() => change(room(), d => { d.room.width = width; }));
  assert.throws(() => change(room(), d => { d.room.wall_thickness = 0; }));
});
test('invalid resize/edits are atomic and retain the original room', () => {
  const value = change(room(), d => d.elements.push(window())); const original = serialize(value);
  assert.throws(() => change(value, d => { d.room.width = 2; }));
  assert.throws(() => change(value, d => { d.elements[0].sill = 2.5; }));
  assert.equal(serialize(value), original);
});
test('door/window overlaps rejected, touching boundaries and different walls supported', () => {
  assert.throws(() => change(room(), d => d.elements.push(door(), window({offset: .6}))));
  assert.doesNotThrow(() => change(room(), d => d.elements.push(door(), window({offset: 1.4}))));
  assert.doesNotThrow(() => change(room(), d => d.elements.push(door(), window({offset: .6, wall: 'left'}))));
  assert.throws(() => change(room(), d => d.elements.push(door({offset: 4.5}))));
  assert.doesNotThrow(() => change(room(), d => d.elements.push(window({height: 2.1, sill: .9}))));
});
test('column bounds and overlaps are validated independently of openings', () => {
  assert.throws(() => change(room(), d => d.elements.push(column({position: {x: 4.9, z: 2}}))));
  assert.throws(() => change(room(), d => d.elements.push(column(), column({id: 'column-2'}))));
  assert.doesNotThrow(() => change(room(), d => d.elements.push(column(), column({id: 'column-2', position: {x: 2.4, z: 2}}))));
});
test('wall panels preserve wall area minus actual openings on all four walls', () => {
  for (const wall of ['front', 'back', 'left', 'right']) {
    const value = change(room(), d => d.elements.push(door({wall}), window({wall})));
    const panels = wallPanels(value, wall);
    const area = panels.reduce((sum, p) => sum + (p.x1 - p.x0) * (p.y1 - p.y0), 0);
    const length = ['front', 'back'].includes(wall) ? 5 : 4;
    assert.ok(Math.abs(area - (length * 3 - .9 * 2.1 - 1.2)) < 1e-8);
    for (const p of panels) for (const opening of [{x: .95, y: 1}, {x: 2.6, y: 1.5}]) {
      assert.ok(!(opening.x > p.x0 && opening.x < p.x1 && opening.y > p.y0 && opening.y < p.y1));
    }
  }
});
test('repeated edit/delete survives serialize/import without stale geometry', () => {
  let value = change(room(), d => d.elements.push(door(), column()));
  value = change(value, d => { d.elements[0].wall = 'left'; d.elements[0].width = 1; });
  assert.equal(wallPanels(value, 'back').length, 1);
  value = change(value, d => { d.elements = d.elements.filter(e => e.id !== 'door-1'); });
  assert.equal(parseRoom(serialize(value)).elements.length, 1);
  assert.equal(wallPanels(value, 'left').length, 1);
});
test('untrusted document provenance, duplicate IDs and references fail validation', () => {
  assert.throws(() => change(room(), d => { d.units = 'cm'; }));
  assert.throws(() => change(room(), d => { d.provenance.mode = 'observed'; }));
  assert.throws(() => change(room(), d => d.elements.push(door(), door())));
  assert.throws(() => change(room(), d => d.reference_images.push({name: 'bad.png'})));
  assert.throws(() => validate({schema_version: 'spacelens.parametric-room/1.0'}));
});
test('review transfers never share the manual 1A draft key', () => {
  assert.equal(storageForReview(null), MANUAL_STORAGE);
  const a = storageForReview('a'.repeat(32)), b = storageForReview('b'.repeat(32));
  assert.notEqual(a, b); assert.notEqual(a, MANUAL_STORAGE);
  assert.throws(() => storageForReview('../manual')); assert.throws(() => storageForReview(''));
});
test('editing a reviewed room retains original decisions and records user overrides', () => {
  const document = room();
  document.reconstruction_proposal = {dimension_decisions: {width: {value: 5, source: 'user_entered'}}, source_run_id: 'protocol-fixture'};
  const edited = change(document, d => { d.room.width = 6; });
  assert.equal(edited.reconstruction_proposal.dimension_decisions.width.value, 5);
  assert.deepEqual(edited.reconstruction_proposal.editor_overrides.width, {value: 6, source: 'user_edited_in_1a'});
  assert.equal(document.room.width, 5);
});
