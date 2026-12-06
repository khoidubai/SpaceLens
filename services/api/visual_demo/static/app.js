import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { PLYLoader } from 'three/addons/loaders/PLYLoader.js';

const $ = id => document.getElementById(id);
const count = value => new Intl.NumberFormat('en-US').format(value);
const bytes = value => value >= 1048576 ? `${(value / 1048576).toFixed(2)} MiB` : `${(value / 1024).toFixed(1)} KiB`;
const state = {input: null, result: null, mode: 'full', busy: false, ready: false, serial: 0, cache: new Map()};
const viewer = $('viewer');
let renderer, camera, controls, currentObject, fitSaved = false, needsRender = true;

function error(message) {
  $('error').textContent = message;
  $('error').hidden = !message;
}
async function request(url, options) {
  const response = await fetch(url, options);
  if (!response.ok) {
    const value = await response.json().catch(() => ({}));
    throw new Error(typeof value.detail === 'string' ? value.detail : `Request failed (${response.status})`);
  }
  return response.json();
}
function message(text) {
  $('viewer-message').textContent = text;
  $('viewer-message').hidden = !text;
}
function dispose(object) {
  object.traverse(child => {
    child.geometry?.dispose();
    const materials = Array.isArray(child.material) ? child.material : [child.material];
    for (const material of materials) if (material) {
      for (const item of Object.values(material)) if (item?.isTexture) item.dispose();
      material.dispose();
    }
  });
}
const scene = new THREE.Scene();
scene.add(new THREE.HemisphereLight(0xffffff, 0x40506b, 2.4));
const light = new THREE.DirectionalLight(0xffffff, 2);
light.position.set(1, 4, 4);
scene.add(light);

function initializeViewer() {
  renderer = new THREE.WebGLRenderer({antialias: true, alpha: true});
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1;
  renderer.domElement.setAttribute('aria-label', 'Interactive reconstruction viewer');
  renderer.domElement.dataset.webgl = 'ready';
  viewer.prepend(renderer.domElement);
  camera = new THREE.PerspectiveCamera(48, 1, .01, 1000);
  controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.dampingFactor = .09;
  controls.screenSpacePanning = true;
  controls.addEventListener('change', () => {
    needsRender = true;
    viewer.dataset.cameraPosition = camera.position.toArray().map(v => v.toFixed(5)).join(',');
    viewer.dataset.cameraTarget = controls.target.toArray().map(v => v.toFixed(5)).join(',');
  });
  new ResizeObserver(() => {
    const width = viewer.clientWidth, height = viewer.clientHeight;
    renderer.setSize(width, height);
    camera.aspect = width / height;
    camera.updateProjectionMatrix();
    needsRender = true;
  }).observe(viewer);
  function animate() {
    requestAnimationFrame(animate);
    const changed = controls.update();
    if (needsRender || changed) {
      renderer.render(scene, camera);
      renderer.domElement.dataset.renderedTriangles = renderer.info.render.triangles;
      renderer.domElement.dataset.renderedPoints = renderer.info.render.points;
      needsRender = false;
    }
  }
  animate();
  message('Chọn ảnh hoặc mở một reconstruction đã chạy.');
}
function fitCamera(object) {
  const box = new THREE.Box3().setFromObject(object);
  const center = box.getCenter(new THREE.Vector3());
  const size = box.getSize(new THREE.Vector3());
  const maxSize = Math.max(size.x, size.y, size.z, .1);
  const vertical = maxSize / (2 * Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)));
  const distance = vertical * 1.4 / Math.min(camera.aspect, 1);
  camera.position.copy(center).add(new THREE.Vector3(maxSize * .09, maxSize * .05, distance));
  camera.near = Math.max(maxSize / 10000, .001);
  camera.far = maxSize * 1000;
  camera.updateProjectionMatrix();
  controls.target.copy(center);
  controls.minDistance = maxSize * .015;
  controls.maxDistance = maxSize * 30;
  controls.update();
  controls.saveState();
  fitSaved = true;
  needsRender = true;
}
function clearViewer() {
  state.serial++;
  if (currentObject) scene.remove(currentObject);
  for (const object of state.cache.values()) dispose(object);
  state.cache.clear();
  currentObject = null;
  fitSaved = false;
  viewer.dataset.state = 'empty';
  needsRender = true;
}
function geometryMetrics() {
  if (!state.result) return;
  const full = state.result.metrics.geometry;
  const selected = state.mode === 'simplified' ? state.result.simplified_geometry : full;
  $('metric-triangles').textContent = state.mode === 'pointcloud' ? '—' : count(selected.mesh_triangles);
  $('triangle-scope').textContent = state.mode === 'pointcloud' ? 'Point cloud không có faces' : state.mode === 'full' ? 'Full mesh' : 'Simplified mesh';
  $('metric-file').textContent = bytes(state.mode === 'pointcloud' ? full.pointcloud_bytes : selected.glb_bytes);
  $('file-scope').textContent = state.mode === 'pointcloud' ? 'PLY' : 'GLB';
}
async function showMode(mode) {
  state.mode = mode;
  $('wireframe').disabled = mode === 'pointcloud';
  for (const button of document.querySelectorAll('[data-view]')) {
    button.classList.toggle('active', button.dataset.view === mode);
    button.setAttribute('aria-pressed', String(button.dataset.view === mode));
  }
  geometryMetrics();
  if (!state.result || !renderer) return;
  const serial = ++state.serial;
  message('Đang tải geometry thực tế…');
  try {
    let object = state.cache.get(mode);
    if (!object) {
      if (mode === 'pointcloud') {
        const geometry = await new PLYLoader().loadAsync(state.result.files.pointcloud);
        geometry.applyMatrix4(new THREE.Matrix4().makeScale(1, -1, -1));
        const material = new THREE.PointsMaterial({size: .009, sizeAttenuation: true, vertexColors: true});
        object = new THREE.Points(geometry, material);
      } else {
        const key = mode === 'full' ? 'full_mesh' : 'simplified_mesh';
        object = (await new GLTFLoader().loadAsync(state.result.files[key])).scene;
        object.traverse(child => {
          if (child.isMesh) {
            child.material.side = THREE.DoubleSide;
            child.material.wireframe = $('wireframe').checked;
          }
        });
      }
      if (serial !== state.serial) { dispose(object); return; }
      state.cache.set(mode, object);
    }
    if (serial !== state.serial) return;
    if (currentObject) scene.remove(currentObject);
    currentObject = object;
    scene.add(object);
    if (!fitSaved) fitCamera(object);
    viewer.dataset.state = 'ready';
    viewer.dataset.mode = mode;
    $('view-label').textContent = mode === 'pointcloud' ? 'Colored point cloud · actual PLY' : mode === 'full' ? 'Full mesh · actual GLB' : 'Simplified mesh · actual GLB';
    message('');
    needsRender = true;
  } catch (failure) {
    message('Không tải được geometry. Bạn vẫn có thể export các file kết quả.');
    error(failure.message);
    viewer.dataset.state = 'failed';
  }
}
function showRoom(room) {
  $('room-status').textContent = `${room.estimation.status} · chưa calibration`;
  for (const key of ['width', 'depth', 'height']) {
    const value = room.estimated_room_dimensions_m[key];
    $('dimension-' + key).textContent = value === null ? 'Chưa xác định' : `${value.toFixed(2)} m`;
  }
  $('surface-counts').replaceChildren();
  for (const [key, label] of Object.entries({walls: 'Wall candidates', floor: 'Floor candidates', ceiling: 'Ceiling candidates', unclassified: 'Chưa phân loại'})) {
    const item = document.createElement('span');
    item.textContent = `${label}: ${room.surfaces[key].length}`;
    $('surface-counts').append(item);
  }
  $('room-note').textContent = room.estimation.up_vector ? 'Camera upright là giả định chưa xác minh. Cần thêm góc chụp và reference đo để xác định kích thước.' : 'Chưa có gravity/orientation: các mặt phẳng giữ nguyên trạng thái chưa phân loại. Cần thêm góc chụp và reference đo.';
  $('room-json').textContent = JSON.stringify(room, null, 2);
}
function exportsFor(result) {
  $('export-links').replaceChildren();
  const names = {export: 'Tất cả kết quả · ZIP', full_mesh: 'Full mesh · GLB', simplified_mesh: 'Simplified mesh · GLB', pointcloud: 'Point cloud · PLY', depth: 'Metric depth · NPY', room: 'room.json', camera: 'camera.json', metrics: 'Measured metrics · JSON'};
  for (const [key, label] of Object.entries(names)) if (result.files[key]) {
    const link = document.createElement('a');
    link.textContent = label;
    link.href = result.files[key] + '?download=true';
    link.setAttribute('download', '');
    $('export-links').append(link);
  }
}
async function loadResult(id) {
  error('');
  const result = await request(`/api/runs/${encodeURIComponent(id)}`);
  clearViewer();
  state.result = result;
  const metrics = result.metrics;
  $('rgb').src = result.files.rgb;
  $('rgb').hidden = false;
  $('rgb-empty').hidden = true;
  $('depth').src = result.files.depth_preview;
  $('depth').hidden = false;
  $('depth-empty').hidden = true;
  $('metric-inference').textContent = metrics.timings_seconds.inference.toFixed(3) + ' s';
  $('metric-total').textContent = result.total_processing_seconds.toFixed(3) + ' s';
  $('total-scope').title = result.total_processing_scope;
  $('total-scope').textContent = result.kind === 'saved_baseline' ? 'Saved baseline · full pipeline' : 'Pipeline + LOD + room + export';
  $('metric-memory').textContent = (metrics.gpu_peak_allocated_bytes / 1073741824).toFixed(2) + ' GiB';
  $('metric-points').textContent = count(metrics.geometry.valid_points);
  $('result-kind').textContent = result.kind === 'saved_baseline' ? 'Saved baseline · measured result' : 'New run · measured result';
  $('history').value = result.id;
  showRoom(result.room);
  exportsFor(result);
  await showMode(state.mode);
}
function selectInput(image) {
  state.input = image;
  state.result = null;
  clearViewer();
  message('Ảnh đã chọn. Generate để chạy reconstruction thực tế.');
  $('rgb').src = image.url;
  $('rgb').hidden = false;
  $('rgb-empty').hidden = true;
  $('rgb-size').textContent = image.width ? `${image.width} × ${image.height}` : '';
  $('depth').hidden = true;
  $('depth-empty').hidden = false;
  $('input-name').textContent = image.name;
  $('input-name').title = image.name;
  $('generate').disabled = !state.ready || state.busy;
  for (const id of ['metric-inference', 'metric-total', 'metric-memory', 'metric-points', 'metric-triangles', 'metric-file']) $(id).textContent = '—';
  $('room-status').textContent = 'Chưa có kết quả';
  $('room-note').textContent = 'Không tự suy đoán các kích thước còn thiếu.';
  $('room-json').textContent = 'Chưa có kết quả cho ảnh mới.';
  $('surface-counts').replaceChildren();
  for (const key of ['width', 'depth', 'height']) $('dimension-' + key).textContent = 'Chưa xác định';
  $('history').value = '';
  $('export-links').replaceChildren();
  $('result-kind').textContent = 'Chưa có reconstruction cho ảnh mới';
  $('job-status').textContent = 'Sẵn sàng chạy MoGe-2 thực tế.';
}
async function refreshHistory() {
  const selected = $('history').value;
  const runs = await request('/api/runs');
  $('history').replaceChildren(new Option('Chọn reconstruction…', ''));
  for (const run of runs) $('history').add(new Option(`${run.kind === 'saved_baseline' ? 'Baseline' : 'Generated'} · ${run.name} · ${run.id.slice(0, 8)}`, run.id));
  $('history').value = selected;
  return runs;
}

$('upload').addEventListener('change', async event => {
  const file = event.target.files[0];
  if (!file) return;
  error('');
  if (file.size > 20 * 1024 * 1024) { error('Ảnh tối đa 20 MiB.'); return; }
  const form = new FormData();
  form.append('file', file);
  $('job-status').textContent = 'Đang upload ảnh vào máy local…';
  try { selectInput(await request('/api/uploads', {method: 'POST', body: form})); }
  catch (failure) { error(failure.message); $('job-status').textContent = 'Upload không thành công.'; }
});
$('sample').addEventListener('click', () => selectInput({id: 'official-houseindoor', name: 'Official indoor sample', url: '/api/inputs/official-houseindoor/image'}));
$('generate').addEventListener('click', async () => {
  if (!state.input || state.busy) return;
  state.busy = true;
  selectInput(state.input);
  $('generate').disabled = true;
  $('upload').disabled = true;
  $('sample').disabled = true;
  $('history').disabled = true;
  error('');
  clearViewer();
  message('Đang chạy pipeline MoGe-2 trên GPU…');
  $('job-status').classList.add('processing');
  let timer;
  try {
    const job = await request('/api/jobs', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({input_id: state.input.id, assume_upright: $('upright').checked})});
    viewer.dataset.jobId = job.id;
    const start = Date.now();
    let stage = job.stage;
    timer = setInterval(() => { $('job-status').textContent = `${stage} · ${((Date.now() - start) / 1000).toFixed(0)} s`; }, 250);
    for (;;) {
      const status = await request(`/api/jobs/${job.id}`);
      stage = status.stage;
      if (status.status === 'failed') throw new Error(status.error || 'Reconstruction failed');
      if (status.status === 'completed') break;
      await new Promise(resolve => setTimeout(resolve, 700));
    }
    clearInterval(timer);
    await refreshHistory();
    await loadResult(job.id);
    $('job-status').textContent = 'Hoàn tất · kết quả inference thực tế đã được lưu.';
  } catch (failure) {
    message('Lượt chạy chưa hoàn tất. Xem thông báo lỗi và thử lại.');
    error(failure.message);
    $('job-status').textContent = 'Không có kết quả mới cho lượt chạy này.';
  } finally {
    clearInterval(timer);
    state.busy = false;
    $('generate').disabled = !state.ready;
    $('upload').disabled = false;
    $('sample').disabled = false;
    $('history').disabled = false;
    $('job-status').classList.remove('processing');
  }
});
for (const button of document.querySelectorAll('[data-view]')) button.addEventListener('click', () => showMode(button.dataset.view));
$('reset-camera').addEventListener('click', () => { if (fitSaved) { controls.reset(); needsRender = true; } });
$('wireframe').addEventListener('change', () => {
  for (const object of state.cache.values()) object.traverse(child => {
    if (child.isMesh) child.material.wireframe = $('wireframe').checked;
  });
  needsRender = true;
});
$('history').addEventListener('change', async event => {
  if (event.target.value && !state.busy) try { await loadResult(event.target.value); }
  catch (failure) { error(failure.message); }
});

async function boot() {
  try { initializeViewer(); } catch (failure) { message('WebGL không khả dụng trong trình duyệt này.'); error(failure.message); }
  try {
    const [health, inputs, runs] = await Promise.all([request('/api/health'), request('/api/inputs'), refreshHistory()]);
    state.ready = health.cuda_available && health.checkpoint_available && health.source_available;
    $('gpu-status').textContent = health.cuda_available ? health.gpu.replace('NVIDIA GeForce ', '') : 'CUDA chưa sẵn sàng';
    $('gpu-status').title = `${health.gpu || 'No GPU'} · ${health.torch}`;
    if (inputs.length) { selectInput(inputs[0]); $('sample').hidden = false; }
    if (runs.length) await loadResult(runs[0].id);
    if (!state.ready) error('Chưa đủ CUDA/checkpoint/source để Generate. Bạn vẫn có thể xem kết quả đã chạy.');
  } catch (failure) { error(failure.message); }
}
boot();
