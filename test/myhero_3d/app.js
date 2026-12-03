import * as THREE from './vendor/three.module.js';
import { GLTFLoader } from './vendor/GLTFLoader.js';

let diagnostics = { ready: false };
export function readState() { return JSON.parse(JSON.stringify(diagnostics)); }

export async function start() {
  const canvas = document.getElementById('world');
  const context = canvas.getContext('webgl2', { alpha: true, antialias: false, powerPreference: 'low-power' });
  if (!context) throw new Error('WebGL2 is unavailable');
  const renderer = new THREE.WebGLRenderer({ canvas, context, alpha: true, antialias: false });
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.15;
  const scene = new THREE.Scene();
  scene.fog = new THREE.Fog(0xc1e3dc, 26, 65);
  const camera = new THREE.PerspectiveCamera(52, 1, 0.1, 100);
  scene.add(new THREE.HemisphereLight(0xe1f5ff, 0x456d48, 2.5));
  const sunlight = new THREE.DirectionalLight(0xfff0cf, 2.6);
  sunlight.position.set(-8, 14, 8);
  scene.add(sunlight);

  const cube = new THREE.BoxGeometry(1, 1, 1);
  const materials = new Map();
  const colliders = [];
  function mat(color) {
    if (!materials.has(color)) materials.set(color, new THREE.MeshLambertMaterial({ color }));
    return materials.get(color);
  }
  function block(x, y, z, w, h, d, color, solid = false) {
    const mesh = new THREE.Mesh(cube, mat(color));
    mesh.position.set(x, y, z); mesh.scale.set(w, h, d); scene.add(mesh);
    if (solid) colliders.push({ x0: x-w/2, x1: x+w/2, z0: z-d/2, z1: z+d/2, y0: y-h/2, y1: y+h/2 });
    return mesh;
  }
  function instances(color, entries) {
    const mesh = new THREE.InstancedMesh(cube, mat(color), entries.length);
    const dummy = new THREE.Object3D();
    entries.forEach((v, i) => { dummy.position.set(v[0], v[1], v[2]); dummy.scale.set(v[3], v[4], v[5]); dummy.rotation.set(0, v[6] || 0, 0); dummy.updateMatrix(); mesh.setMatrixAt(i, dummy.matrix); });
    mesh.computeBoundingSphere(); scene.add(mesh);
  }

  block(0, -1.15, 0, 100, 0.15, 100, 0x6ebdd0);
  block(0, -0.68, 0, 35.8, 1.05, 31.8, 0x9a8768);
  block(0, -0.15, 0, 36, 0.3, 32, 0x91ba72);
  block(0, 0.014, 0, 4.4, 0.028, 25, 0xe5d5ac);
  const pavers = [];
  for (let z=-11; z<=11; z+=1.15) for (let x=-1.7; x<=1.8; x+=1.13) pavers.push([x, 0.035, z, 1.06, 0.04, 1.06]);
  instances(0xf3e5c4, pavers);

  const trunks=[], leaves=[], lightLeaves=[], rocks=[];
  for (const [x,z] of [[-4.8,-9],[-12,-3],[-9,6],[-9,11],[4.8,-9],[12,-3],[10,6],[9,11]]) {
    trunks.push([x,1.1,z,0.46,2.2,0.46]);
    leaves.push([x,2.5,z,2.4,1.65,2.25]);
    lightLeaves.push([x-0.15,3.25,z+0.15,1.6,0.65,1.65]);
    colliders.push({x0:x-1.2,x1:x+1.2,z0:z-1.2,z1:z+1.2,y0:0,y1:3.6});
  }
  instances(0x876448,trunks); instances(0x45966a,leaves); instances(0x75b876,lightLeaves);
  for (const [x,z] of [[-6,9],[7,9],[-7,-8],[9,-10]]) {rocks.push([x,0.23,z,1.05,0.46,0.75,0.4]);colliders.push({x0:x-0.6,x1:x+0.6,z0:z-0.5,z1:z+0.5,y0:0,y1:0.46});}
  instances(0xb0b6a0,rocks);
  const fences=[];
  for (let x=-17;x<=17;x+=2) for (const z of [-15,15]) fences.push([x,0.55,z,0.14,1.1,0.14],[x,0.76,z,1.9,0.12,0.12],[x,0.34,z,1.9,0.12,0.12]);
  for (let z=-13;z<=13;z+=2) for (const x of [-17,17]) fences.push([x,0.55,z,0.14,1.1,0.14],[x,0.76,z,0.12,0.12,1.9],[x,0.34,z,0.12,0.12,1.9]);
  instances(0xe4dcba,fences);
  for (let i=0;i<3;i++) block(6, (i+1)*0.175, -3-i*2.25, 2.8, (i+1)*0.35, 1.9, [0xd6b56c,0xc89d53,0xb68948][i], true);
  block(-2,1.65,-11.8,0.65,3.3,0.65,0xf4d584,true);
  block(2,1.65,-11.8,0.65,3.3,0.65,0xf4d584,true);
  block(0,3.15,-11.8,4.6,0.6,0.75,0xe4b454,true);
  block(0,3.7,-11.8,2.4,0.5,0.55,0x227e77);
  block(-7,0.25,2.6,3,0.5,0.85,0xb48a5d,true);
  block(-7,0.73,3,3,0.65,0.18,0xe1c28b,true);

  const dummy = new THREE.Group(); dummy.position.set(0,0,0.8); scene.add(dummy);
  const targetMat = new THREE.MeshLambertMaterial({ color:0xbd8050 });
  function targetBox(x,y,z,w,h,d) { const m=new THREE.Mesh(cube,targetMat); m.position.set(x,y,z);m.scale.set(w,h,d);dummy.add(m); }
  targetBox(0,0.65,0,0.26,1.3,0.26); targetBox(0,1.26,0,0.77,0.62,0.36); targetBox(0,1.78,0,0.42,0.42,0.38);targetBox(0,1.24,0,1.35,0.19,0.19);
  colliders.push({x0:-0.45,x1:0.45,z0:0.5,z1:1.1,y0:0,y1:2});
  const cloud=[];
  for (const [x,y,z] of [[-16,12,-19],[13,11,-21],[-23,10,7]]) cloud.push([x,y,z,7,1.1,2.7],[x-1,y+0.7,z,3.5,0.6,2.1]);
  instances(0xf5fcf6,cloud);

  const avatar = new THREE.Group(); avatar.position.set(0,0,5); scene.add(avatar);
  const gltf = await new GLTFLoader().loadAsync('myhero_3d/hero_block_v1.glb');
  const visual = gltf.scene; avatar.add(visual);
  const pivots = {};
  for (const name of ['Arm_L','Arm_R','Leg_L','Leg_R']) {
    const node=visual.getObjectByName(name);
    if (!node) throw new Error('Missing Blender pivot '+name);
    pivots[name]={node,base:node.quaternion.clone()};
  }
  let meshCount=0;
  visual.traverse(n=>{if(n.isMesh)meshCount++;});
  const shadow=new THREE.Mesh(new THREE.CircleGeometry(0.55,16),new THREE.MeshBasicMaterial({color:0x23483a,opacity:0.16,transparent:true,depthWrite:false}));
  shadow.rotation.x=-Math.PI/2; scene.add(shadow);

  const player={x:0,y:0,z:5,vx:0,vz:0,vy:0,grounded:true,heading:Math.PI};
  const held=new Set(), stick={x:0,y:0,pointer:null}, orbit={pointer:null,x:0,y:0};
  const stickEl=document.getElementById('stick'), thumb=document.getElementById('thumb');
  let yaw=0, elevation=0.62, phase=0, attackTime=0, hitChecked=false, flash=0, jumpCount=0, attackCount=0, hitCount=0;
  let lowQuality=false, stopped=false, last=0, accumulator=0, sampleTime=0, sampleFrames=0;
  const xAxis=new THREE.Vector3(1,0,0), jointRotation=new THREE.Quaternion();
  const desiredCamera=new THREE.Vector3(), cameraTarget=new THREE.Vector3();
  camera.position.set(0,4.5,12.5); camera.lookAt(0,1,5);
  function resize() {
    const w=window.innerWidth,h=window.innerHeight;
    renderer.setPixelRatio(lowQuality?0.85:Math.min(window.devicePixelRatio||1,1.25));
    renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix();
  }
  resize();window.addEventListener('resize',resize);
  if(window.visualViewport)window.visualViewport.addEventListener('resize',resize);
  function stopStick() {stick.pointer=null;stick.x=0;stick.y=0;thumb.style.transform='';}
  function clearInput() {held.clear();stopStick();orbit.pointer=null;}
  function moveStick(e) {
    const r=stickEl.getBoundingClientRect(),radius=r.width*0.32;
    let x=(e.clientX-r.left-r.width/2)/radius,y=(e.clientY-r.top-r.height/2)/radius;
    const len=Math.hypot(x,y);if(len>1){x/=len;y/=len;}
    stick.x=Math.abs(x)<0.08?0:x;stick.y=Math.abs(y)<0.08?0:y;
    thumb.style.transform=`translate(${x*radius}px,${y*radius}px)`;
  }
  stickEl.addEventListener('pointerdown',e=>{if(stick.pointer!==null)return;stick.pointer=e.pointerId;stickEl.setPointerCapture(e.pointerId);moveStick(e);});
  stickEl.addEventListener('pointermove',e=>{if(e.pointerId===stick.pointer)moveStick(e);});
  for(const event of ['pointerup','pointercancel','lostpointercapture'])stickEl.addEventListener(event,e=>{if(e.pointerId===stick.pointer)stopStick();});
  function jump() {if(!player.grounded || stopped)return;player.vy=5.8;player.grounded=false;jumpCount++;}
  function attack() {if(attackTime>0 || stopped)return;attackTime=0.44;hitChecked=false;attackCount++;}
  for(const [id,fn]of [['jump',jump],['attack',attack]])document.getElementById(id).addEventListener('pointerdown',e=>{e.preventDefault();fn();});
  document.addEventListener('keydown',e=>{
    if(e.ctrlKey||e.metaKey||e.altKey||e.isComposing)return;
    if(!['KeyW','KeyA','KeyS','KeyD','ArrowUp','ArrowDown','ArrowLeft','ArrowRight','Space','KeyZ','KeyX'].includes(e.code))return;
    e.preventDefault();held.add(e.code);if(!e.repeat){if(e.code==='Space')jump();if(e.code==='KeyZ'||e.code==='KeyX')attack();}
  });
  document.addEventListener('keyup',e=>held.delete(e.code));window.addEventListener('blur',clearInput);
  document.addEventListener('visibilitychange',()=>{clearInput();last=0;accumulator=0;});
  canvas.addEventListener('pointerdown',e=>{if(orbit.pointer!==null)return;orbit.pointer=e.pointerId;orbit.x=e.clientX;orbit.y=e.clientY;canvas.setPointerCapture(e.pointerId);});
  canvas.addEventListener('pointermove',e=>{if(e.pointerId!==orbit.pointer)return;yaw-=(e.clientX-orbit.x)*0.007;elevation=THREE.MathUtils.clamp(elevation+(e.clientY-orbit.y)*0.003,0.25,0.95);orbit.x=e.clientX;orbit.y=e.clientY;});
  for(const event of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(event,e=>{if(e.pointerId===orbit.pointer)orbit.pointer=null;});
  document.getElementById('quality').addEventListener('click',()=>{lowQuality=!lowQuality;document.getElementById('quality').textContent=lowQuality?'画質：軽量':'画質：標準';resize();});
  document.getElementById('reset').addEventListener('click',()=>{
    clearInput();Object.assign(player,{x:0,y:0,z:5,vx:0,vz:0,vy:0,grounded:true,heading:Math.PI});yaw=0;elevation=0.62;attackTime=0;camera.position.set(0,4.5,12.5);
  });
  function overlaps(c,x,z,r=0.28) {return x>c.x0-r && x<c.x1+r && z>c.z0-r && z<c.z1+r;}
  function blocked(x,z) {return colliders.some(c=>overlaps(c,x,z) && player.y<c.y1-0.06 && player.y+2.15>c.y0+0.05);}
  function physics(dt) {
    let ix=stick.x+(held.has('KeyD')||held.has('ArrowRight')?1:0)-(held.has('KeyA')||held.has('ArrowLeft')?1:0);
    let iz=-stick.y+(held.has('KeyW')||held.has('ArrowUp')?1:0)-(held.has('KeyS')||held.has('ArrowDown')?1:0);
    const len=Math.max(1,Math.hypot(ix,iz));ix/=len;iz/=len;
    const dx=Math.cos(yaw)*ix-Math.sin(yaw)*iz,dz=-Math.sin(yaw)*ix-Math.cos(yaw)*iz;
    const blend=1-Math.exp(-14*dt);player.vx+=(dx*4-player.vx)*blend;player.vz+=(dz*4-player.vz)*blend;
    let nx=THREE.MathUtils.clamp(player.x+player.vx*dt,-16.5,16.5);
    if(!blocked(nx,player.z))player.x=nx;
    let nz=THREE.MathUtils.clamp(player.z+player.vz*dt,-14.5,14.5);
    if(!blocked(player.x,nz))player.z=nz;
    if(Math.hypot(dx,dz)>0.05){const target=Math.atan2(dx,dz),diff=Math.atan2(Math.sin(target-player.heading),Math.cos(target-player.heading));player.heading+=diff*Math.min(1,dt*15);}
    const before=player.y;player.vy-=18*dt;let next=player.y+player.vy*dt,surface=0;
    if(player.vy>0)for(const c of colliders)if(overlaps(c,player.x,player.z,0.25) && before+2.15<=c.y0+0.01 && next+2.15>=c.y0){next=c.y0-2.15;player.vy=0;}
    for(const c of colliders)if(overlaps(c,player.x,player.z,0.19) && before>=c.y1-0.08)surface=Math.max(surface,c.y1);
    if(player.vy<=0 && next<=surface){next=surface;player.vy=0;player.grounded=true;}else player.grounded=false;
    player.y=next;
    if(attackTime>0){
      attackTime=Math.max(0,attackTime-dt);
      if(!hitChecked && attackTime<0.17){
        hitChecked=true;const tx=dummy.position.x-player.x,tz=dummy.position.z-player.z,distance=Math.hypot(tx,tz);
        if(distance<1.65 && player.y<1.5 && (tx*Math.sin(player.heading)+tz*Math.cos(player.heading))/Math.max(distance,0.01)>0.45){flash=0.25;hitCount++;document.getElementById('hint').textContent='いい一撃！ 次はジャンプも試してみよう';}
      }
    }
    flash=Math.max(0,flash-dt);
  }
  function pose(dt) {
    const moving=Math.min(1,Math.hypot(player.vx,player.vz)/4);phase+=dt*11*moving;
    avatar.position.set(player.x,player.y,player.z);avatar.rotation.y=player.heading;
    visual.position.y=player.grounded?Math.abs(Math.sin(phase))*0.025*moving:0;
    const progress=1-attackTime/0.44;
    const swing=attackTime<=0?0:progress<0.22?-Math.sin(progress/0.22*Math.PI/2)*1.5:progress<0.78?-1.5+(progress-0.22)/0.56*2.35:0.85*(1-(progress-0.78)/0.22);
    const angles={Leg_L:Math.sin(phase)*0.57*moving,Leg_R:-Math.sin(phase)*0.57*moving,Arm_L:-Math.sin(phase)*0.48*moving+(player.grounded?0:-0.45),Arm_R:Math.sin(phase)*0.32*moving+swing};
    for(const name of Object.keys(pivots)){const p=pivots[name];p.node.quaternion.copy(p.base).multiply(jointRotation.setFromAxisAngle(xAxis,angles[name]));}
    let shadowY=0.07;
    for(const c of colliders)if(overlaps(c,player.x,player.z,0.19) && c.y1<=player.y+0.06)shadowY=Math.max(shadowY,c.y1+0.03);
    shadow.position.set(player.x,shadowY,player.z);shadow.material.opacity=Math.max(0.06,0.17-(player.y-shadowY)*0.05);
    targetMat.color.setHex(flash>0?0xffdc78:0xbd8050);dummy.rotation.z=flash>0?Math.sin(flash*60)*0.055:0;
    const distance=7.5;
    desiredCamera.set(player.x+Math.sin(yaw)*distance,player.y+2.3+elevation*3,player.z+Math.cos(yaw)*distance);
    camera.position.lerp(desiredCamera,1-Math.exp(-dt*8));cameraTarget.set(player.x,player.y+1.15,player.z);camera.lookAt(cameraTarget);
  }
  function frame(time) {
    if(stopped || document.hidden){last=0;return;}
    const elapsed=last?(time-last)/1000:1/60,dt=Math.min(0.1,elapsed);last=time;accumulator+=dt;
    while(accumulator>=1/60){physics(1/60);accumulator-=1/60;}
    pose(dt);renderer.render(scene,camera);sampleFrames++;sampleTime+=elapsed;
    if(sampleTime>=0.5){
      const fps=Math.round(sampleFrames/sampleTime);document.getElementById('stats').textContent=fps+' fps / '+renderer.info.render.calls+' draws';
      diagnostics={ready:true,x:player.x,y:player.y,z:player.z,grounded:player.grounded,yaw,jumpCount,attackCount,hitCount,lowQuality,meshes:meshCount,calls:renderer.info.render.calls,triangles:renderer.info.render.triangles,fps};sampleFrames=0;sampleTime=0;
    }
  }
  canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();stopped=true;clearInput();renderer.setAnimationLoop(null);diagnostics.ready=false;window.show3DError(new Error('WebGL context lost'));});
  window.addEventListener('pagehide',()=>{clearInput();renderer.setAnimationLoop(null);});
  window.addEventListener('pageshow',()=>{if(!stopped){last=0;renderer.setAnimationLoop(frame);}});
  pose(1/60);renderer.render(scene,camera);
  diagnostics={ready:true,x:player.x,y:player.y,z:player.z,meshes:meshCount};
  document.getElementById('cover').hidden=true;
  renderer.setAnimationLoop(frame);
}
