// Biblioteca LOW-POLY reutilizavel (generica, sem conteudo de nenhum video). Three.js, flat shading, paleta vibrante.
import * as THREE from '/node_modules/three/build/three.module.js';
export { THREE };

export const PAL = { grama: 0x6fcf4a, grama2: 0x58b83a, rua: 0x4a4f5c, faixa: 0xf5e663, parede: 0xfff1d6, telhado: 0xe4572e, porta: 0x7a4a2b, janela: 0x7fd6ff,
  tronco: 0x8b5a2b, folha: 0x2fa84f, folha2: 0x4cc95f, pinheiro: 0x1f8a4c, ceu: 0x8fd3ff, nuvem: 0xffffff, carro: 0xff3b5c, pele: 0xffc9a0, concreto: 0xb8bcc4, metal: 0xc4cbd6, amarelo: 0xffc928 };

const M = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, flatShading: true, roughness: 0.85, metalness: 0.05, ...o });
const mesh = (g, c, o) => { const m = new THREE.Mesh(g, M(c, o)); m.castShadow = true; m.receiveShadow = true; return m; };
export const box = (w, h, d, c) => mesh(new THREE.BoxGeometry(w, h, d), c);
export const cyl = (rt, rb, h, c, seg = 6) => mesh(new THREE.CylinderGeometry(rt, rb, h, seg), c);
export const cone = (r, h, c, seg = 6) => mesh(new THREE.ConeGeometry(r, h, seg), c);
export const ico = (r, c) => mesh(new THREE.IcosahedronGeometry(r, 0), c);

// ---------- partes "construiveis": cada parte tem nome e aparece com pop (escala com overshoot) ----------
export const easeOutBack = (x) => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export function pop(obj, t, t0, dur = 0.5) {            // visivel apenas apos t0; escala 0->1 com overshoot; deterministico em t
  const k = clamp((t - t0) / dur); obj.visible = t >= t0; const s = easeOutBack(k); obj.scale.setScalar(Math.max(0.0001, s * (obj.userData.s0 || 1)));
}

export function house({ cor = PAL.parede, telhado = PAL.telhado, w = 4, d = 3.4, h = 2.4, andares = 1, estilo = 'duas-aguas' } = {}) {
  const g = new THREE.Group(); g.userData.parts = {};
  const part = (name, o) => { o.userData.s0 = 1; g.add(o); (g.userData.parts[name] ||= []).push(o); return o; };
  const fund = part('fundacao', box(w + 0.5, 0.25, d + 0.5, PAL.concreto)); fund.position.y = 0.125;
  const H = h * andares;
  const paredes = part('paredes', box(w, H, d, cor)); paredes.position.y = 0.25 + H / 2;
  if (estilo === 'duas-aguas') {
    const r = part('telhado', cone(Math.max(w, d) * 0.78, 1.5, telhado, 4)); r.rotation.y = Math.PI / 4; r.scale.set(1, 1, d / w); r.userData.s0 = 1; r.position.y = 0.25 + H + 0.75;
  } else { const r = part('telhado', box(w + 0.4, 0.3, d + 0.4, telhado)); r.position.y = 0.25 + H + 0.15; }
  const porta = part('porta', box(0.8, 1.5, 0.12, PAL.porta)); porta.position.set(0, 0.25 + 0.75, d / 2 + 0.05);
  const maca = part('porta', ico(0.07, PAL.amarelo)); maca.position.set(0.25, 1.0, d / 2 + 0.14);
  for (const sx of [-1.3, 1.3]) { const j = part('janelas', box(0.9, 0.9, 0.12, PAL.janela)); j.position.set(sx, 0.25 + H * 0.62, d / 2 + 0.05);
    const mold = part('janelas', box(1.05, 1.05, 0.08, 0xffffff)); mold.position.set(sx, 0.25 + H * 0.62, d / 2 + 0.02); }
  const ch = part('chamine', box(0.5, 1.1, 0.5, 0xb5482a)); ch.position.set(w * 0.28, 0.25 + H + 1.0, -d * 0.15);
  // tempos: {parte: segundo em que aparece} (negativo = ja construida em cena anterior -> continuidade entre cenas)
  g.userData.build = (t, tempos) => { const o = g.userData.parts; for (const n in o) o[n].forEach((m, j) => pop(m, t, (tempos[n] ?? 0) + j * 0.12)); };
  return g;
}

export function tree(tipo = 'redonda', cor = PAL.folha) {
  const g = new THREE.Group(); const tr = cyl(0.12, 0.17, 0.9, PAL.tronco, 5); tr.position.y = 0.45; g.add(tr);
  if (tipo === 'pinheiro') { [0, 1, 2].forEach(i => { const c = cone(0.85 - i * 0.2, 0.9, PAL.pinheiro, 6); c.position.y = 1.1 + i * 0.6; g.add(c); }); }
  else { const c = ico(0.85, cor); c.position.y = 1.5; g.add(c); const c2 = ico(0.55, PAL.folha2); c2.position.set(0.5, 1.2, 0.2); g.add(c2); }
  return g;
}

export function car(cor = PAL.carro) {
  const g = new THREE.Group(); const b = box(1.9, 0.5, 0.9, cor); b.position.y = 0.45; g.add(b);
  const c = box(1.0, 0.45, 0.8, cor); c.position.set(-0.1, 0.9, 0); g.add(c); const v = box(0.9, 0.32, 0.82, PAL.janela); v.position.set(-0.1, 0.92, 0); g.add(v);
  g.userData.wheels = [[0.6, 0.45], [-0.6, 0.45], [0.6, -0.45], [-0.6, -0.45]].map(([x, z]) => { const w = cyl(0.25, 0.25, 0.18, 0x222222, 8); w.rotation.x = Math.PI / 2; w.position.set(x, 0.25, z); g.add(w); return w; });
  return g;
}

export function person({ roupa = 0x3b82f6, capacete = null } = {}) {
  const g = new THREE.Group(); const corpo = box(0.5, 0.7, 0.3, roupa); corpo.position.y = 0.95; g.add(corpo);
  const cab = ico(0.26, PAL.pele); cab.position.y = 1.55; g.add(cab);
  if (capacete) { const c = cone(0.3, 0.28, capacete, 8); c.position.y = 1.78; g.add(c); }
  g.userData.bracos = [-1, 1].map(s => { const a = box(0.14, 0.6, 0.14, PAL.pele); a.position.set(s * 0.34, 0.95, 0); g.add(a); return a; });
  g.userData.pernas = [-1, 1].map(s => { const p = box(0.18, 0.6, 0.18, 0x374151); p.position.set(s * 0.14, 0.3, 0); g.add(p); return p; });
  return g;
}

export function hammer() { const g = new THREE.Group(); const h = cyl(0.04, 0.04, 0.8, PAL.tronco, 5); h.position.y = 0.4; g.add(h); const m = box(0.3, 0.16, 0.16, PAL.metal); m.position.y = 0.82; g.add(m); return g; }
export function crane() { const g = new THREE.Group(); const m = box(0.3, 5, 0.3, PAL.amarelo); m.position.y = 2.5; g.add(m); const b = box(4, 0.25, 0.25, PAL.amarelo); b.position.set(1.5, 5, 0); g.add(b);
  const c = cyl(0.02, 0.02, 2, 0x333333, 4); c.position.set(3, 4, 0); g.add(c); g.userData.cabo = c; return g; }
export function cloud() { const g = new THREE.Group(); [[0, 0, 0, 0.7], [0.7, -0.1, 0, 0.55], [-0.7, -0.1, 0, 0.55], [0.2, 0.3, 0, 0.5]].forEach(([x, y, z, r]) => { const i = ico(r, PAL.nuvem); i.position.set(x, y, z); i.castShadow = false; g.add(i); }); return g; }
export function fence(n = 6) { const g = new THREE.Group(); for (let i = 0; i < n; i++) { const p = box(0.12, 0.7, 0.08, 0xffffff); p.position.set(i * 0.5, 0.35, 0); g.add(p); } const r = box(n * 0.5, 0.1, 0.06, 0xffffff); r.position.set(n * 0.25 - 0.25, 0.5, 0); g.add(r); return g; }
export function lamp() { const g = new THREE.Group(); const p = cyl(0.05, 0.06, 2.2, PAL.metal, 5); p.position.y = 1.1; g.add(p); const l = ico(0.18, 0xfff3a6); l.position.y = 2.3; g.add(l); return g; }
export function ground(w = 40, d = 40) { const g = new THREE.Group(); const p = box(w, 0.4, d, PAL.grama); p.position.y = -0.2; g.add(p);
  const road = box(w, 0.05, 3, PAL.rua); road.position.set(0, 0.02, 5); road.castShadow = false; g.add(road);
  for (let x = -w / 2 + 1; x < w / 2; x += 3) { const f = box(1.2, 0.06, 0.16, PAL.faixa); f.position.set(x, 0.06, 5); g.add(f); } return g; }
export function arrow3d(cor = 0xffe14d) { const g = new THREE.Group(); const s = cyl(0.12, 0.12, 0.9, cor, 6); s.position.y = 0.45; g.add(s); const h = cone(0.35, 0.6, cor, 6); h.rotation.x = Math.PI; h.position.y = -0.3; g.add(h); const w = new THREE.Group(); w.add(g); g.position.y = 0.3; return w; }
export const CATALOGO = { house, tree, car, person, hammer, crane, cloud, fence, lamp, ground, arrow3d };
