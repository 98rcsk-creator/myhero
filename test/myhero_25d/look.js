import * as THREE from '../myhero_3d/vendor/three.module.js';
import { GLTFLoader } from '../myhero_3d/vendor/GLTFLoader.js';
import { sampleMotion } from './motion.js?v=1';
export async function start() {
const canvas = document.getElementById('model'), stage = document.getElementById('model-stage');
const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
const scene = new THREE.Scene(), camera = new THREE.OrthographicCamera(-1, 1, 1, -1, .1, 20);
renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.12;
camera.position.set(0, 1.07, 4); camera.lookAt(0, 1.07, 0);
scene.add(new THREE.HemisphereLight(0xffffff, 0xd9bfa7, 2.3));
const key = new THREE.DirectionalLight(0xffedda, 2.5); key.position.set(-3, 4, 5); scene.add(key);
const fill=new THREE.DirectionalLight(0xe9f2ff,1.1);fill.position.set(4,2,3);scene.add(fill);
const rim=new THREE.DirectionalLight(0xffd7a5,1.2);rim.position.set(-2,4,-3);scene.add(rim);
const gltf = await new GLTFLoader().loadAsync('myhero_25d/rubert_sculpt_v3.glb?v=5a');
const head = gltf.scene.getObjectByName('HeroRoot');scene.add(gltf.scene);
head.getObjectByName('Sword').visible=false;
const joints={};
for(const name of ['Arm_L','Arm_R','Elbow_L','Elbow_R','Leg_L','Leg_R','Knee_L','Knee_R','Foot_L','Foot_R','UpperBody']){const node=head.getObjectByName(name);joints[name]={node,base:node.quaternion.clone()};}
const axis=new THREE.Vector3(1,0,0),rotation=new THREE.Quaternion();
let running=false,last=0,phase=0;
let closeup=false, portrait=false;
const reference=document.querySelector('.stage img'),caption=document.querySelector('.panel figcaption');
function render() { for(const child of head.children)child.visible=!closeup||child.name==='Head';renderer.setSize(stage.clientWidth, stage.clientHeight, false); const aspect=stage.clientWidth/stage.clientHeight,half=closeup ? .78 : 1.23,center=closeup?1.50:1.06;camera.position.y=center;camera.lookAt(0,center,0);camera.top=portrait?half:half*Math.max(1,1/aspect);camera.bottom=-camera.top;camera.left=-camera.top*aspect;camera.right=-camera.left;camera.updateProjectionMatrix();renderer.render(scene,camera); }
const status = document.getElementById('status');
status.textContent = '左右にドラッグして回転できます。';
function stopPreview(){running=false;renderer.setAnimationLoop(null);head.position.y=0;for(const p of Object.values(joints))p.node.quaternion.copy(p.base);document.getElementById('run').textContent='走行プレビュー';}
for (const [id, angle] of [['front', 0], ['angle', .55], ['side', Math.PI/2], ['back', Math.PI]]) document.getElementById(id).addEventListener('click', () => { stopPreview();closeup=false;portrait=id==='back';head.rotation.y=angle;reference.src=id==='back'?'../docs/assets_src/rubert_v3/references/back.jpg':'../docs/assets_src/rubert_v3/references/front.jpg';caption.textContent=id==='back'?'背面資料（服の色は正面を基準）':'ユーザー提供の正面資料';render(); });
document.getElementById('face').addEventListener('click',()=>{stopPreview();closeup=true;portrait=false;head.rotation.y=0;reference.src='../docs/assets_src/rubert_v3/references/head.jpg';caption.textContent='ユーザー提供の顔資料';render();});
document.getElementById('run').addEventListener('click',()=>{
  if(running){stopPreview();render();return;}
  running=true;last=0;phase=0;closeup=false;portrait=false;head.rotation.y=.55;
  reference.src='../docs/assets_src/rubert_v3/references/run.jpg';caption.textContent='走行資料（全方向のポーズ集）';document.getElementById('run').textContent='停止';
  renderer.setAnimationLoop(time=>{const dt=last?Math.min(.1,(time-last)/1000):0;last=time;phase+=dt*4.4/1.2*Math.PI*2;const m=sampleMotion({vx:4.4,grounded:true,vy:0,attackTime:0},phase,1);head.position.y=m.bob;const a={Arm_L:m.leftArm,Arm_R:m.rightArm,Elbow_L:.20,Elbow_R:.20,Leg_L:m.legs.L.hip,Leg_R:m.legs.R.hip,Knee_L:m.legs.L.knee,Knee_R:m.legs.R.knee,Foot_L:m.legs.L.foot,Foot_R:m.legs.R.foot,UpperBody:m.lean};for(const [name,angle] of Object.entries(a))joints[name].node.quaternion.copy(joints[name].base).multiply(rotation.setFromAxisAngle(axis,angle));render();});
});
let pointer = null, lastX = 0;
canvas.addEventListener('pointerdown', e => { pointer = e.pointerId; lastX = e.clientX; canvas.setPointerCapture(pointer); });
canvas.addEventListener('pointermove', e => { if (e.pointerId !== pointer) return; head.rotation.y += (e.clientX-lastX)*.012; lastX=e.clientX; render(); });
for (const event of ['pointerup','pointercancel','lostpointercapture']) canvas.addEventListener(event, () => { pointer=null; });
canvas.addEventListener('webglcontextlost', e => { e.preventDefault();stopPreview();status.textContent='3Dの表示が停止しました。読み込み直してください。'; });
window.addEventListener('pagehide',stopPreview);
window.addEventListener('resize',render); render();
document.body.dataset.ready = '1';
}
