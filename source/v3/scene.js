// Video 3: every frame is a pure function of time. Shots are image sequences (ramp.py), transitions are real 3D (three.js).
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
const W = 1080, H = 1920, D = 2000, FPS = 30, PI = Math.PI;
const SHOTS = await (await fetch('shots.json')).json();
const C = { s1: 0, s2: 3.4, s3: 8.5, s4: 10.7, r: 13.9, s6: 16.5, s7: 20.3, end: 22.6 }, END = 27.1;
window.C = C; window.END = END;
const c01 = x => Math.max(0, Math.min(1, x)), P = (t, a, b) => c01((t - a) / (b - a)), mix = (a, b, k) => a + (b - a) * k;
const E = {
  lin: x => x, out3: x => 1 - (1 - x) ** 3, out5: x => 1 - (1 - x) ** 5, in3: x => x ** 3, in2: x => x * x,
  io3: x => x < .5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2, io5: x => x < .5 ? 16 * x ** 5 : 1 - (-2 * x + 2) ** 5 / 2,
  back: x => 1 + 2.4 * (x - 1) ** 3 + 1.4 * (x - 1) ** 2, sin: x => .5 - .5 * Math.cos(PI * x)
};
let seed = 7; const rnd = (a = 0, b = 1) => { seed = (seed * 16807) % 2147483647; return a + (b - a) * seed / 2147483647; };

// ---------- renderer
const gl = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
gl.setPixelRatio(1); gl.setSize(W, H); gl.autoClear = false; gl.toneMapping = THREE.NoToneMapping;
const out = document.getElementById('cv'), g2 = out.getContext('2d', { alpha: false, willReadFrequently: true });
const cam = new THREE.PerspectiveCamera(2 * Math.atan(H / 2 / D) * 180 / PI, W / H, 20, 12000); cam.position.z = D;
const main = new THREE.Scene(), front = new THREE.Scene();
const pm = new THREE.PMREMGenerator(gl), env = pm.fromScene(new RoomEnvironment(), .03).texture;
for (const s of [main, front]) {
  s.environment = env; s.environmentIntensity = .62;
  const k = new THREE.DirectionalLight(0xffffff, 1.25); k.position.set(800, 900, 1200); s.add(k);
  const r = new THREE.DirectionalLight(0x9fd0ff, .45); r.position.set(-1100, -500, 600); s.add(r);
}

// ---------- shot textures
const T = {};
for (const n of Object.keys(SHOTS)) {
  const s = SHOTS[n], tex = new THREE.Texture(); tex.flipY = false; tex.colorSpace = THREE.NoColorSpace; tex.anisotropy = 8;
  const small = !!s.size; tex.generateMipmaps = small; tex.minFilter = small ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter;
  T[n] = { tex, cut: C[n] ?? C.r, pre: s.pre || 0, n: Math.round((s.dur + (s.pre || 0) + (s.post || 0)) * FPS), cur: -1 };
}
const USE = { s1: [0, 4.05], s2: [3.45, 9.0], s3: [8.05, 11.25], s4: [10.2, 14.5], r: [13.45, 16.75], s6: [15.6, 20.85], s7: [19.95, 23.3], end: [22.1, 99] };
async function load(t) {
  await Promise.all(Object.keys(T).map(async n => {
    const k = T[n], u = USE[n] || USE.r; if (t < u[0] || t > u[1]) return;
    const i = Math.max(0, Math.min(k.n - 1, Math.round((t - k.cut + k.pre) * FPS))); if (i === k.cur) return;
    const b = await (await fetch(`../vid/v3/${n}/${String(i).padStart(5, '0')}.jpg`)).blob();
    const im = await createImageBitmap(b, { imageOrientation: 'flipY' }); k.tex.image?.close?.(); k.tex.image = im; k.tex.needsUpdate = true; k.cur = i;
  }));
}

// ---------- materials
const vs = `varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`;
const vmat = (tex, o = {}) => new THREE.ShaderMaterial({
  vertexShader: vs, side: o.side ?? THREE.FrontSide, transparent: !!o.round,
  uniforms: { m: { value: tex }, br: { value: 1 }, ca: { value: 0 }, zb: { value: 0 }, rd: { value: o.round || 0 }, asp: { value: H / W }, tint: { value: 0 }, wh: { value: 0 } },
  fragmentShader: `varying vec2 u;uniform sampler2D m;uniform float br,ca,zb,rd,asp,tint,wh;
  void main(){ vec2 d=u-.5; vec3 c=vec3(0.);
    if(ca+zb>0.0005){ float w=0.; for(int i=0;i<9;i++){ float k=(float(i)/8.-.5)*zb; c.r+=texture2D(m,.5+d*(1.-k-ca)).r; c.g+=texture2D(m,.5+d*(1.-k)).g; c.b+=texture2D(m,.5+d*(1.-k+ca)).b; w+=1.; } c/=w; }
    else c=texture2D(m,u).rgb;
    c=mix(c,vec3(.043,.145,.27)*(.35+c),tint); c=mix(c*br,vec3(1.),wh); float a=1.;
    if(rd>0.){ vec2 q=abs(d)*vec2(1.,asp)-vec2(.5,.5*asp)+rd; float l=length(max(q,0.))-rd; a=smoothstep(.004,-.004,l); float e=smoothstep(-.022,-.016,l); c=mix(c,vec3(1.,.82,.25)*(.6+.4*br),e); }
    gl_FragColor=vec4(c,a); }`
});
const portal = tex => new THREE.ShaderMaterial({
  uniforms: { m: { value: tex }, z: { value: 1 }, sh: { value: new THREE.Vector2() }, br: { value: 1 }, r: { value: 1 } }, vertexShader: vs,
  fragmentShader: `varying vec2 u;uniform sampler2D m;uniform float z,br,r;uniform vec2 sh;void main(){ float q=length(u-.5)*2.; if(q>r)discard; vec2 p=(gl_FragCoord.xy/vec2(1080.,1920.)-.5-sh)/z+.5; vec3 c=texture2D(m,p).rgb*br; c*=mix(1.,.35,smoothstep(.86,1.,q/r)*step(q,1.)*(2.-br)); gl_FragColor=vec4(c,1.);} `
});
const bgMat = new THREE.ShaderMaterial({
  depthWrite: false, depthTest: false, uniforms: { t: { value: 0 }, y: { value: .55 }, a: { value: 1 } }, vertexShader: `void main(){gl_Position=vec4(position.xy,1.,1.);}`,
  fragmentShader: `uniform float t,y,a;
  float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
  void main(){ vec2 p=gl_FragCoord.xy/vec2(1080.,1920.); vec2 q=(p-vec2(.5,y))*vec2(1.,1.78); float r=length(q), an=atan(q.y,q.x);
    vec3 c=mix(vec3(.09,.34,.62),vec3(.02,.075,.16),smoothstep(0.,.95,r));
    float ray=.5+.5*sin(an*14.+t*.7); ray*=.5+.5*sin(an*5.-t*.4); c+=vec3(.10,.22,.34)*ray*smoothstep(1.05,.1,r)*.55;
    for(int i=0;i<3;i++){ float s=5.+float(i)*4.; vec2 g=p*vec2(1.,1.78)*s+vec2(float(i)*3.7,-t*(.55+.3*float(i))); vec2 id=floor(g),f=fract(g)-.5; float k=h(id+float(i)*17.); vec2 o=(vec2(h(id+3.),h(id+9.))-.5)*.6; float l=length(f-o); float R=.07+.13*k; c+=vec3(.35,.62,.85)*step(.62,k)*(smoothstep(R,R-.05,l)*.10+smoothstep(.03,.0,abs(l-R))*.22); }
    c+=(h(gl_FragCoord.xy)-.5)/255.; gl_FragColor=vec4(c,a);} `
});
const full = m => { const q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m); q.frustumCulled = false; q.renderOrder = -10; return q; };
const bg = full(bgMat); main.add(bg);
const endBg = full(new THREE.ShaderMaterial({
  depthWrite: false, depthTest: false, uniforms: { m: { value: T.end.tex }, z: { value: 1.1 } }, vertexShader: `void main(){gl_Position=vec4(position.xy,1.,1.);}`,
  fragmentShader: `uniform sampler2D m;uniform float z;void main(){ vec2 p=gl_FragCoord.xy/vec2(1080.,1920.); vec2 q=(p-.5)/z+.5; vec3 c=texture2D(m,q).rgb;
    c=mix(c,vec3(dot(c,vec3(.3,.59,.11))),.25)*vec3(.62,.78,1.); float s=smoothstep(.62,.05,p.y); c=mix(c*.80,vec3(.03,.10,.20),.30+.55*s); float r=length((p-vec2(.5,.66))*vec2(1.,1.78)); c+=vec3(.10,.26,.42)*smoothstep(.75,0.,r); gl_FragColor=vec4(c,1.);} `
})); main.add(endBg);

// ---------- full-screen shots
const plane = new THREE.PlaneGeometry(W, H); const Q = {};
for (const n of ['s1', 's2', 's3', 's4', 's6', 's7']) { Q[n] = new THREE.Mesh(plane, vmat(T[n].tex, { side: THREE.DoubleSide })); main.add(Q[n]); }

// ---------- logo coin
const logo = await new THREE.TextureLoader().loadAsync('img/logo1024.png'); logo.colorSpace = THREE.SRGBColorSpace; logo.anisotropy = 16;
const stripe = (() => { const c = document.createElement('canvas'); c.width = 2048; c.height = 8; const x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, 2048, 8); x.fillStyle = '#333'; for (let i = 0; i < 2048; i += 16) x.fillRect(i, 0, 7, 8); const t = new THREE.CanvasTexture(c); t.wrapS = THREE.RepeatWrapping; return t; })();
const prof = [[.885, .062], [.905, .098], [.93, .112], [.965, .112], [.99, .098], [1, .078], [1, -.078], [.99, -.098], [.965, -.112], [.93, -.112], [.905, -.098], [.885, -.062]].map(p => new THREE.Vector2(...p));
const rimG = new THREE.LatheGeometry(prof, 120); rimG.rotateX(PI / 2);
const edgeG = new THREE.CylinderGeometry(1.004, 1.004, .15, 120, 1, true); edgeG.rotateX(PI / 2);
const gold = new THREE.MeshStandardMaterial({ color: 0xffc62e, metalness: 1, roughness: .24, envMapIntensity: 1.9, side: THREE.DoubleSide });
const goldE = new THREE.MeshStandardMaterial({ color: 0xffbd24, metalness: 1, roughness: .32, envMapIntensity: 1.8, bumpMap: stripe, bumpScale: 6 });
const faceM = new THREE.MeshPhysicalMaterial({ map: logo, roughness: .42, metalness: 0, clearcoat: .3, clearcoatRoughness: .18, envMapIntensity: .62, transparent: false });
const faceS = new THREE.MeshBasicMaterial({ map: logo, color: 0xf4f6f8 });      // small corner logo: no glare, always readable
const disc = new THREE.CircleGeometry(.893, 96);
const coinOf = (hi = true) => {
  const g = new THREE.Group(), r = new THREE.Mesh(rimG, gold), e = new THREE.Mesh(edgeG, goldE), a = new THREE.Mesh(disc, faceM), b = new THREE.Mesh(disc, faceM);
  a.position.z = .066; b.position.z = -.066; b.rotation.y = PI; g.add(r, e, a, b); g.userData = { a, b }; return g;
};
const coin = coinOf(); front.add(coin);
// back of the coin = window into s2 (transition 1); hole in the coin = window into s6 (transition 4)
const pBack = new THREE.Mesh(disc, portal(T.s2.tex)); pBack.position.z = -.068; pBack.rotation.y = PI; coin.add(pBack);
const pHole = new THREE.Mesh(new THREE.CircleGeometry(.893, 96), portal(T.s6.tex)); pHole.position.z = .07; coin.add(pHole);
const sheen = new THREE.Mesh(disc, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { k: { value: -1 } }, vertexShader: vs, fragmentShader: `varying vec2 u;uniform float k;void main(){float d=(u.x+u.y*.45)-k;float a=exp(-d*d*110.)*.24;gl_FragColor=vec4(1.,1.,1.,a);} ` })); sheen.position.z = .069; coin.add(sheen);
const shadow = (() => { const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'), g = x.createRadialGradient(128, 128, 30, 128, 128, 128); g.addColorStop(0, 'rgba(2,12,28,.85)'); g.addColorStop(.55, 'rgba(2,12,28,.45)'); g.addColorStop(1, 'rgba(2,12,28,0)'); x.fillStyle = g; x.fillRect(0, 0, 256, 256); return new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false })); })(); shadow.renderOrder = -1; front.add(shadow);
// place an object so that it measures `d` px across at screen position x,y (px from centre), whatever its depth
const place = (o, x, y, z, d) => { const k = (D - z) / D; o.position.set(x * k, y * k, z); o.scale.setScalar(d / 2 * k); };

// coin choreography: t, x, y, diameter, rx, ry, rz, ease into this key
const HOME = [-392, 690, 172], TAU = 2 * PI;
const K = [
  [-1, ...HOME, 0, 0, 0], [0, ...HOME, 0, 0, 0], [2.55, ...HOME, 0, TAU, 0, 'sin'],
  [2.78, -330, 560, 210, -.3, TAU + 1.2, .2, 'in2'], [3.22, 0, 30, 880, .10, 3 * TAU - .16, -.06, 'out3'], [3.5, 0, 0, 900, 0, 3 * TAU + .16, 0, 'sin'],
  [3.74, 0, 0, 1010, 0, 3 * TAU + PI, 0, 'io3'], [4.05, 0, 0, 3300, 0, 3 * TAU + PI, 0, 'in3'],
  [4.051, -900, 1000, 150, 0, 0, 0], [4.35, -900, 1000, 150, 0, 0, 0], [4.75, ...HOME, 0, TAU, 0, 'out3'], [8.0, ...HOME, 0, 2 * TAU, 0, 'sin'],
  [8.45, 120, -60, 620, .5, 4 * TAU - .5, .5, 'io3'], [8.95, ...HOME, 0, 5 * TAU, 0, 'io3'],
  [10.3, ...HOME, 0, 5 * TAU, 0], [10.72, 0, 0, 560, -.35, 6 * TAU + .2, -.3, 'io3'], [11.2, ...HOME, 0, 7 * TAU, 0, 'io3'],
  [13.5, ...HOME, 0, 8 * TAU, 0, 'sin'], [14.3, 0, 60, 640, .06, 10 * TAU - .35, 0, 'io3'], [15.75, 0, 60, 660, -.03, 11 * TAU + .1, 0, 'sin'],
  [16.05, 0, 20, 820, 0, 11 * TAU, 0, 'sin'], [16.45, 0, 0, 3400, 0, 11 * TAU, 0, 'in3'],
  [16.451, -900, 1000, 150, 0, 0, 0], [16.7, -900, 1000, 150, 0, 0, 0], [17.05, ...HOME, 0, TAU, 0, 'out3'], [19.55, ...HOME, 0, 2 * TAU, 0, 'sin'],
  [19.9, 330, -420, 1500, -.9, 3 * TAU + .9, .7, 'io3'], [20.07, 0, 40, 520, 0, 4 * TAU, 0, 'in2'], [20.2, 0, 40, 500, 0, 4 * TAU, 0], [20.75, ...HOME, 0, 5 * TAU, 0, 'io3'],
  [22.25, ...HOME, 0, 5 * TAU, 0], [22.95, 0, 372, 740, .05, 7 * TAU - .3, 0, 'io3'], [24.2, 0, 372, 750, 0, 7 * TAU + .28, 0, 'sin'], [25.4, 0, 372, 750, 0, 8 * TAU - .2, 0, 'io3'], [27.2, 0, 372, 750, 0, 8 * TAU + .25, 0, 'sin']
];
function pose(t) { let i = 1; while (i < K.length - 1 && t > K[i][0]) i++; const a = K[i - 1], b = K[i], k = (E[b[7]] || E.lin)(P(t, a[0], b[0])); return a.slice(1, 7).map((v, j) => mix(v, b[j + 1], k)); }

// ---------- transition 2: cube
const cube = new THREE.Group(); main.add(cube);
const cf = [T.s2, T.s3].map((s, i) => { const m = new THREE.Mesh(plane, vmat(s.tex)); if (i) { m.position.x = W / 2; m.rotation.y = PI / 2; } else m.position.z = W / 2; cube.add(m); return m; });
for (const s of [-1, 1]) { const e = new THREE.Mesh(new THREE.BoxGeometry(W + 14, 16, W + 14), gold); e.position.y = s * (H / 2 + 4); cube.add(e); }
const floaters = [...Array(12)].map((_, i) => { const c = coinOf(); c.userData.p = [rnd(-1500, 1500), rnd(-1700, 1700), rnd(-2600, -1500), rnd(110, 230), rnd(0, 6), rnd(1.5, 3.5) * (i % 2 ? 1 : -1)]; main.add(c); return c; });

// ---------- transition 3: flipping tiles
const NX = 5, NY = 9, tiles = []; const tg = new THREE.Group(); main.add(tg);
for (let i = 0; i < NX; i++) for (let j = 0; j < NY; j++) {
  const w = W / NX, h = H / NY, mk = back => { const g = new THREE.PlaneGeometry(w, h), uv = g.attributes.uv; for (let k = 0; k < 4; k++) { const u = uv.getX(k), v = uv.getY(k); uv.setXY(k, (i + (back ? 1 - u : u)) / NX, (j + v) / NY); } return g; };
  const g = new THREE.Group(), a = new THREE.Mesh(mk(0), vmat(T.s3.tex)), box = new THREE.Mesh(new THREE.BoxGeometry(w - 1, h - 1, 16), gold), gb = mk(0), b = new THREE.Mesh(gb, vmat(T.s4.tex));
  a.position.z = 9; b.position.z = -9; b.rotation.y = PI; g.add(a, box, b); g.position.set((i + .5) * w - W / 2, (j + .5) * h - H / 2, 0);
  g.userData = { d: Math.hypot((i - 2) * 1.3, j - 4) / 4.8, a, b, x: g.position.x, y: g.position.y, r: rnd(-1, 1) }; tg.add(g); tiles.push(g);
}

// ---------- jackpot coins
const burst = [...Array(24)].map((_, i) => { const c = coinOf(), a = rnd(.15, PI - .15), v = rnd(900, 1900); c.userData.v = [Math.cos(a) * v * .8, Math.sin(a) * v + 500, rnd(-300, 1000), rnd(-9, 9), rnd(-12, 12), rnd(90, 200), rnd(0, .16)]; front.add(c); return c; });

// ---------- video wall
const RN = ['r1', 'r2', 'r3', 'r4', 'r5'], cg = new THREE.PlaneGeometry(430, 764), wall = new THREE.Group(); main.add(wall);
const cards = RN.map((n, i) => { const m = new THREE.Mesh(cg, vmat(T[n].tex, { round: .06, side: THREE.DoubleSide })); m.renderOrder = 2; wall.add(m); return m; });

// ---------- transition 5: shattered glass
const shards = [], sg = new THREE.Group(); main.add(sg);
{ const RR = [0, 130, 300, 540, 880, 1500], NS = 15, cx = 0, cy = 40, pt = RR.map((r, i) => [...Array(NS)].map((_, k) => { const a = (k + (i % 2) * .5 + (i && i < 5 ? rnd(-.28, .28) : 0)) / NS * TAU, q = r * (i && i < 5 ? rnd(.82, 1.18) : 1); return [cx + Math.cos(a) * q, cy + Math.sin(a) * q]; }));
  const lm = new THREE.LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: .75 });
  for (let i = 0; i < 5; i++) for (let k = 0; k < NS; k++) for (const tri of (i ? [[pt[i][k], pt[i + 1][k], pt[i][(k + 1) % NS]], [pt[i][(k + 1) % NS], pt[i + 1][k], pt[i + 1][(k + 1) % NS]]] : [[[cx, cy], pt[1][k], pt[1][(k + 1) % NS]]])) {
    const mx = (tri[0][0] + tri[1][0] + tri[2][0]) / 3, my = (tri[0][1] + tri[1][1] + tri[2][1]) / 3, g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(tri.flatMap(p => [p[0] - mx, p[1] - my, 0]), 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(tri.flatMap(p => [p[0] / W + .5, p[1] / H + .5]), 2));
    const m = new THREE.Mesh(g, vmat(T.s6.tex, { side: THREE.DoubleSide })); m.add(new THREE.LineLoop(g, lm)); const r = Math.hypot(mx - cx, my - cy);
    m.userData = { x: mx, y: my, r, a: Math.atan2(my - cy, mx - cx), v: rnd(.7, 1.4), w: [rnd(-7, 7), rnd(-7, 7), rnd(-3, 3)], z: rnd(700, 2600) }; sg.add(m); shards.push(m);
  } }

// ---------- impacts: shake + punch + RGB split
const IMP = [[1.42, .55], [3.22, .5], [4.03, .8], [4.65, .35], [7.25, .4], [8.82, 1], [9.86, .6], [11.05, .4], [12.72, 1.1], [14.25, .5], [16.42, .8], [17.6, .35], [19.35, .4], [20.07, 1.5], [20.85, .4], [22.95, .5]];
function fx(t) { let s = 0, z = 0; for (const [a, k] of IMP) { const d = t - a; if (d >= 0 && d < .7) { const e = Math.exp(-d * 9) * k; s += e; z += e; } } return { x: Math.sin(t * 91) * s * 15, y: Math.cos(t * 77) * s * 19, r: Math.sin(t * 63) * s * .007, z: 1 + z * .07, ca: s * .010 }; }

const vis = (o, v) => { o.visible = !!v; };
function draw(t) {
  const f = fx(t), base = 1.035 * f.z; cam.position.set(0, 0, D); cam.rotation.set(0, 0, 0);
  for (const n in Q) { const q = Q[n]; vis(q, false); q.position.set(f.x, f.y, 0); q.rotation.set(0, 0, f.r); q.scale.setScalar(base); const u = q.material.uniforms; u.ca.value = f.ca; u.zb.value = 0; u.br.value = 1; u.wh.value = 0; u.tint.value = 0; }
  for (const o of [bg, endBg, cube, tg, wall, sg, pBack, pHole]) vis(o, false);
  floaters.forEach(c => vis(c, false)); burst.forEach(c => vis(c, false)); vis(coin, true); vis(shadow, true); bgMat.uniforms.t.value = t; bgMat.uniforms.y.value = .55;
  const [cx, cy, cd, rx, ry, rz] = pose(t); let inMain = false;
  coin.rotation.set(rx, ry, rz); coin.userData.a.material = coin.userData.b.material = cd < 230 ? faceS : faceM; vis(coin.userData.a, true); vis(coin.userData.b, true);
  const show = (n, z = 0) => { vis(Q[n], true); Q[n].position.z = z; return Q[n]; };

  // which shot is on screen
  if (t < 4.05) {                                            // s1 + coin portal
    const q = show('s1'), k = E.io3(P(t, 2.7, 4.05)); q.scale.multiplyScalar(1 + .22 * k); q.rotation.z += .05 * k; q.material.uniforms.br.value = 1 - .45 * E.out3(P(t, 2.75, 3.3)); q.material.uniforms.zb.value = .10 * E.in2(P(t, 2.65, 3.2)) + .12 * P(t, 3.6, 4);
    if (t > 3.45) { vis(pBack, true); vis(coin.userData.b, false); const u = pBack.material.uniforms; u.z.value = 1.035 * (1 + .30 * (1 - E.out3(P(t, 3.6, 4.3)))); u.br.value = 1; }
  } else if (t < 8.08) { const q = show('s2'); q.scale.multiplyScalar(1 + .30 * (1 - E.out3(P(t, 3.6, 4.3)))); }
  else if (t < 9.02) {                                       // cube
    const k = E.io5(P(t, 8.1, 9.0)), hump = Math.sin(PI * E.sin(P(t, 8.08, 9.02))); vis(bg, true); vis(cube, true);
    cube.rotation.set(.16 * hump, -PI / 2 * k, .10 * hump); cube.position.set(f.x, f.y, -W / 2 * 1.035 - 1050 * hump); cube.scale.setScalar(1.035);
    cf[0].material.uniforms.br.value = 1 - .55 * k; cf[1].material.uniforms.br.value = .45 + .55 * k;
    floaters.forEach(c => { const [x, y, z, d, a, w] = c.userData.p; vis(c, true); c.position.set(x - 500 * (k - .5), y, z); c.scale.setScalar(d); c.rotation.set(.3, a + t * w, .2); });
  } else if (t < 10.22) show('s3');
  else if (t < 11.22) {                                      // tiles
    vis(bg, true); vis(tg, true); tg.position.set(f.x, f.y, 0); const hump = Math.sin(PI * P(t, 10.22, 11.22)); tg.scale.setScalar(1.035); tg.position.z = -420 * hump; tg.rotation.set(-.22 * hump, .30 * hump, .04 * hump);
    for (const g of tiles) { const u = g.userData, k = E.io3(P(t, 10.24 + u.d * .36, 10.78 + u.d * .36)), h = Math.sin(PI * k); g.rotation.y = -PI * k; g.rotation.x = u.r * .5 * h; g.position.set(u.x * (1 + .10 * h), u.y * (1 + .07 * h), 260 * h * (1 + .5 * u.r)); u.a.material.uniforms.br.value = 1 - .45 * h; u.b.material.uniforms.br.value = 1 - .45 * h; }
  } else if (t < 13.5) show('s4');
  else if (t < 16.46) {                                      // wall of clips around the floating logo, then dive through the logo
    vis(bg, true); vis(wall, true); inMain = true; const inn = E.io3(P(t, 13.45, 14.25)), dive = E.in3(P(t, 15.95, 16.45)), rot = -t * .62 + 1.5 * (1 - E.out3(P(t, 13.6, 14.6)));
    cards.forEach((m, i) => { const a = rot + i / 5 * TAU, R = 830 + 1100 * (1 - inn) + 700 * dive; m.position.set(Math.sin(a) * R, 40 + Math.sin(i * 2.1 + t * 1.3) * 60 + 90 * Math.cos(a), Math.cos(a) * 640 - 980 - 1500 * (1 - inn) - 2600 * dive); m.rotation.y = Math.sin(a) * .75; m.rotation.z = .05 * Math.sin(i * 3 + t); const near = .5 + .5 * Math.cos(a); m.material.uniforms.br.value = .5 + .5 * near; });
    wall.children.forEach(m => m.scale.setScalar(.92));
    if (t < 14.45) { const q = show('s4'), k = E.io3(P(t, 13.5, 14.4)); q.position.set(-1500 * E.in2(k), 260 * k, -900 * Math.sin(PI * k) + 300 * k); q.rotation.set(0, 1.9 * k, .25 * k); q.scale.setScalar(base * mix(1, .42, k)); }
    if (t > 15.72) { vis(pHole, true); const o = E.io3(P(t, 15.74, 16.08)); pHole.material.uniforms.r.value = Math.max(.001, o * 1.01); pHole.material.uniforms.z.value = 1.035 * (1 + .35 * (1 - E.out3(P(t, 16.0, 16.8)))); }
  } else if (t < 20.07) { const q = show('s6'); q.scale.multiplyScalar(1 + .35 * (1 - E.out3(P(t, 16.0, 16.8)))); if (t > 19.6) q.material.uniforms.zb.value = .07 * P(t, 19.6, 20.07); }
  else if (t < 22.2) {                                       // glass breaks, s7 behind it
    const q = show('s7', -60); q.scale.multiplyScalar(1.03 + .16 * (1 - E.out3(P(t, 20.12, 20.9))));
    if (t < 20.72) { vis(sg, true); sg.position.set(f.x, f.y, 0); const p0 = t - 20.07, p = p0 < .1 ? p0 * .12 : .012 + (p0 - .1); q.material.uniforms.br.value = .45 + .55 * P(p0, .05, .4);
      for (const m of shards) { const u = m.userData, d = Math.max(0, p - u.r * .00009), s = d * u.v; const go = 1500 + 900 * u.r / 700; m.position.set(u.x * 1.035 + Math.cos(u.a) * go * s, u.y * 1.035 + Math.sin(u.a) * go * s - 2600 * d * d, u.z * s * 1.6); m.rotation.set(u.w[0] * d, u.w[1] * d, u.w[2] * d); m.scale.setScalar(1.035 * (1 - E.in2(P(d, .22, .48))) + .0001); m.material.uniforms.wh.value = .5 * Math.exp(-p0 * 14) * Math.exp(-u.r / 500); m.material.uniforms.br.value = 1 + .5 * Math.sin(d * u.w[0] * 1.3) * c01(d * 6); } }
  } else {                                                   // s7 flies away, end card
    vis(endBg, true); endBg.material.uniforms.z.value = 1.12 + .02 * (t - 22);
    if (t < 23.1) { const k = E.io3(P(t, 22.2, 23.05)), q = show('s7'); q.position.set(200 * Math.sin(PI * k), 372 * k + f.y, -5200 * E.in2(k)); q.rotation.set(.5 * Math.sin(PI * k), -TAU * .75 * k, .3 * k); q.scale.setScalar(base * 1.03 * mix(1, .55, k)); q.material.uniforms.br.value = 1 - .5 * k; }
  }
  // jackpot coins fly out of the hand that pays the prize
  if (t > 12.68 && t < 14.3) burst.forEach(c => { const v = c.userData.v, d = t - 12.70 - v[6]; if (d < 0) return; vis(c, true); const e = d * .95; c.position.set(140 + v[0] * e, -330 + v[1] * e - 1500 * e * e, 200 + v[2] * e); c.rotation.set(v[3] * d, v[4] * d, .3); c.scale.setScalar(v[5] / 2 * Math.min(1, d * 9)); });

  // coin
  const bob = Math.sin(t * 2.1) * (cd > 400 ? 14 : 5); place(coin, cx + (cd < 400 ? 0 : f.x * .5), cy + bob, inMain ? 0 : 300, cd);
  sheen.material.uniforms.k.value = -.4 + 2.2 * (((t + .35) % 1.7) / .8); vis(sheen, cd > 230 && !pHole.visible && !(t > 3.45 && t < 4.06));
  place(shadow, cx + cd * .07, cy + bob - cd * .10, inMain ? -80 : 200, cd); shadow.scale.setScalar(cd * 1.38 * (D - shadow.position.z) / D); vis(shadow, t < 22.2 ? cd < 1100 && !inMain : false);
  if (inMain) { main.add(coin); } else front.add(coin);
  gl.clear(true, true, true); gl.render(main, cam); gl.clearDepth(); gl.render(front, cam);
}
// motion blur only where 3D things move fast
const FAST = [[2.55, 3.25, 12], [3.25, 3.6, 5], [3.6, 4.1, 12], [4.1, 4.8, 6], [8.0, 9.05, 10], [10.2, 11.25, 10], [12.68, 13.5, 8], [13.5, 14.3, 12], [15.9, 16.5, 12], [16.5, 17.1, 6], [19.5, 20.1, 12], [20.1, 21, 9], [22.15, 23, 12]];
const ACC = new Float32Array(W * H * 4), SPIN = [[2.8, 3.2], [3.54, 3.72], [8.2, 8.75], [10.45, 11.0], [13.65, 14.2], [19.65, 20.08], [20.3, 20.6], [22.35, 22.9]];
window.renderFrame = async (fr, n) => {
  const t = fr / FPS; await load(t); const N = n || (SPIN.some(([a, b]) => t > a && t < b) ? 24 : (FAST.find(([a, b]) => t > a && t < b) || [0, 0, 1])[2]);
  g2.globalAlpha = 1; if (N > 1) ACC.fill(0); let px;
  for (let i = 0; i < N; i++) { draw(t + (N > 1 ? (i / N - .3) * .62 / FPS : 0)); g2.drawImage(gl.domElement, 0, 0); if (N > 1) { px = g2.getImageData(0, 0, W, H); const d = px.data; for (let k = 0; k < d.length; k++) ACC[k] += d[k]; } }
  if (N > 1) { const d = px.data; for (let k = 0; k < d.length; k++) d[k] = ACC[k] / N + .5; g2.putImageData(px, 0, 0); }
  window.text(t); return N;
};
window.sceneReady = true;
