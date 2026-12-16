// core.js: toon colour + ink-line renderer, overlay canvas, camera and maths helpers.
// Everything drawn is a pure function of t (renderOut(t) in main.js).
THREE.ColorManagement.enabled = false;
const OUT_W = 1080, OUT_H = 1920;
const SS = window.SS || 1.5;                       // supersample factor
const RW = Math.round(OUT_W * SS), RH = Math.round(OUT_H * SS);
const INK = new THREE.Color(0x2a2530);

const glCanvas = document.createElement('canvas');
glCanvas.width = RW; glCanvas.height = RH;
const renderer = new THREE.WebGLRenderer({ canvas: glCanvas, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(1); renderer.setSize(RW, RH, false);
renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
renderer.setClearColor(0xcfe3d6, 1);

const outCanvas = document.getElementById('out');
outCanvas.width = OUT_W; outCanvas.height = OUT_H;
const ctx = outCanvas.getContext('2d');
ctx.imageSmoothingQuality = 'high';

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(40, OUT_W / OUT_H, 0.3, 200);

function mkRT() {
  const rt = new THREE.WebGLRenderTarget(RW, RH, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
  rt.depthTexture = new THREE.DepthTexture(RW, RH); rt.depthTexture.type = THREE.UnsignedIntType;
  return rt;
}
const colorRT = mkRT(), idRT = mkRT();

// ---------- materials ----------
const toonVS = `
varying vec3 vN;
void main(){
  vN = normalize(transpose(inverse(mat3(modelMatrix))) * normal);
  gl_Position = projectionMatrix * viewMatrix * modelMatrix * vec4(position,1.0);
}`;
const toonFS = `
uniform vec3 col; uniform float opacity; uniform vec3 wash; uniform float washAmt;
varying vec3 vN;
void main(){
  vec3 n = normalize(vN);
  if(!gl_FrontFacing) n = -n;
  float t;
  if(n.y > 0.55) t = 1.0;
  else if(n.y < -0.6) t = 0.6;
  else if(dot(n, normalize(vec3(0.55,0.0,0.85))) > 0.0) t = 0.86;
  else t = 0.72;
  vec3 c = col * t;
  gl_FragColor = vec4(c, opacity);
}`;
const matCache = {};
function toon(hex, opts = {}) {
  const key = hex + JSON.stringify(opts);
  if (!opts.unique && matCache[key]) return matCache[key];
  const m = new THREE.ShaderMaterial({
    uniforms: { col: { value: new THREE.Color(hex) }, opacity: { value: opts.opacity ?? 1 } },
    vertexShader: toonVS, fragmentShader: toonFS,
    transparent: !!opts.transparent, depthWrite: opts.depthWrite ?? !opts.transparent,
    side: opts.side ?? THREE.FrontSide,
  });
  m.userData.noInk = !!opts.noInk;
  if (!opts.unique) matCache[key] = m;
  return m;
}
// flat colour, no shading (decals, blobs)
function flat(hex, opacity = 1, opts = {}) {
  const m = new THREE.MeshBasicMaterial({ color: hex, transparent: opacity < 1 || !!opts.transparent, opacity, depthWrite: opacity >= 1 && !opts.transparent, side: opts.side ?? THREE.FrontSide });
  if (opts.map) { m.map = opts.map; m.transparent = true; }
  m.userData.noInk = opts.noInk ?? true;
  return m;
}
const idVS = `
varying vec3 vVN;
void main(){
  vVN = normalize(normalMatrix * normal);
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0);
}`;
const idFS = `
uniform float oid; varying vec3 vVN;
void main(){
  vec3 n = normalize(vVN); if(!gl_FrontFacing) n = -n;
  gl_FragColor = vec4(n.xy*0.5+0.5, oid/255.0, 1.0);
}`;
let nextId = 1;
function idMatFor(mesh) {
  if (!mesh.userData.idMat) {
    const id = mesh.userData.inkGroup ?? (nextId = nextId % 254 + 1);
    mesh.userData.idMat = new THREE.ShaderMaterial({
      uniforms: { oid: { value: id } }, vertexShader: idVS, fragmentShader: idFS,
      side: mesh.material.side,
    });
  }
  return mesh.userData.idMat;
}

// ---------- post: ink lines ----------
const postScene = new THREE.Scene();
const postCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
const postMat = new THREE.ShaderMaterial({
  uniforms: {
    tCol: { value: colorRT.texture }, tId: { value: idRT.texture }, tDepth: { value: idRT.depthTexture },
    px: { value: new THREE.Vector2(1 / RW, 1 / RH) }, w: { value: 1.6 * SS },
    near: { value: 0.3 }, far: { value: 200 }, ink: { value: INK },
    wash: { value: new THREE.Color(1, 1, 1) }, washAmt: { value: 0 },
  },
  vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy,0.,1.); }`,
  fragmentShader: `
  uniform sampler2D tCol, tId, tDepth; uniform vec2 px; uniform float w, near, far; uniform vec3 ink, wash; uniform float washAmt;
  varying vec2 vUv;
  float lin(float d){ float z = d*2.0-1.0; return 2.0*near*far/(far+near - z*(far-near)); }
  void main(){
    vec4 c = texture2D(tCol, vUv);
    vec4 a = texture2D(tId, vUv); float da = lin(texture2D(tDepth, vUv).x);
    float e = 0.0;
    for(int i=0;i<4;i++){
      vec2 o = (i==0? vec2(w,0.) : i==1? vec2(-w,0.) : i==2? vec2(0.,w) : vec2(0.,-w)) * px;
      vec4 b = texture2D(tId, vUv+o); float db = lin(texture2D(tDepth, vUv+o).x);
      bool bgA = a.a < 0.5, bgB = b.a < 0.5;
      if(bgA != bgB) { e = 1.0; continue; }
      if(bgA) continue;
      if(abs(a.b-b.b) > 0.002) e = 1.0;
      vec3 na = vec3(a.xy*2.0-1.0, 0.); na.z = sqrt(max(0.,1.-dot(na.xy,na.xy)));
      vec3 nb = vec3(b.xy*2.0-1.0, 0.); nb.z = sqrt(max(0.,1.-dot(nb.xy,nb.xy)));
      if(dot(na,nb) < 0.55) e = max(e, 1.0);
      if(db - da > 0.06*da) e = 1.0;
    }
    vec3 col = mix(c.rgb, ink, e*0.92);
    col = mix(col, col*wash, washAmt);
    gl_FragColor = vec4(col, 1.0);
  }`,
  depthTest: false, depthWrite: false,
});
postScene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), postMat));

const _meshes = [];
function renderScene() {
  renderer.setRenderTarget(colorRT); renderer.setClearColor(0xcfe3d6, 1); renderer.clear();
  renderer.render(scene, camera);
  // id pass: swap materials, hide no-ink things
  _meshes.length = 0;
  scene.traverseVisible(o => { if (o.isMesh) _meshes.push(o); });
  const saved = [];
  for (const m of _meshes) {
    saved.push(m.material, m.visible);
    if (m.material.userData.noInk) m.visible = false;
    else m.material = idMatFor(m);
  }
  renderer.setRenderTarget(idRT); renderer.setClearColor(0x000000, 0); renderer.clear();
  renderer.render(scene, camera);
  for (let i = 0; i < _meshes.length; i++) { _meshes[i].material = saved[2 * i]; _meshes[i].visible = saved[2 * i + 1]; }
  postMat.uniforms.near.value = camera.near; postMat.uniforms.far.value = camera.far;
  renderer.setRenderTarget(null);
  renderer.render(postScene, postCam);
  ctx.drawImage(glCanvas, 0, 0, OUT_W, OUT_H);
}

// ---------- maths ----------
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, u) => a + (b - a) * u;
const ease = u => (u = clamp(u), u * u * (3 - 2 * u));
const easeIO = u => (u = clamp(u), u < .5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2);
const easeOut = u => 1 - Math.pow(1 - clamp(u), 3);
const prog = (t, a, b) => clamp((t - a) / (b - a));
// pop with overshoot: 0 -> 1.12 -> 1
function popS(t, t0, dur = 0.38) {
  const u = (t - t0) / dur; if (u <= 0) return 0; if (u >= 1) return 1;
  return 1 + Math.sin(u * Math.PI * 1.25) * (1 - u) * 0.55 - (1 - u) * (1 - u) * (1 - u) * 1.0;
}
function hash(n) { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }
const V = (x, y, z) => new THREE.Vector3(x, y, z);
function vlerp(a, b, u) { return V(lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u)); }

// project a world point to output pixels
const _pv = new THREE.Vector3();
function toScreen(p) {
  _pv.copy(p).project(camera);
  return { x: (_pv.x * 0.5 + 0.5) * OUT_W, y: (-_pv.y * 0.5 + 0.5) * OUT_H, behind: _pv.z > 1 };
}

// geometry helpers
function box(w, h, d, mat, x = 0, y = 0, z = 0, parent) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); m.position.set(x, y, z); (parent || scene).add(m); return m;
}
function cylY(r1, r2, h, mat, x = 0, y = 0, z = 0, parent, seg = 24) {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(r1, r2, h, seg), mat); m.position.set(x, y, z); (parent || scene).add(m); return m;
}
function sph(r, mat, x = 0, y = 0, z = 0, parent, seg = 20) {
  const m = new THREE.Mesh(new THREE.SphereGeometry(r, seg, Math.round(seg * 0.7)), mat); m.position.set(x, y, z); (parent || scene).add(m); return m;
}
function lathe(pts, mat, parent, seg = 32) {
  const m = new THREE.Mesh(new THREE.LatheGeometry(pts.map(p => new THREE.Vector2(p[0], p[1])), seg), mat); (parent || scene).add(m); return m;
}
// tube between two points
function rod(a, b, r, mat, parent, seg = 10) {
  const d = new THREE.Vector3().subVectors(b, a), L = d.length();
  const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, 1, seg), mat);
  setRod(m, a, b); (parent || scene).add(m); return m;
}
const _up = new THREE.Vector3(0, 1, 0);
function setRod(m, a, b) {
  const d = new THREE.Vector3().subVectors(b, a), L = Math.max(1e-4, d.length());
  m.position.copy(a).addScaledVector(d, 0.5); m.scale.set(1, L, 1);
  m.quaternion.setFromUnitVectors(_up, d.multiplyScalar(1 / L));
}
// soft dark blob shadow
const blobTex = (() => {
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d');
  const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(40,30,40,0.38)'); gr.addColorStop(0.55, 'rgba(40,30,40,0.22)'); gr.addColorStop(1, 'rgba(40,30,40,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128); const t = new THREE.CanvasTexture(c); return t;
})();
function blob(w, d, x, y, z, parent) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), flat(0xffffff, 1, { map: blobTex }));
  m.rotation.x = -Math.PI / 2; m.position.set(x, y, z); m.renderOrder = 1; (parent || scene).add(m); return m;
}

// camera from a shot description
function setCam(p, l, fov = 40, shake = 0, t = 0) {
  camera.position.set(p[0], p[1], p[2]);
  if (shake > 0) camera.position.add(V(Math.sin(t * 91) * shake, Math.cos(t * 77) * shake, 0));
  camera.fov = fov; camera.updateProjectionMatrix();
  camera.lookAt(l[0], l[1], l[2]);
  camera.updateMatrixWorld();
}
