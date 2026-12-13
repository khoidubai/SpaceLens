import * as THREE from 'three';
import {Viewer} from '../lab-viewer.js';

export class EvidenceViewer extends Viewer {
  clear() {
    if (this.overlays) {
      this.scene.remove(this.overlays);
      this.overlays.traverse(item => { item.geometry?.dispose(); item.material?.dispose(); });
      this.overlays = null;
    }
    super.clear();
  }
  async result(result, proposal, mode = 'simplified_mesh') {
    await this.load(result.files[mode], mode === 'pointcloud' ? 'raw.ply' : 'scene.glb');
    if (this.element.dataset.state !== 'ready') throw new Error('Actual reconstruction artifact unavailable');
    this.overlays = new THREE.Group(); this.overlays.name = 'inferred_plane_outlines';
    for (const plane of proposal.planes) if (plane.inferred_envelope_gltf.length >= 3) {
      const geometry = new THREE.BufferGeometry().setFromPoints(plane.inferred_envelope_gltf.map(p => new THREE.Vector3(...p)));
      const line = new THREE.LineLoop(geometry, new THREE.LineBasicMaterial({color: 0xa699ef, depthTest: false, transparent: true, opacity: .6}));
      line.userData.planeId = plane.id; line.renderOrder = 2; this.overlays.add(line);
    }
    this.scene.add(this.overlays); this.setOutlines(this.showOutlines !== false); this.draw();
  }
  selectPlane(id) {
    this.overlays?.traverse(item => { if (item.material) { item.material.color.setHex(item.userData.planeId === id ? 0xffd77c : 0xa699ef); item.material.opacity = item.userData.planeId === id ? 1 : .35; } });
    this.draw();
  }
  setOutlines(value) { this.showOutlines = value; if (this.overlays) this.overlays.visible = value; this.draw(); }
}
