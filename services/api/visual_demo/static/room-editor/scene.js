import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFExporter} from 'three/addons/exporters/GLTFExporter.js';
import {WALLS, wallPanels} from './model.mjs?v=1';
import {buildFurniture} from './furniture-scene.js';
import {place} from './furniture.mjs';

const palette = {wall: 0xe8eaf0, floor: 0xc7c2b7, ceiling: 0xf5f5f0, door: 0xc49762, window: 0x7da7c6, column: 0xa0a7b7};
function material(color, options = {}) { return new THREE.MeshStandardMaterial({color, roughness: .85, ...options}); }
function box(parent, name, size, position, mat, metadata = {}) {
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(...size), mat);
  mesh.name = name; mesh.position.set(...position); mesh.userData = metadata; parent.add(mesh); return mesh;
}
export function buildRoom(document) {
  const {width: w, length: l, height: h, wall_thickness: t} = document.room;
  const group = new THREE.Group(); group.name = 'SpaceLens_manual_room';
  group.userData = {schema_version: document.schema_version, units: 'm', provenance: document.provenance,
    room: document.room, elements: document.elements, furniture: document.furniture || [], origin: document.origin,
    reconstruction_proposal: document.reconstruction_proposal};
  box(group, 'floor', [w + 2 * t, t, l + 2 * t], [w / 2, -t / 2, l / 2], material(palette.floor), {source: 'user_defined'});
  const roof = box(group, 'ceiling', [w + 2 * t, t, l + 2 * t], [w / 2, h + t / 2, l / 2], material(palette.ceiling), {source: 'user_defined'});
  const walls = {};
  for (const wall of WALLS) {
    const wallGroup = new THREE.Group(); wallGroup.name = 'wall_' + wall;
    wallGroup.userData = {wall, source: 'user_defined'}; group.add(wallGroup); walls[wall] = wallGroup;
    const mat = material(palette.wall);
    if (wall === 'front' || wall === 'back') for (const x of [-t / 2, w + t / 2]) {
      box(wallGroup, 'wall_corner', [t, h, t], [x, h / 2, wall === 'front' ? -t / 2 : l + t / 2], mat, {source: 'user_defined'});
    }
    for (const p of wallPanels(document, wall)) {
      const width = p.x1 - p.x0, height = p.y1 - p.y0, u = (p.x0 + p.x1) / 2, y = (p.y0 + p.y1) / 2;
      const horizontal = wall === 'front' || wall === 'back';
      box(wallGroup, 'wall_panel', horizontal ? [width, height, t] : [t, height, width],
        horizontal ? [u, y, wall === 'front' ? -t / 2 : l + t / 2] : [wall === 'left' ? -t / 2 : w + t / 2, y, u], mat,
        {wall, source: 'user_defined'});
    }
  }
  for (const e of document.elements) {
    const component = new THREE.Group(); component.name = e.type + '_' + e.id;
    component.userData = {element_id: e.id, type: e.type, source: 'user_defined', label: e.label};
    if (e.type === 'column') {
      group.add(component);
      box(component, 'column_body', [e.width, e.height, e.depth],
        [e.position.x + e.width / 2, e.height / 2, e.position.z + e.depth / 2], material(palette.column));
    } else {
      // Local X is wall distance, Y is height; local Z is wall thickness.
      const horizontal = e.wall === 'front' || e.wall === 'back';
      if (!horizontal) component.rotation.y = -Math.PI / 2;
      component.position.set(horizontal ? e.offset : e.wall === 'left' ? -t / 2 : w + t / 2,
        e.type === 'window' ? e.sill : 0, horizontal ? e.wall === 'front' ? -t / 2 : l + t / 2 : e.offset);
      walls[e.wall].add(component);
      const frame = Math.min(.045, e.width / 6, e.height / 6), mat = material(palette[e.type]);
      box(component, 'jamb_left', [frame, e.height, t + .02], [frame / 2, e.height / 2, 0], mat);
      box(component, 'jamb_right', [frame, e.height, t + .02], [e.width - frame / 2, e.height / 2, 0], mat);
      box(component, 'lintel', [e.width, frame, t + .02], [e.width / 2, e.height - frame / 2, 0], mat);
      if (e.type === 'window') {
        box(component, 'sill', [e.width, frame, t + .04], [e.width / 2, frame / 2, 0], mat);
        box(component, 'glass', [Math.max(.001, e.width - 2 * frame), Math.max(.001, e.height - 2 * frame), .008],
          [e.width / 2, e.height / 2, 0], material(0x8fc4de, {transparent: true, opacity: .20, depthWrite: false}));
      }
    }
  }
  for (const item of document.furniture || []) group.add(buildFurniture(item));
  return {group, walls, roof};
}
function dispose(object) {
  const geometries = new Set(), materials = new Set();
  object.traverse(child => { if (child.geometry) geometries.add(child.geometry); if (child.material) materials.add(child.material); });
  geometries.forEach(item => item.dispose()); materials.forEach(item => item.dispose());
}
export class RoomViewer {
  constructor(container, onSelect, onMove = () => {}, canDrag = () => true) {
    this.container = container; this.scene = new THREE.Scene(); this.scene.background = new THREE.Color(0x131e2e);
    this.renderer = new THREE.WebGLRenderer({antialias: true});
    this.renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.renderer.domElement.setAttribute('aria-label', 'Interactive parametric room viewer');
    this.renderer.domElement.tabIndex = 0; container.prepend(this.renderer.domElement);
    this.camera = new THREE.PerspectiveCamera(45, 1, .01, 1000);
    this.controls = new OrbitControls(this.camera, this.renderer.domElement);
    this.controls.enableDamping = true; this.controls.listenToKeyEvents(this.renderer.domElement);
    this.scene.add(new THREE.HemisphereLight(0xffffff, 0x6d7689, 3));
    const light = new THREE.DirectionalLight(0xfff7ea, 3); light.position.set(4, 10, -5); this.scene.add(light);
    this.grid = new THREE.GridHelper(20, 40, 0x425063, 0x29384a); this.grid.position.y = -.51; this.scene.add(this.grid);
    this.axes = new THREE.AxesHelper(1); this.axes.position.set(-.4, 0, -.4); this.scene.add(this.axes);
    this.cutaway = true; this.ceiling = false; this.dirty = true; this.selected = null;
    this.controls.addEventListener('change', () => { this.dirty = true; });
    let down, drag;
    const canvas=this.renderer.domElement;
    canvas.addEventListener('pointerdown',event=>{
      if(event.button!==0||!canDrag())return;
      const hit=this.furnitureHit(event),p=this.floorPoint(event);if(!hit||!p)return;
      const item=this.document.furniture.find(f=>f.id===hit.userData.furniture_id);
      drag={item,object:hit,start:p};this.controls.enabled=false;
      canvas.setPointerCapture(event.pointerId);event.stopImmediatePropagation();
    },true);
    canvas.addEventListener('pointermove',event=>{
      if(!drag)return;event.stopImmediatePropagation();const p=this.floorPoint(event);if(!p)return;
      drag.next=place(drag.item,this.document.room,drag.item.position.x+p.x-drag.start.x,drag.item.position.z+p.z-drag.start.z);
      drag.object.position.x=drag.next.position.x;drag.object.position.z=drag.next.position.z;this.dirty=true;
    },true);
    const finish=event=>{
      if(!drag)return;event.stopImmediatePropagation();const current=drag;drag=null;this.controls.enabled=true;
      if(canvas.hasPointerCapture(event.pointerId))canvas.releasePointerCapture(event.pointerId);
      if(event.type==='pointercancel'){this.update(this.document);return;}
      if(current.next)onMove(current.next);else onSelect(current.item.id);
    };
    canvas.addEventListener('pointerup',finish,true);canvas.addEventListener('pointercancel',finish,true);
    container.addEventListener('pointerdown', event => { down = {x: event.clientX, y: event.clientY}; });
    container.addEventListener('pointerup', event => {
      if (!this.model || !down || Math.hypot(event.clientX - down.x, event.clientY - down.y) > 5 || event.button !== 0) return;
      const rect = this.renderer.domElement.getBoundingClientRect(), ray = new THREE.Raycaster();
      ray.setFromCamera(new THREE.Vector2((event.clientX - rect.left) / rect.width * 2 - 1, 1 - (event.clientY - rect.top) / rect.height * 2), this.camera);
      for (const hit of ray.intersectObject(this.model.group, true)) {
        let object = hit.object, id = null, visible = true;
        while (object) { if (!object.visible) visible = false; if (object.userData.element_id) id = object.userData.element_id; object = object.parent; }
        if (!visible) continue;
        if (id) onSelect(id); break; // Do not select through an opaque wall.
      }
    });
    new ResizeObserver(() => {
      const w = container.clientWidth, h = container.clientHeight;
      this.renderer.setSize(w, h); this.camera.aspect = w / h; this.camera.updateProjectionMatrix(); this.dirty = true;
    }).observe(container);
    this.camera.position.set(8, 7, -8); this.controls.target.set(0, 0, 0);
    const animate = () => {
      requestAnimationFrame(animate); const changed = this.controls.update();
      if (changed || this.dirty) {
        this.visibility(); this.renderer.render(this.scene, this.camera); this.dirty = false;
        container.dataset.camera = this.camera.position.toArray().map(x => x.toFixed(4)).join(',');
        container.dataset.target = this.controls.target.toArray().map(x => x.toFixed(4)).join(',');
        container.dataset.triangles = this.renderer.info.render.triangles;
      }
    }; animate();
  }
  ray(event) {
    const r=this.renderer.domElement.getBoundingClientRect(),ray=new THREE.Raycaster();
    ray.setFromCamera(new THREE.Vector2((event.clientX-r.left)/r.width*2-1,1-(event.clientY-r.top)/r.height*2),this.camera);return ray;
  }
  floorPoint(event) { return this.ray(event).ray.intersectPlane(new THREE.Plane(new THREE.Vector3(0,1,0),0),new THREE.Vector3()); }
  furnitureHit(event) {
    if(!this.model)return null;
    for(const hit of this.ray(event).intersectObject(this.model.group,true)) {
      let node=hit.object,found=null,visible=true;
      while(node){if(!node.visible)visible=false;if(node.userData.furniture_id)found=node;node=node.parent;}
      if(!visible)continue;return found; // Opaque architecture blocks selection.
    }return null;
  }
  update(document, reset = false) {
    if (this.helper) { this.scene.remove(this.helper); dispose(this.helper); this.helper = null; }
    if (this.model) { this.scene.remove(this.model.group); dispose(this.model.group); }
    this.document = document; this.model = buildRoom(document); this.scene.add(this.model.group);
    const r = document.room;
    this.grid.position.set(r.width / 2, -r.wall_thickness - .005, r.length / 2);
    this.grid.scale.setScalar(Math.max(r.width, r.length) / 12);
    this.container.dataset.state = 'ready'; this.container.dataset.elements = document.elements.length;
    this.select(this.selected); if (reset) this.view('iso'); this.dirty = true;
  }
  visibility() {
    if (!this.model) return;
    const {width: w, length: l} = this.document.room, p = this.camera.position;
    const hidden = {front: p.z < 0, back: p.z > l, left: p.x < 0, right: p.x > w};
    for (const wall of WALLS) this.model.walls[wall].visible = !this.cutaway || !hidden[wall];
    this.model.roof.visible = this.ceiling;
  }
  select(id) {
    this.selected = id;
    if (this.helper) { this.scene.remove(this.helper); dispose(this.helper); this.helper = null; }
    let object; this.model?.group.traverse(child => { if (child.userData.element_id === id || child.userData.furniture_id === id) object = child; });
    if (object) { this.helper = new THREE.BoxHelper(object, 0x9b91ff); this.scene.add(this.helper); }
    this.dirty = true;
  }
  view(kind) {
    if (!this.document) return;
    const {width: w, length: l, height: h} = this.document.room;
    const size = Math.max(w, l, h), distance = size * 1.8 / Math.min(this.camera.aspect, 1);
    const target = new THREE.Vector3(w / 2, h / 2, l / 2);
    const offsets = {iso: [.85, .75, -1], top: [0, 1.3, -.0001], front: [0, .08, -1.3], right: [1.3, .08, 0]};
    const offset = new THREE.Vector3(...offsets[kind]).normalize().multiplyScalar(distance);
    // Drain orbit/pan damping before a preset so reset is exact after a drag.
    this.controls.enableDamping = false; this.controls.update();
    this.camera.position.copy(target).add(offset); this.controls.target.copy(target);
    this.controls.minDistance = size * .03; this.controls.maxDistance = size * 15;
    this.camera.near = .01; this.camera.far = size * 100; this.camera.updateProjectionMatrix();
    this.controls.update(); this.controls.enableDamping = true; this.dirty = true;
  }
  async exportGLB() {
    const model = buildRoom(this.document); // Canonical complete room, independent of cutaway/selection/grid.
    try {
      const result = await new GLTFExporter().parseAsync(model.group, {binary: true, onlyVisible: false});
      return result;
    } finally { dispose(model.group); }
  }
}
