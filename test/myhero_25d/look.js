import * as THREE from '../myhero_3d/vendor/three.module.js';
import { GLTFLoader } from '../myhero_3d/vendor/GLTFLoader.js';
export async function start() {
const canvas = document.getElementById('model'), stage = document.getElementById('model-stage');
const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
const scene = new THREE.Scene(), camera = new THREE.OrthographicCamera(-1, 1, 1, -1, .1, 20);
camera.position.set(0, 0, 3.2); camera.lookAt(0, 0, 0);
scene.add(new THREE.HemisphereLight(0xffffff, 0x66573e, 2.3));
const key = new THREE.DirectionalLight(0xffedda, 2.5); key.position.set(-3, 4, 5); scene.add(key);
const gltf = await new GLTFLoader().loadAsync('myhero_25d/rubert_quality_v2.glb');
const head = gltf.scene.getObjectByName('Head');
head.removeFromParent(); head.position.set(0, 0, 0); scene.add(head);
head.traverse(node => {
  if (node.isMesh && node.material.name === 'OriginalHeadArtwork') node.material = new THREE.MeshBasicMaterial({ map: node.material.map, alphaTest: .35, side: THREE.DoubleSide });
});
function render() { renderer.setSize(stage.clientWidth, stage.clientHeight, false); const aspect=stage.clientWidth/stage.clientHeight; camera.left=-.7*Math.max(1,aspect); camera.right=-camera.left; camera.top=.7*Math.max(1,1/aspect); camera.bottom=-camera.top; camera.updateProjectionMatrix(); renderer.render(scene, camera); }
const status = document.getElementById('status');
status.textContent = '左右にドラッグして回転できます。';
for (const [id, angle] of [['front', 0], ['angle', .55], ['side', 1.3]]) document.getElementById(id).addEventListener('click', () => { head.rotation.y = angle; render(); });
let pointer = null, lastX = 0;
canvas.addEventListener('pointerdown', e => { pointer = e.pointerId; lastX = e.clientX; canvas.setPointerCapture(pointer); });
canvas.addEventListener('pointermove', e => { if (e.pointerId !== pointer) return; head.rotation.y += (e.clientX-lastX)*.012; lastX=e.clientX; render(); });
for (const event of ['pointerup','pointercancel','lostpointercapture']) canvas.addEventListener(event, () => { pointer=null; });
canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); status.textContent='3Dの表示が停止しました。読み込み直してください。'; });
window.addEventListener('resize',render); render();
document.body.dataset.ready = '1';
}
