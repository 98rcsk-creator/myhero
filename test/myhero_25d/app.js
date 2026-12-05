import * as THREE from '../myhero_3d/vendor/three.module.js';
import { GLTFLoader } from '../myhero_3d/vendor/GLTFLoader.js';
import { RULES, TERRAIN, COINS, createRun, advance, surfaceBelow, hitWithSword } from './physics.js?v=1';

let snapshot = { ready: false };
export function readState() { return JSON.parse(JSON.stringify(snapshot)); }

export async function start() {
  const canvas = document.getElementById('world');
  const context = canvas.getContext('webgl2', { alpha: true, antialias: false, powerPreference: 'low-power' });
  if (!context) throw new Error('WebGL2 is unavailable');
  const renderer = new THREE.WebGLRenderer({ canvas, context, alpha: true, antialias: false });
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.12;
  const scene = new THREE.Scene();
  scene.fog = new THREE.Fog(0xb6deda, 24, 68);
  const camera = new THREE.PerspectiveCamera(45, 1, 0.1, 110);
  scene.add(new THREE.HemisphereLight(0xe8f6ff, 0x5d7451, 2.5));
  const sunlight = new THREE.DirectionalLight(0xffefca, 2.5);
  sunlight.position.set(-5, 13, 8);
  scene.add(sunlight);
  let stopped = false, lowQuality = false, run = createRun();
  let last = 0, accumulator = 0, phase = 0, sampleTime = 0, sampleFrames = 0, fps = 0;
  const keys = new Set(), pointers = new Map();
  const pending = { jump: false, attack: false };
  const cover = document.getElementById('cover');
  const result = document.getElementById('result');
  const health = document.getElementById('health');
  const coinsLabel = document.getElementById('coins');
  const progress = document.getElementById('progress');
  const hint = document.getElementById('hint');

  function fail(error) {
    stopped = true;
    clearInput();
    snapshot.ready = false;
    renderer.setAnimationLoop(null);
    window.showGrassError(error);
  }
  canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); fail(new Error('WebGL context lost')); });

  const cube = new THREE.BoxGeometry(1, 1, 1), materials = new Map();
  function mat(color) {
    if (!materials.has(color)) materials.set(color, new THREE.MeshLambertMaterial({ color }));
    return materials.get(color);
  }
  function block(x, y, z, w, h, d, color, parent = scene) {
    const mesh = new THREE.Mesh(cube, mat(color));
    mesh.position.set(x, y, z); mesh.scale.set(w, h, d); parent.add(mesh);
    return mesh;
  }
  function instances(color, entries) {
    const mesh = new THREE.InstancedMesh(cube, mat(color), entries.length);
    const dummy = new THREE.Object3D();
    entries.forEach((v, i) => {
      dummy.position.set(v[0], v[1], v[2]); dummy.scale.set(v[3], v[4], v[5]);
      dummy.rotation.set(0, v[6] || 0, 0); dummy.updateMatrix(); mesh.setMatrixAt(i, dummy.matrix);
    });
    mesh.computeBoundingSphere(); scene.add(mesh);
    return mesh;
  }

  block(15, -2.5, -10, 100, 0.15, 55, 0x72b4bc);
  for (const ground of TERRAIN) {
    const width = ground.right - ground.left, x = (ground.left + ground.right) / 2;
    if (ground.top === 0) {
      block(x, -1.15, 0, width, 2.1, 3.6, 0xa38a63);
      block(x, -0.1, 0, width, 0.2, 3.8, 0x8caf60);
      block(x, 0.008, 0, width, 0.016, 1.6, 0xd8c794);
    } else {
      block(x, ground.top / 2, 0, width, ground.top, 2.5, 0xb4a17e);
      block(x, ground.top - 0.04, 0, width, 0.08, 2.6, 0x97b46c);
    }
  }
  const grass = [], pebbles = [], trunks = [], crowns = [], crownTips = [];
  for (let i = -2; i < 33; i += 0.9) {
    if (i > 8.6 && i < 11.4) continue;
    grass.push([i, 0.10, -1.55, 0.16, 0.2, 0.18], [i + 0.25, 0.065, 1.6, 0.12, 0.13, 0.16]);
    if (Math.floor(i * 10) % 3 === 0) pebbles.push([i, 0.045, 1.25, 0.22, 0.09, 0.16, 0.2]);
  }
  instances(0x6c9450, grass); instances(0xc5b992, pebbles);
  for (let i = -10; i <= 44; i += 4.5) {
    const z = -7 - (Math.abs(i) % 3), h = 2.9 + Math.sin(i) * 0.5;
    trunks.push([i, 0.8, z, 0.38, 2.6, 0.38]);
    crowns.push([i, h, z, 2.5, 1.8, 2.5]);
    crownTips.push([i - 0.2, h + 1.1, z, 1.7, 0.7, 1.8]);
  }
  instances(0xa38c65, trunks); instances(0x6ea283, crowns); instances(0x94bb8b, crownTips);
  const hills = new THREE.ConeGeometry(1, 1, 6);
  for (let i = -22; i <= 65; i += 15) {
    const hill = new THREE.Mesh(hills, mat(0x9ec1ac));
    hill.position.set(i, 0.7, -25); hill.scale.set(12, 8 + Math.sin(i) * 2, 8); scene.add(hill);
  }
  instances(0xeff5dd, [[-8, 8, -18, 6, 0.8, 2], [-9, 8.5, -18, 3, 0.5, 1.6], [16, 9, -22, 7, 0.7, 2], [17, 9.5, -22, 4, 0.5, 1.8], [39, 8, -19, 7, 0.7, 2]]);
  const goal = new THREE.Group(); goal.position.x = RULES.goal; scene.add(goal);
  block(-0.75, 1.55, -0.65, 0.16, 3.1, 0.16, 0xb89a61, goal);
  block(0.75, 1.55, -0.65, 0.16, 3.1, 0.16, 0xb89a61, goal);
  block(0, 2.86, -0.65, 1.7, 0.55, 0.12, 0x277c6c, goal);
  block(0, 2.86, -0.57, 0.44, 0.27, 0.04, 0xf3d37d, goal);
  block(0, 0.04, 0, 2, 0.08, 1.8, 0xe7d7a3, goal);
  // The two small flags mark the actual edges of the pit.
  for (const x of [8.8, 11.2]) {
    block(x, 0.43, -1.3, 0.07, 0.86, 0.07, 0xa68b61);
    block(x + 0.15, 0.7, -1.3, 0.34, 0.23, 0.04, 0xe6b24e);
  }
  const enemy = new THREE.Group(); scene.add(enemy);
  block(0, 0.48, 0, 1, 0.85, 0.95, 0xd2774e, enemy);
  block(-0.3, 0.98, 0, 0.18, 0.2, 0.3, 0xeac98a, enemy);
  block(0.3, 0.98, 0, 0.18, 0.2, 0.3, 0xeac98a, enemy);
  for (const x of [-0.24, 0.24]) {
    block(x, 0.61, 0.485, 0.17, 0.18, 0.03, 0xffefd4, enemy);
    block(x - 0.03, 0.61, 0.51, 0.07, 0.10, 0.02, 0x412f27, enemy);
  }
  block(0, 0.31, 0.485, 0.22, 0.04, 0.03, 0x663f2e, enemy);
  const coinGeometry = new THREE.CylinderGeometry(0.24, 0.24, 0.10, 12);
  coinGeometry.rotateX(Math.PI / 2);
  const coinMeshes = COINS.map(([x, y]) => {
    const mesh = new THREE.Mesh(coinGeometry, mat(0xf8bb39));
    mesh.position.set(x, y, 0); scene.add(mesh); return mesh;
  });

  let watchdog;
  const gltf = await Promise.race([
    new GLTFLoader().loadAsync('myhero_3d/hero_block_v1.glb'),
    new Promise((_, reject) => { watchdog = setTimeout(() => reject(new Error('Model load timed out')), 25000); }),
  ]).finally(() => clearTimeout(watchdog));
  if (stopped) return;
  const avatar = new THREE.Group(), visual = gltf.scene;
  avatar.add(visual); scene.add(avatar);
  const pivots = {};
  for (const name of ['Arm_L', 'Arm_R', 'Leg_L', 'Leg_R']) {
    const node = visual.getObjectByName(name);
    if (!node) throw new Error('Missing Blender pivot ' + name);
    pivots[name] = { node, base: node.quaternion.clone() };
  }
  const sword = visual.getObjectByName('Sword');
  if (!sword) throw new Error('Missing Blender sword');
  // Face the blade along the travel axis instead of beside the narrow lane.
  sword.quaternion.identity();
  const bladeBox = new THREE.Box3();
  const bladeMeshes = [];
  sword.traverse(node => { if (node.isMesh && /SwordBlade|SwordPoint/.test(node.name)) bladeMeshes.push(node); });
  if (bladeMeshes.length !== 2) throw new Error('Missing blade geometry');
  const meshBox = new THREE.Box3();
  const shadow = new THREE.Mesh(new THREE.CircleGeometry(0.48, 16), new THREE.MeshBasicMaterial({ color: 0x314b35, opacity: 0.18, transparent: true, depthWrite: false }));
  shadow.rotation.x = -Math.PI / 2; scene.add(shadow);
  const xAxis = new THREE.Vector3(1, 0, 0), rotation = new THREE.Quaternion();
  const look = new THREE.Vector3();

  function resize() {
    const width = Math.max(1, window.innerWidth), height = Math.max(1, window.innerHeight);
    renderer.setPixelRatio(lowQuality ? 0.85 : Math.min(window.devicePixelRatio || 1, 1.25));
    renderer.setSize(width, height, false);
    camera.aspect = width / height; camera.updateProjectionMatrix();
  }
  resize(); window.addEventListener('resize', resize);

  function clearInput() {
    keys.clear(); pointers.clear(); pending.jump = false; pending.attack = false;
    for (const id of ['left', 'right', 'jump', 'attack']) document.getElementById(id).classList.remove('pressed');
  }
  function held(action) { return Array.from(pointers.values()).includes(action); }
  for (const action of ['left', 'right', 'jump', 'attack']) {
    const button = document.getElementById(action);
    button.addEventListener('pointerdown', e => {
      if (e.button !== 0 || run.status !== 'playing' || stopped) return;
      e.preventDefault(); pointers.set(e.pointerId, action); button.setPointerCapture(e.pointerId);
      button.classList.add('pressed');
      if (action === 'jump' || action === 'attack') pending[action] = true;
    });
    for (const type of ['pointerup', 'pointercancel', 'lostpointercapture']) button.addEventListener(type, e => {
      pointers.delete(e.pointerId); button.classList.toggle('pressed', held(action));
    });
  }
  document.addEventListener('keydown', e => {
    if (e.ctrlKey || e.metaKey || e.altKey || e.isComposing) return;
    if (!['KeyA', 'KeyD', 'ArrowLeft', 'ArrowRight', 'Space', 'KeyZ', 'KeyX'].includes(e.code)) return;
    if (e.target instanceof Element && e.target.closest('.tools button,#result button,#retry,a') && e.code === 'Space') return;
    e.preventDefault(); keys.add(e.code);
    if (!e.repeat) {
      if (e.code === 'Space') pending.jump = true;
      if (e.code === 'KeyZ' || e.code === 'KeyX') pending.attack = true;
    }
  });
  document.addEventListener('keyup', e => keys.delete(e.code));
  window.addEventListener('blur', clearInput);
  document.addEventListener('visibilitychange', () => { clearInput(); last = 0; accumulator = 0; });
  document.getElementById('quality').addEventListener('click', () => {
    lowQuality = !lowQuality;
    document.getElementById('quality').textContent = lowQuality ? '画質：軽量' : '画質：標準';
    resize();
  });
  function restart() {
    clearInput(); run = createRun(); accumulator = 0; phase = 0; last = 0;
    result.hidden = true; updateHud();
  }
  document.getElementById('reset').addEventListener('click', restart);
  document.getElementById('again').addEventListener('click', () => { restart(); document.getElementById('right').focus({ preventScroll: true }); });

  function pose() {
    const moving = run.status === 'playing' ? Math.min(1, Math.abs(run.vx) / RULES.speed) : 0;
    avatar.position.set(run.x, run.y, 0); avatar.rotation.y = run.facing * Math.PI / 2;
    avatar.visible = run.invulnerable <= 0 || Math.floor(run.invulnerable * 12) % 2 === 0;
    visual.position.y = run.grounded ? Math.abs(Math.sin(phase)) * 0.025 * moving : 0;
    const progress = 1 - run.attackTime / RULES.attackDuration;
    const swing = run.attackTime <= 0 ? 0 : progress < 0.22 ? -Math.sin(progress / 0.22 * Math.PI / 2) * 1.5
      : progress < 0.78 ? -1.5 + (progress - 0.22) / 0.56 * 2.35 : 0.85 * (1 - (progress - 0.78) / 0.22);
    const angles = {
      Leg_L: Math.sin(phase) * 0.57 * moving, Leg_R: -Math.sin(phase) * 0.57 * moving,
      Arm_L: -Math.sin(phase) * 0.48 * moving + (run.grounded ? 0 : -0.45),
      Arm_R: run.attackTime > 0 ? swing : Math.sin(phase) * 0.32 * moving,
    };
    for (const name of Object.keys(pivots)) {
      const p = pivots[name]; p.node.quaternion.copy(p.base).multiply(rotation.setFromAxisAngle(xAxis, angles[name]));
    }
    const floor = surfaceBelow(run.x, run.y);
    shadow.visible = floor !== null && run.y >= floor;
    shadow.position.set(run.x, (floor || 0) + 0.025, 0);
    shadow.material.opacity = Math.max(0.06, 0.18 - (run.y - (floor || 0)) * 0.055);
  }
  function swordHit() {
    if (run.attackTime <= 0 || !run.enemyAlive) return;
    avatar.updateMatrixWorld(true); bladeBox.makeEmpty();
    for (const mesh of bladeMeshes) bladeBox.union(meshBox.setFromObject(mesh, true));
    hitWithSword(run, { minX: bladeBox.min.x, maxX: bladeBox.max.x, minY: bladeBox.min.y, maxY: bladeBox.max.y, minZ: bladeBox.min.z, maxZ: bladeBox.max.z });
  }
  function updateHud() {
    const count = run.coins.filter(Boolean).length;
    health.textContent = 'HP ' + run.hp + ' / 3'; coinsLabel.textContent = 'COIN ' + count + ' / ' + COINS.length;
    progress.textContent = 'GOAL ' + Math.round(Math.max(0, Math.min(1, run.x / RULES.goal)) * 100) + '%';
    hint.textContent = run.x < 7 ? '右へ進もう。穴はジャンプで越えよう！'
      : run.x < 12 ? '黄色い旗の間に穴。走りながらジャンプ！'
      : run.x < 19 && run.enemyAlive ? '剣を振るか、敵の上をジャンプで越えよう。'
      : run.x < 23 ? '段差をジャンプで越えて、ゴールへ。' : '緑のゲートがゴール！';
    if (run.status !== 'playing' && result.hidden) {
      clearInput();
      document.getElementById('result-label').textContent = run.status === 'clear' ? 'GRASSLAND / COMPLETE' : 'GRASSLAND / TRY AGAIN';
      document.getElementById('result-title').textContent = run.status === 'clear' ? '草原クリア！' : 'もう一回挑戦！';
      document.getElementById('result-text').textContent = run.status === 'clear'
        ? 'コイン ' + count + ' / ' + COINS.length + '\n' + (run.enemyAlive ? '敵はジャンプで突破。' : '剣で敵を撃破。') + '\n本編の記録やコインは変わりません。'
        : (run.reason === 'pit' ? '穴に落ちた！ 旗の少し手前でジャンプ。' : '敵にぶつかった！ 剣かジャンプを試そう。') + '\n本編の記録はそのままです。';
      result.hidden = false;
      document.getElementById('again').focus({ preventScroll: true });
    }
  }
  function paint() {
    const span = Math.max(9.5, camera.aspect * 8);
    const distance = span / (2 * Math.tan(camera.fov * Math.PI / 360) * camera.aspect);
    const targetX = Math.max(2.2, Math.min(27, run.x + 2.2));
    look.set(targetX, 1.15, 0);
    camera.position.set(targetX, 1.15 + distance * 0.11, distance); camera.lookAt(look);
    enemy.visible = run.enemyAlive; enemy.position.set(run.enemyX, 0, 0);
    enemy.rotation.z = Math.sin(run.time * 6) * 0.035;
    coinMeshes.forEach((mesh, i) => { mesh.visible = !run.coins[i]; mesh.rotation.y = run.time * 2; });
    renderer.render(scene, camera);
    snapshot = { ready: !stopped, ...run, lowQuality, fps, calls: renderer.info.render.calls, triangles: renderer.info.render.triangles };
  }
  function frame(time) {
    if (stopped || document.hidden) { last = 0; return; }
    const elapsed = last ? (time - last) / 1000 : 1 / 60; last = time;
    accumulator += Math.min(0.1, elapsed);
    while (accumulator >= RULES.step) {
      const move = (held('right') || keys.has('KeyD') || keys.has('ArrowRight') ? 1 : 0) - (held('left') || keys.has('KeyA') || keys.has('ArrowLeft') ? 1 : 0);
      advance(run, { move, jump: pending.jump, attack: pending.attack });
      pending.jump = false; pending.attack = false;
      if (run.status === 'playing') phase += RULES.step * 11 * Math.min(1, Math.abs(run.vx) / RULES.speed);
      pose(); swordHit(); accumulator -= RULES.step;
    }
    updateHud(); paint(); sampleFrames++; sampleTime += elapsed;
    if (sampleTime >= 0.5) {
      fps = Math.round(sampleFrames / sampleTime);
      document.getElementById('stats').textContent = fps + ' fps / ' + renderer.info.render.calls + ' draws';
      sampleTime = 0; sampleFrames = 0;
    }
  }
  function safeFrame(time) { try { frame(time); } catch (error) { fail(error); } }
  window.addEventListener('pagehide', () => { clearInput(); renderer.setAnimationLoop(null); });
  window.addEventListener('pageshow', () => { if (!stopped) { last = 0; accumulator = 0; renderer.setAnimationLoop(safeFrame); } });
  pose(); updateHud(); paint(); cover.hidden = true;
  renderer.setAnimationLoop(safeFrame);
}
