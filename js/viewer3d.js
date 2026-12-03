/* Interactive 3D viewer (Three.js r170, vendored in /vendor/three).
   Orbit: drag / one-finger · Zoom: wheel / pinch / + − buttons · Pan: right-drag / two-finger
   Keyboard: focus the viewer, arrow keys orbit, + / − zoom, R resets the view. */
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const host = document.getElementById('viewer');
const status = host.querySelector('.viewer-status');
const tabs = [...document.querySelectorAll('[data-model]')];
const infos = [...document.querySelectorAll('.model-info')];
const autoBtn = document.getElementById('btn-autorotate');
const wireBtn = document.getElementById('btn-wire');

const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.85;
renderer.shadowMap.enabled = true;
renderer.domElement.setAttribute('aria-hidden', 'true');
host.prepend(renderer.domElement);

const scene = new THREE.Scene();
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

const camera = new THREE.PerspectiveCamera(40, 4 / 3, 0.01, 100);
const key = new THREE.DirectionalLight(0xffffff, 1.2);
key.position.set(4, 6, 5);
key.castShadow = true;
key.shadow.mapSize.set(1024, 1024);
scene.add(key, new THREE.HemisphereLight(0xfff4e6, 0x2a2a30, 0.5));

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 0.5;
controls.maxDistance = 20;
controls.listenToKeyEvents(host); // arrow keys orbit when the viewer has focus
controls.keys = { LEFT: 'ArrowLeft', UP: 'ArrowUp', RIGHT: 'ArrowRight', BOTTOM: 'ArrowDown' };
controls.keyRotateSpeed = 1.2;

const loader = new GLTFLoader();
const cache = new Map();
let current = null;
let home = { pos: new THREE.Vector3(), target: new THREE.Vector3() };
let autoRotate = !window.MMS.reducedMotion();
let wire = false;

function setStatus(text) { status.textContent = text; status.style.opacity = text ? '1' : '0'; }

function frame(object) {
  const box = new THREE.Box3().setFromObject(object);
  const size = box.getSize(new THREE.Vector3());
  const center = box.getCenter(new THREE.Vector3());
  const radius = size.length() / 2;
  const dist = radius / Math.sin(THREE.MathUtils.degToRad(camera.fov / 2)) * 0.95;
  home.target.copy(center);
  home.pos.copy(center).add(new THREE.Vector3(0.6, 0.45, 1).normalize().multiplyScalar(dist));
  controls.minDistance = radius * 0.6;
  controls.maxDistance = dist * 3;
  camera.near = dist / 100; camera.far = dist * 10; camera.updateProjectionMatrix();
  resetView();
}

function resetView() {
  camera.position.copy(home.pos);
  controls.target.copy(home.target);
  controls.update();
}

function applyWire(obj) {
  obj.traverse((o) => { if (o.isMesh) { [].concat(o.material).forEach((m) => { m.wireframe = wire; }); } });
}

async function show(name) {
  tabs.forEach((t) => t.setAttribute('aria-pressed', String(t.dataset.model === name)));
  infos.forEach((i) => { i.hidden = i.id !== `info-${name}`; });
  if (current) scene.remove(current);
  setStatus('Loading model…');
  try {
    let obj = cache.get(name);
    if (!obj) {
      const gltf = await loader.loadAsync(`assets/models/${name}.glb`, (e) => {
        if (e.total) setStatus(`Loading model… ${Math.round((e.loaded / e.total) * 100)}%`);
      });
      obj = gltf.scene;
      obj.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
      cache.set(name, obj);
    }
    current = obj;
    applyWire(obj);
    scene.add(obj);
    frame(obj);
    host.setAttribute('aria-label', `3D viewer: ${tabs.find((t) => t.dataset.model === name).textContent.trim()}. Use arrow keys to orbit, plus and minus to zoom, R to reset.`);
    setStatus('');
  } catch (err) {
    console.error(err);
    setStatus('The model could not load. Open the site through a local server (see README).');
  }
}

function zoom(factor) {
  const dir = camera.position.clone().sub(controls.target);
  const len = THREE.MathUtils.clamp(dir.length() * factor, controls.minDistance, controls.maxDistance);
  camera.position.copy(controls.target).add(dir.setLength(len));
  controls.update();
}

function syncAuto() {
  controls.autoRotate = autoRotate;
  controls.autoRotateSpeed = 1.2;
  autoBtn.setAttribute('aria-pressed', String(autoRotate));
}

function resize() {
  const w = host.clientWidth, h = host.clientHeight;
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
}

// UI wiring
tabs.forEach((t) => t.addEventListener('click', () => show(t.dataset.model)));
document.getElementById('btn-zoom-in').addEventListener('click', () => zoom(0.8));
document.getElementById('btn-zoom-out').addEventListener('click', () => zoom(1.25));
document.getElementById('btn-reset').addEventListener('click', resetView);
autoBtn.addEventListener('click', () => { autoRotate = !autoRotate; syncAuto(); });
wireBtn.addEventListener('click', () => {
  wire = !wire; wireBtn.setAttribute('aria-pressed', String(wire));
  if (current) applyWire(current);
});
document.getElementById('btn-full').addEventListener('click', () => {
  if (document.fullscreenElement) document.exitFullscreen();
  else if (host.requestFullscreen) host.requestFullscreen();
});
host.addEventListener('keydown', (e) => {
  if (e.key === '+' || e.key === '=') { zoom(0.85); e.preventDefault(); }
  if (e.key === '-' || e.key === '_') { zoom(1.18); e.preventDefault(); }
  if (e.key === 'r' || e.key === 'R') resetView();
});
// stop auto-rotation as soon as the visitor takes control
controls.addEventListener('start', () => { if (autoRotate) { autoRotate = false; syncAuto(); } });
document.addEventListener('motionchange', (e) => { if (e.detail.reduced) { autoRotate = false; syncAuto(); } });

new ResizeObserver(resize).observe(host);
resize();
syncAuto();

// render only while visible
let running = true;
new IntersectionObserver(([en]) => { running = en.isIntersecting; }).observe(host);
renderer.setAnimationLoop(() => {
  if (!running) return;
  controls.update();
  renderer.render(scene, camera);
});

show(tabs[0].dataset.model);
