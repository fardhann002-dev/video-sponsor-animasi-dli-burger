// 3D lettering for video 4: extruded letters with real light, one short animation per word. draw(items) is a pure function of time.
import * as THREE from 'three';
import { TTFLoader } from 'three/addons/loaders/TTFLoader.js';
import { Font } from 'three/addons/loaders/FontLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
const W = 1080, H = 1920, D = 2100, PI = Math.PI, Q = new URLSearchParams(location.search), FN = Q.get('font') || 'anton';
const gl = new THREE.WebGLRenderer({ canvas: document.getElementById('cv'), alpha: true, premultipliedAlpha: true, preserveDrawingBuffer: true, antialias: false }); gl.setSize(W, H, false); gl.setClearColor(0, 0); gl.autoClear = false; gl.toneMapping = THREE.NoToneMapping;
const font = new Font(new TTFLoader().parse(await (await fetch(`font/${FN}.ttf`)).arrayBuffer())), cam = new THREE.PerspectiveCamera(2 * Math.atan(H / 2 / D) * 180 / PI, W / H, 50, 9000); cam.position.z = D;
const sc = new THREE.Scene(); sc.environment = new THREE.PMREMGenerator(gl).fromScene(new RoomEnvironment(), .04).texture;
const key = new THREE.DirectionalLight(0xffffff, 1.0), rim = new THREE.DirectionalLight(0x9fd4ff, .8), sweep = new THREE.PointLight(0xffffff, 0, 0, 0); key.position.set(-700, 1100, 1300); rim.position.set(1200, -500, 300); sc.add(key, rim, sweep);
sc.environmentIntensity = .55;
const mk = (c, o = {}) => new THREE.MeshPhysicalMaterial({ color: c, roughness: .42, metalness: 0, clearcoat: .35, clearcoatRoughness: .3, ...o });
const face = (top, bot, o) => { const m = mk(0xffffff, { vertexColors: true, ...o }); m.userData = [new THREE.Color(top), new THREE.Color(bot)]; return m; };
const ST = {
  white: [face(0xffffff, 0xbcd9f5), mk(0x123f8c, { roughness: .3 })], sun: [face(0xffdf4d, 0xff9d00), mk(0xb8400a, { roughness: .3 })], moon: [face(0xffffff, 0x8fbcff), mk(0x1d2c8f, { roughness: .3 })],
  gold: [face(0xffe07a, 0xe08a12, { metalness: .45, roughness: .28, envMapIntensity: 1.7 }), mk(0xb0600a, { metalness: .5, roughness: .32, envMapIntensity: 1.6 })],
};
const c01 = x => Math.max(0, Math.min(1, x)), out4 = x => 1 - (1 - x) ** 4, io = x => x * x * x * (x * (6 * x - 15) + 10), back = x => { const s = 1.15; return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2; }, in3 = x => x * x * x;
const CAP = (() => { const g = new THREE.ShapeGeometry(font.generateShapes('H', 100)); g.computeBoundingBox(); return g.boundingBox.max.y / 100; })();
const geo = {};
function letter(ch, h, style) {                                   // h = height of a capital in px
  const k = ch + h + style; if (geo[k]) return geo[k]; const s = h / CAP, sh = font.generateShapes(ch, s), g = new THREE.ExtrudeGeometry(sh, { depth: h * .34, bevelEnabled: true, bevelThickness: h * .035, bevelSize: h * .022, bevelSegments: 5, curveSegments: 14 });
  g.computeBoundingBox(); const a = font.data.glyphs[ch] ?? font.data.glyphs['?']; g.translate(0, -h / 2, -h * .17); { const [t, b] = ST[style][0].userData, P = g.attributes.position, C = new Float32Array(P.count * 3), c = new THREE.Color(); for (let i = 0; i < P.count; i++) { c.lerpColors(b, t, c01(P.getY(i) / h + .5)); C.set([c.r, c.g, c.b], i * 3); } g.setAttribute('color', new THREE.BufferAttribute(C, 3)); } return geo[k] = { g, w: a.ha * s / font.data.resolution };
}
function line(txt, h, style, track = .02) {                // letters around their own centres
  const G = new THREE.Group(), L = []; let x = 0; for (const ch of txt) { if (ch === ' ') { x += h * .34; continue; } const { g, w } = letter(ch, h, style), m = new THREE.Mesh(g, ST[style]), p = new THREE.Group(); m.position.x = -w / 2; p.add(m); G.add(p); L.push({ p, m, x: x + w / 2, w }); x += w + h * track; }
  x -= h * track; for (const l of L) l.x -= x / 2; G.userData = { L, w: x, h }; return G;
}
const inn = (t, i, d, st) => c01((t - i * st) / d), D2R = PI / 180;
const rise = (l, h, p, e) => { const b = back(p), a = 1 - out4(p); l.p.visible = p > .001 && e < .999; l.p.position.set(l.x, -(1 - b) * h * .85 + in3(e) * h * .55, -a * 260); l.p.rotation.set((1 - b) * -100 * D2R + in3(e) * 95 * D2R, 0, 0); l.p.scale.setScalar((.25 + .75 * out4(c01(p * 1.6))) * (1 - .65 * in3(e))); };
function arrow(h, style) {                                         // fat arrow pointing down
  const g = new THREE.ExtrudeGeometry(new THREE.Shape([[-.17, .5], [.17, .5], [.17, 0], [.44, 0], [0, -.5], [-.44, 0], [-.17, 0]].map(p => new THREE.Vector2(p[0] * h, p[1] * h))), { depth: h * .22, bevelEnabled: true, bevelThickness: h * .035, bevelSize: h * .022, bevelSegments: 5 }); g.translate(0, 0, -h * .11);
  const [t, b] = ST[style][0].userData, P = g.attributes.position, C = new Float32Array(P.count * 3), c = new THREE.Color(); for (let i = 0; i < P.count; i++) { c.lerpColors(b, t, c01(P.getY(i) / h + .5)); C.set([c.r, c.g, c.b], i * 3); } g.setAttribute('color', new THREE.BufferAttribute(C, 3));
  const G = new THREE.Group(), p = new THREE.Group(), m = new THREE.Mesh(g, ST[style]); p.add(m); G.add(p); G.userData = { L: [{ p, m, x: 0, w: h * .88 }], w: h * .88, h }; return G;
}
const one = (x, h, st, tr = .03) => ({ make: () => [line(x, h, st, tr)], run([a], t, q) { a.userData.L.forEach((l, i) => rise(l, h, inn(t, i, .85, .05), c01((i * .03 + .5 - q) / .5))); } });
const two = (x, h, y, k) => ({ make: () => [line(x, h, 'white', .035), line(y, k, 'sun', .03)], run([a, b], t, q) { a.position.y = k * .655; b.position.y = -h * .42; for (const [g, o] of [[a, 0], [b, .4]]) g.userData.L.forEach((l, i) => rise(l, g.userData.h, inn(t - o, i, .9, .07), c01((i * .03 + .5 - q) / .5))); } });
const T = {
  tebar: { make: () => [line('TEBAR', 172, 'white', .035), line('IKAN', 262, 'sun', .03)], run([a, b], t, q) { a.position.y = 172; b.position.y = -80; for (const [g, o] of [[a, 0], [b, .28]]) g.userData.L.forEach((l, i) => { rise(l, g.userData.h, inn(t - o, i, .85, .07), c01((i * .03 + .5 - q) / .5)); l.p.position.y += 7 * Math.sin(t * 2.6 - i * .75) * c01((t - o - .9) / .8); l.p.rotation.z = .022 * Math.sin(t * 2.6 - i * .75 + 1) * c01((t - o - .9) / .8); }); } },
  strike: { make: () => [line('STRIKE!', 300, 'sun', .015)], run([a], t, q) { a.userData.L.forEach((l, i) => { const p = inn(t, i, .95, .06), b = back(p), e = in3(c01((i * .025 + .5 - q) / .5)); l.p.visible = p > .001 && e < .999; l.p.position.set(l.x, (1 - b) * -330 - e * 220, -(1 - out4(p)) * 1500 - e * 700); l.p.rotation.set((1 - b) * 50 * D2R, (1 - b) * -75 * D2R, 0); l.p.scale.setScalar(1 - .5 * e); }); } },
  jackpot: { make: () => [line('JACKPOT', 215, 'gold', .03), line('Rp50.000', 138, 'white', .03)], run([a, b], t, q) { a.position.y = 98; b.position.y = -112; a.userData.L.forEach((l, i) => { const p = inn(t, i, 1.05, .075), b2 = back(p), e = in3(c01((i * .03 + .5 - q) / .5)); l.p.visible = p > .001 && e < .999; l.p.position.set(l.x, (1 - b2) * 330 - e * 90, (1 - p) * 200); l.p.rotation.set(e * -95 * D2R, (1 - out4(p)) * -360 * D2R, 0); l.p.scale.setScalar((.3 + .7 * out4(c01(p * 1.5))) * (1 - .6 * e)); }); b.userData.L.forEach((l, i) => rise(l, 138, inn(t - .6, i, .8, .05), c01((i * .03 + .5 - q) / .5))); } },
  hari: { make: () => [line('SIANG', 262, 'sun', .03), line('MALAM', 262, 'moon', .03)], run([a, b], t, q, it) { const h = 262, A = a.userData, B = b.userData; A.L.forEach((l, i) => { const m = B.L[i], f = io(c01((it.flip - i * .11 + .5) / 1.0)), p = inn(t, i, .85, .08), r = h * .56, th = f * PI / 2; rise(l, h, p, 0); m.p.visible = f > .001; if (f > 0) { l.p.visible = f < .999; const x = l.x + (m.x - l.x) * f; l.p.position.set(x, Math.sin(th) * r, Math.cos(th) * r - r); l.p.rotation.x = -th; m.p.position.set(x, -Math.cos(th) * r, Math.sin(th) * r - r); m.p.rotation.set(PI / 2 - th, 0, 0); m.p.scale.setScalar(1); const e = in3(c01((i * .03 + .5 - q) / .5)); if (e > 0) { m.p.visible = e < .999; m.p.position.y += e * h * .55; m.p.rotation.x = e * 95 * D2R; m.p.scale.setScalar(1 - .65 * e); } } }); } },
  // v7: day/night slider and fish-pull words
  siang: { make: () => [line('SIANG', 262, 'sun', .03)], run([a], t, q) { a.userData.L.forEach((l, i) => rise(l, 262, inn(t, i, .85, .07), c01((i * .03 + .5 - q) / .5))); } },
  malam: { make: () => [line('MALAM', 262, 'moon', .03)], run([a], t, q) { a.userData.L.forEach((l, i) => rise(l, 262, inn(t, i, .85, .07), c01((i * .03 + .5 - q) / .5))); } },
  tim: { make: () => [line('KAMU TIM MANA?', 104, 'white', .045)], run([a], t, q) { a.userData.L.forEach((l, i) => rise(l, 104, inn(t, i, .85, .045), c01((i * .02 + .5 - q) / .5))); } },
  vote: { make: () => [line('TULIS DI KOMEN', 84, 'white', .07)], run([a], t, q) { a.userData.L.forEach((l, i) => rise(l, 84, inn(t, i, .8, .035), c01((i * .02 + .5 - q) / .5))); } },
  tarik: { make: () => [line('TARIKANNYA', 168, 'white', .035), line('KUAT!', 300, 'sun', .03)], run([a, b], t, q) { a.position.y = 190; b.position.y = -72; for (const [g, o] of [[a, 0], [b, .45]]) g.userData.L.forEach((l, i) => rise(l, g.userData.h, inn(t - o, i, .85, .06), c01((i * .03 + .5 - q) / .5))); } },
  naik: { make: () => [line('NAIK!', 320, 'sun', .03)], run([a], t, q) { a.userData.L.forEach((l, i) => rise(l, 320, inn(t, i, .95, .10), c01((i * .03 + .5 - q) / .5))); } },
  giliran: { make: () => [line('GILIRAN', 176, 'white', .035), line('KAMU!', 290, 'sun', .03)], run([a, b], t, q) { a.position.y = 190; b.position.y = -70; for (const [g, o] of [[a, 0], [b, .4]]) g.userData.L.forEach((l, i) => rise(l, g.userData.h, inn(t - o, i, .9, .07), c01((i * .03 + .5 - q) / .5))); } },
  // v8: bait and rod-hire videos. two(small line, big line): white on top, sun below
  isi: two('TEBAK', 176, 'ISINYA!', 250), byur: one('BYURRR!', 270, 'sun'), umpan: two('UMPAN KAMU', 168, 'APA?', 300), joran: two('GAK PUNYA', 176, 'JORAN?', 280), dateng: two('DATENG', 190, 'AJA!', 310), sewa: two('BISA', 176, 'SEWA!', 300), kursi: two('INI KURSI', 176, 'KAMU!', 290), kapan: one('KAPAN KE SINI?', 92, 'white', .06), panah: { ...one('', 1, 'sun'), make: () => [arrow(300, 'sun')] },
  name: { make: () => [line('PEMANCINGAN OBARA', 100, 'white', .045)], run([a], t) { a.userData.L.forEach((l, i) => rise(l, 100, inn(t, i, .85, .045), 0)); } },
  end: { make: () => [line('PEMANCINGAN', 118, 'white', .045), line('OBARA', 280, 'sun', .035), line('MAGUWOHARJO, SLEMAN', 54, 'white', .08)], run([a, b, c], t) { a.position.y = 196; b.position.y = -38; c.position.y = -238; c.userData.L.forEach((l, i) => rise(l, 54, inn(t - .85, i, .8, .03), 0)); a.userData.L.forEach((l, i) => rise(l, 118, inn(t, i, .85, .045), 0)); b.userData.L.forEach((l, i) => { rise(l, 280, inn(t - .45, i, 1.0, .10), 0); }); } },
};
const TILT = { tebar: [-7, 13, -3], strike: [-4, -9, 0], jackpot: [-9, -8, 2], hari: [-8, 12, 0], end: [-9, -7, 0], name: [-9, -7, 0], siang: [-8, 11, 0], malam: [-8, -11, 0], tim: [-9, 7, 0], vote: [-9, -7, 0], tarik: [-8, 11, -3], naik: [-6, -9, 2], giliran: [-8, 10, -2], isi: [-8, 10, -3], byur: [-6, -9, -4], umpan: [-8, 10, -2], joran: [-8, 11, -3], dateng: [-8, -10, 2], sewa: [-8, 10, -3], kursi: [-8, -10, 2], kapan: [-9, -7, 0], panah: [-8, 16, 0] };
for (const k in T) { const g = new THREE.Group(), i = new THREE.Group(); T[k].l = T[k].make(); i.add(...T[k].l); g.add(i); g.visible = false; sc.add(g); T[k].g = g; T[k].i = i; }
// ---------- several exposures per frame, averaged in linear light
const opt = { type: THREE.HalfFloatType, samples: 4 }, rt = new THREE.WebGLRenderTarget(W, H, opt), ac = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType }), oc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), qs = new THREE.Scene(), vs = 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}';
const add = new THREE.ShaderMaterial({ vertexShader: vs, fragmentShader: 'varying vec2 u;uniform sampler2D m;uniform float k;void main(){gl_FragColor=texture2D(m,u)*k;}', uniforms: { m: { value: rt.texture }, k: { value: 1 } }, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneFactor, depthTest: false, depthWrite: false });
const fin = new THREE.ShaderMaterial({ vertexShader: vs, fragmentShader: 'varying vec2 u;uniform sampler2D m;void main(){vec4 c=texture2D(m,u);float a=clamp(c.a,0.,1.);vec3 x=c.rgb/max(a,1e-4);x=mix(x,.72+.28*tanh((x-.72)/.28),step(.72,x));x=mix(12.92*x,1.055*pow(max(x,1e-5),vec3(1./2.4))-.055,step(.0031308,x));gl_FragColor=vec4(clamp(x,0.,1.)*a,a);}', uniforms: { m: { value: ac.texture } }, blending: THREE.NoBlending, depthTest: false, depthWrite: false });
const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), add); quad.frustumCulled = false; qs.add(quad);
window.draw = (items, n = 1) => {
  gl.setRenderTarget(ac); gl.clear();
  for (let j = 0; j < n; j++) {
    const dt = ((j + .5) / n - .5) * (1.25 / 60); for (const k in T) T[k].g.visible = false;
    for (const it of items) {
      const o = T[it.id], t = it.t + dt, q = it.q - dt, [rx, ry, rz] = TILT[it.id], s = it.s ?? 1; o.g.visible = true; o.g.position.set(it.x - W / 2, H / 2 - it.y, 0); o.g.scale.setScalar(s * (it.size ?? 1)); o.g.rotation.z = -(it.r ?? 0);
      o.i.rotation.set((rx + 2.2 * Math.sin(t * .9)) * D2R, (ry * Math.cos(t * .75)) * D2R, rz * D2R); o.run(o.l, t, q, { ...it, flip: (it.flip ?? -9) + dt });
      const u = c01((t - (it.shine ?? 1.5)) / 1.3); sweep.position.set(it.x - W / 2 - 900 + 1800 * u, H / 2 - it.y + 260, 420); sweep.intensity = 2.6 * Math.sin(PI * u);
    }
    gl.setRenderTarget(rt); gl.clear(); gl.render(sc, cam); quad.material = add; add.uniforms.k.value = 1 / n; gl.setRenderTarget(ac); gl.render(qs, oc);
  }
  quad.material = fin; gl.setRenderTarget(null); gl.clear(); gl.render(qs, oc);
};
window.widths = () => Object.fromEntries(Object.entries(T).map(([k, o]) => [k, o.l.map(g => Math.round(g.userData.w))]));
window.ready = true;
