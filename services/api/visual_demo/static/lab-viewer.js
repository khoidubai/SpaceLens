import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {PLYLoader} from 'three/addons/loaders/PLYLoader.js';

export class Viewer {
  constructor(element) {
    this.element = element;
    this.scene = new THREE.Scene();
    this.camera = new THREE.PerspectiveCamera(48, 1, .001, 10000);
    this.renderer = new THREE.WebGLRenderer({antialias: true, preserveDrawingBuffer: true});
    this.renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    this.renderer.setClearColor('#14202e');
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    element.append(this.renderer.domElement);
    this.renderer.domElement.tabIndex = 0;
    this.controls = new OrbitControls(this.camera, this.renderer.domElement);
    this.controls.listenToKeyEvents(this.renderer.domElement);
    this.controls.screenSpacePanning = true;
    this.label = document.createElement('span'); this.label.className = 'viewer-status'; element.append(this.label);
    const exit = document.createElement('button'); exit.className='exit-fullscreen';exit.textContent='Exit fullscreen';
    exit.onclick=()=>document.exitFullscreen();element.append(exit);
    this.controls.addEventListener('change', () => {
      element.dataset.cameraPosition = this.camera.position.toArray().join(',');
      element.dataset.cameraTarget = this.controls.target.toArray().join(',');
      this.draw(); if (this.changed) this.changed();
    });
    new ResizeObserver(() => {if(!element.clientWidth||!element.clientHeight)return;this.renderer.setSize(element.clientWidth, element.clientHeight); this.camera.aspect = element.clientWidth / element.clientHeight; this.camera.updateProjectionMatrix(); this.draw();}).observe(element);
  }
  draw() {
    this.renderer.render(this.scene, this.camera);
    this.element.dataset.triangles = this.renderer.info.render.triangles;
    this.element.dataset.points = this.renderer.info.render.points;
  }
  clear() {
    if (this.object) {
      this.scene.remove(this.object);
      this.object.traverse(item => {item.geometry?.dispose(); if (item.material) {for (const material of Array.isArray(item.material) ? item.material : [item.material]) material.dispose();}});
    }
    this.object = null;
  }
  async load(url, kind) {
    const revision = this.revision = (this.revision || 0) + 1;
    this.clear(); this.label.textContent = 'Đang đọc artifact thực tế…'; this.element.dataset.state = 'loading';
    try {
      let object;
      if (kind === 'cameras') {
        const response = await fetch(url); if (!response.ok) throw new Error('Camera poses không có sẵn');
        const poses = await response.json(); object = new THREE.Group();
        for (const camera of poses.cameras) {
          const matrix = new THREE.Matrix4().fromArray(camera.camera_to_first.flat()).transpose();
          const geometry = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(), new THREE.Vector3(-.12,-.08,.2),new THREE.Vector3(.12,-.08,.2),new THREE.Vector3(),new THREE.Vector3(.12,.08,.2),new THREE.Vector3(-.12,.08,.2),new THREE.Vector3()]);
          const line = new THREE.Line(geometry,new THREE.LineBasicMaterial({color:0xc0b6ff})); line.applyMatrix4(matrix); object.add(line);
        }
        object.applyMatrix4(new THREE.Matrix4().makeScale(1,-1,-1));
      } else if (kind.endsWith('.ply')) {
        const geometry = await new PLYLoader().loadAsync(url); geometry.applyMatrix4(new THREE.Matrix4().makeScale(1,-1,-1));
        object = new THREE.Points(geometry,new THREE.PointsMaterial({vertexColors:true,size:.012}));
      } else {
        object = (await new GLTFLoader().loadAsync(url)).scene;
        object.traverse(item => {if (item.isMesh) {const original=item.material;item.material=new THREE.MeshBasicMaterial({vertexColors:!!item.geometry.getAttribute('color'),map:original.map || null,color:original.color,side:THREE.DoubleSide});original.dispose();}});
      }
      if(revision!==this.revision){object.traverse(item=>{item.geometry?.dispose();for(const material of Array.isArray(item.material)?item.material:[item.material])material?.dispose();});return;}
      this.object = object; this.scene.add(object);
      const box = new THREE.Box3().setFromObject(object), center=box.getCenter(new THREE.Vector3()), size=box.getSize(new THREE.Vector3());
      const aspect=Number.isFinite(this.camera.aspect)&&this.camera.aspect>0?this.camera.aspect:1;
      const max=Math.max(size.x,size.y,size.z,.1),distance=max/(2*Math.tan(this.camera.fov*Math.PI/360))*1.4/Math.max(.1,Math.min(aspect,1));
      this.camera.position.copy(center).add(new THREE.Vector3(.08*max,.04*max,distance));this.controls.target.copy(center);this.camera.near=max/10000;this.camera.far=max*1000;this.camera.updateProjectionMatrix();this.controls.update();this.controls.saveState();
      this.element.dataset.state='ready';this.element.dataset.asset=kind;this.label.textContent=kind+' · actual artifact';this.draw();
    } catch(error) {if(revision!==this.revision)return;this.element.dataset.state='unavailable';this.label.textContent=error.message+' · không tạo dữ liệu thay thế';this.draw();}
  }
  reset(){this.controls.reset();this.draw();}
  sync(other){this.camera.position.copy(other.camera.position);this.controls.target.copy(other.controls.target);this.camera.near=other.camera.near;this.camera.far=other.camera.far;this.camera.updateProjectionMatrix();this.controls.update();this.draw();}
  async screenshot(){this.draw();const blob=await new Promise(resolve=>this.renderer.domElement.toBlob(resolve,'image/png'));if(!blob)throw new Error('Canvas screenshot unavailable');const response=await fetch('/api/lab/screenshots',{method:'POST',headers:{'Content-Type':'image/png'},body:blob});if(!response.ok)throw new Error('Screenshot could not be saved');const saved=await response.json();this.element.dataset.screenshot=saved.file;const link=document.createElement('a');link.href=saved.url;link.download='spacelens-actual-view.png';link.click();}
}
