// Runtime: le SPEC (objeto JS global) e expoe window.render(t) deterministica, window.READY, window.DUR (contrato do toolkit de render).
import { THREE, PAL, CATALOGO, pop, clamp, easeOutBack } from './lib.js';
const S = window.SPEC, DUR = S.dur, W = innerWidth, H = innerHeight;
const canvas = document.getElementById('c'); const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.setSize(W, H, false); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; renderer.outputColorSpace = THREE.SRGBColorSpace;
const scene = new THREE.Scene(); scene.background = new THREE.Color(S.ceu ?? PAL.ceu); scene.fog = new THREE.Fog(S.ceu ?? PAL.ceu, 30, 70);
scene.add(new THREE.HemisphereLight(0xffffff, 0x88aa66, 1.1));
const sun = new THREE.DirectionalLight(0xfff0cc, 2.2); sun.position.set(10, 16, 8); sun.castShadow = true; sun.shadow.mapSize.set(1024, 1024);
Object.assign(sun.shadow.camera, { left: -16, right: 16, top: 16, bottom: -16, near: 1, far: 50 }); scene.add(sun);
const cam = new THREE.PerspectiveCamera(S.fov ?? 42, W / H, 0.1, 200);
const ease = x => x < 0 ? 0 : x > 1 ? 1 : x * x * (3 - 2 * x);

// ---- objetos do spec ----
const objs = S.objetos.map(o => {
  const g = CATALOGO[o.tipo](...(o.args ?? [])); g.position.set(...(o.pos ?? [0, 0, 0])); g.rotation.y = o.rot ?? 0; g.scale.setScalar(o.escala ?? 1); scene.add(g); return { o, g };
});
// ---- textos / icones (DOM sobreposto, contorno grosso, cores vibrantes) ----
const ov = document.getElementById('ov'); const u = Math.min(W, H) / 1080;
const ICON = { check: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="11" fill="#27d36b" stroke="#fff" stroke-width="2"/><path d="M6 12.5l4 4 8-9" fill="none" stroke="#fff" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  seta: '<svg viewBox="0 0 24 24"><path d="M3 10h11V4l8 8-8 8v-6H3z" fill="#ffd400" stroke="#111" stroke-width="1.6" stroke-linejoin="round"/></svg>',
  estrela: '<svg viewBox="0 0 24 24"><path d="M12 2l2.9 6.3 6.9.7-5.2 4.6 1.5 6.8L12 17l-6.1 3.4 1.5-6.8L2.2 9l6.9-.7z" fill="#ffd400" stroke="#111" stroke-width="1.4" stroke-linejoin="round"/></svg>' };
const textos = (S.textos ?? []).map(x => { const d = document.createElement('div'); d.className = 'tx ' + (x.pos ?? 'topo'); d.style.color = x.cor ?? '#fff';
  d.innerHTML = (x.icone ? `<i>${ICON[x.icone]}</i>` : '') + `<b>${x.texto}</b>`; d.style.setProperty('--u', u); ov.appendChild(d); return { x, d }; });

// ---- camera ----
function camera(t) {
  const c = S.camera, k = ease(t / DUR), L = (a, b) => a + (b - a) * k, tg = c.alvo ?? [0, 1.5, 0];
  if (c.tipo === 'orbita') { const a = L(c.a0 ?? 0, c.a1 ?? 1.2), r = L(c.r0 ?? 12, c.r1 ?? 12); cam.position.set(tg[0] + Math.sin(a) * r, L(c.h0 ?? 5, c.h1 ?? 5), tg[2] + Math.cos(a) * r); }
  else if (c.tipo === 'crane') cam.position.set(L(c.de[0], c.para[0]), L(c.de[1], c.para[1]), L(c.de[2], c.para[2]));
  else cam.position.set(L(c.de[0], c.para[0]), L(c.de[1], c.para[1]), L(c.de[2], c.para[2]));   // push/pan/dolly
  const bob = S.mao ? 0.04 : 0; cam.position.y += Math.sin(t * 2.1) * bob; cam.lookAt(tg[0], tg[1], tg[2]);
}

window.render = t => {
  t = Math.min(t, DUR); camera(t);
  objs.forEach(({ o, g }) => {
    if (g.userData.build && o.constroi) g.userData.build(t, Object.fromEntries(Object.entries(o.constroi).map(([k, v]) => [k, v * DUR])));   // fracoes da cena; negativo = ja construida
    if (o.aparece != null) pop(g, t, o.aparece * DUR, 0.5);
    if (o.anda) { const k = clamp((t - o.anda.t0 * DUR) / ((o.anda.t1 - o.anda.t0) * DUR)); g.position.set(...o.anda.de.map((v, i) => v + (o.anda.para[i] - v) * ease(k))); g.userData.wheels?.forEach(w => w.rotation.z = -k * 14); }
    if (o.balanca) { g.rotation.z = Math.sin(t * o.balanca) * 0.08; }
    if (o.martela && g.userData.bracos) { g.userData.bracos[1].rotation.x = Math.sin(t * 9) * 0.9 - 0.6; }
    if (o.flutua) g.position.y = (o.pos?.[1] ?? 0) + Math.sin(t * 2 + (o.fase ?? 0)) * 0.25;
    if (o.deriva) g.position.x = (o.pos?.[0] ?? 0) + t * o.deriva;
    if (o.pulsa) g.scale.setScalar((o.escala ?? 1) * (1 + 0.12 * Math.sin(t * 6)));
  });
  textos.forEach(({ x, d }) => { const a = x.t * DUR, b = (x.t + x.dur) * DUR, k = clamp((t - a) / 0.35), out = clamp((b - t) / 0.25);
    const vis = t >= a && t <= b; d.style.opacity = vis ? Math.min(1, out) : 0; const s = easeOutBack(k); d.style.transform = `translateX(-50%) scale(${vis ? Math.max(0.01, s) : 0.01})`; });
  renderer.render(scene, cam); return true;
};
window.DUR = DUR; window.READY = true;
