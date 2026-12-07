// kit.js: smooth character parts, a face rig and a finished look for meme scenes (three.js r160, no addons).
// import * as K from './kit.js';  Everything returns ordinary THREE objects you can position, scale and animate.
import * as THREE from 'three';

// ---------- look: renderer settings and soft three-point light ----------
// look(renderer, scene, {bg, exposure, key, fill, rim, keyDir, shadows}) -> {key, fill, rim, hemi}
export function look(renderer, scene, o = {}) {
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = o.exposure ?? 1.0;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  if (o.shadows !== false) { renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; }
  if (o.bg !== undefined) scene.background = new THREE.Color(o.bg);
  const hemi = new THREE.HemisphereLight(o.sky ?? 0xdfe8ff, o.ground ?? 0x3a2f28, o.hemi ?? 0.55); scene.add(hemi);
  const key = new THREE.DirectionalLight(o.key ?? 0xfff1e0, o.keyI ?? 2.2);
  const kd = o.keyDir ?? [3, 4, 5]; key.position.set(...kd);
  if (o.shadows !== false) { key.castShadow = true; key.shadow.mapSize.set(1024, 1024); key.shadow.radius = 4; key.shadow.bias = -0.0005;
    const c = key.shadow.camera; c.left = c.bottom = -6; c.right = c.top = 6; c.near = 0.5; c.far = 30; }
  scene.add(key);
  const fill = new THREE.DirectionalLight(o.fill ?? 0xc8d8ff, o.fillI ?? 0.6); fill.position.set(-kd[0], kd[1] * 0.4, kd[2]); scene.add(fill);
  const rim = new THREE.DirectionalLight(o.rim ?? 0xffffff, o.rimI ?? 1.2); rim.position.set(-kd[0] * 0.6, kd[1], -kd[2]); scene.add(rim);
  return { key, fill, rim, hemi };
}

// ---------- materials ----------
// skin(color): soft, slightly sheeny; cloth(color): matte; shiny(color): eyes, plastic, glass
export const skin = (c, o = {}) => new THREE.MeshPhysicalMaterial({ color: c, roughness: o.rough ?? 0.55, sheen: 0.4, sheenRoughness: 0.6, sheenColor: new THREE.Color(o.sheen ?? 0xffd8c8), clearcoat: o.coat ?? 0.08 });
export const cloth = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: o.rough ?? 0.9, metalness: 0 });
export const shiny = (c, o = {}) => new THREE.MeshPhysicalMaterial({ color: c, roughness: o.rough ?? 0.15, clearcoat: 1, clearcoatRoughness: 0.1 });
const shadowed = (m) => { m.castShadow = true; m.receiveShadow = true; return m; };

// ---------- shapes ----------
// blob(rx, ry, rz, {bulges, seg}) -> Mesh. A smooth deformed sphere for heads, bodies, noses, cheeks.
// bulges: [{dir:[x,y,z], amount, width}] pushes the surface out (amount > 0) or in (< 0) around a direction,
// e.g. cheeks {dir:[.6,-.2,.8], amount:.15, width:.35}, brow ridge {dir:[0,.35,1], amount:.12, width:.3}.
export function blob(rx, ry, rz, mat, o = {}) {
  const g = new THREE.SphereGeometry(1, o.seg ?? 64, Math.round((o.seg ?? 64) * 0.75)); const p = g.attributes.position, v = new THREE.Vector3();
  const bul = (o.bulges || []).map(b => ({ d: new THREE.Vector3(...b.dir).normalize(), a: b.amount, w: b.width ?? 0.4 }));
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i); const n = v.clone().normalize(); let r = 1;
    for (const b of bul) { const ang = Math.acos(Math.min(1, Math.max(-1, n.dot(b.d)))); r += b.a * Math.exp(-(ang * ang) / (2 * b.w * b.w)); }
    p.setXYZ(i, n.x * r * rx, n.y * r * ry, n.z * r * rz);
  }
  g.computeVertexNormals(); return shadowed(new THREE.Mesh(g, mat));
}
// capsule(from, to, r0, r1, mat) -> Mesh. A tapered, round-ended limb between two points (arms, legs, fingers, necks).
export function capsule(from, to, r0, r1, mat, seg = 24) {
  const a = new THREE.Vector3(...from), b = new THREE.Vector3(...to), L = a.distanceTo(b), pts = [];
  for (let k = 0; k <= 8; k++) { const t = k / 8 * Math.PI / 2; pts.push(new THREE.Vector2(r0 * Math.sin(t), -r0 * Math.cos(t))); }
  for (let k = 0; k <= 8; k++) { const t = k / 8 * Math.PI / 2; pts.push(new THREE.Vector2(r1 * Math.cos(t), L + r1 * Math.sin(t))); }
  const g = new THREE.LatheGeometry(pts, seg); const m = shadowed(new THREE.Mesh(g, mat));
  m.position.copy(a); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.clone().sub(a).normalize()); return m;
}
// roundBox(w, h, d, r, mat) -> Mesh. A box with soft edges (torsos, jackets, furniture, phones).
export function roundBox(w, h, d, r, mat, seg = 6) {
  const g = new THREE.BoxGeometry(w, h, d, seg * 2, seg * 2, seg * 2); const p = g.attributes.position, v = new THREE.Vector3(), c = new THREE.Vector3();
  const hx = Math.max(0, w / 2 - r), hy = Math.max(0, h / 2 - r), hz = Math.max(0, d / 2 - r);
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i); c.set(Math.max(-hx, Math.min(hx, v.x)), Math.max(-hy, Math.min(hy, v.y)), Math.max(-hz, Math.min(hz, v.z)));
    const off = v.clone().sub(c); if (off.lengthSq() > 1e-12) off.setLength(r); v.copy(c).add(off); p.setXYZ(i, v.x, v.y, v.z);
  }
  g.computeVertexNormals(); return shadowed(new THREE.Mesh(g, mat));
}
// lathe(profile [[r,y],...], mat) -> Mesh. Turned shapes: ears (trumpet), cups, bottles, lamps, hats.
export const lathe = (profile, mat, seg = 48) => shadowed(new THREE.Mesh(new THREE.LatheGeometry(profile.map(([r, y]) => new THREE.Vector2(r, y)), seg), mat));
// tube(points [[x,y,z],...], radius, mat) -> Mesh. Smooth curves: brows, lips, hair strands, wires, tails.
export function tube(points, radius, mat, seg = 48) {
  const curve = new THREE.CatmullRomCurve3(points.map(q => new THREE.Vector3(...q)));
  return shadowed(new THREE.Mesh(new THREE.TubeGeometry(curve, seg, radius, 12, false), mat));
}

// ---------- face rig ----------
// face({eyeGap, eyeR, eyeOut, skinMat, irisColor, browColor, lipColor, lipR, mouthW, mouthY, mouthZ, browY}) -> Group with .set(pose).
// Put it on the front of a head blob (group.position at the eye line, z pointing out of the face), then call
// face.fit(headMesh) so the eyes, brows and mouth sit on the head's surface. mouthY and browY are measured from the eye
// line (negative = lower). Check the result in a close-up render.
// pose (all optional, 0..1 unless noted): lidL, lidR (1 = open, 0 = shut), lowL, lowR (lower lid raise, squint),
// look [x, y] (-1..1 pupil direction), browL, browR (-1 frown .. 1 raised), browTilt (-1..1 inner-up worry .. angry),
// smile (-1 frown .. 1 grin), asym (-1..1 one corner higher), open (jaw/mouth opening), mouthW (width multiplier),
// press (0..1 lips pressed tight: pulls the corners in and down, swells and thickens the lip line, resists opening).
export function face(o = {}) {
  const G = new THREE.Group(); const R = o.eyeR ?? 0.13, gap = o.eyeGap ?? 0.42, skinM = o.skinMat ?? skin(0xd9a07a);
  const white = shiny(0xf4f1ea, { rough: 0.25 }), iris = shiny(o.irisColor ?? 0x4a3020), pupil = shiny(0x050505);
  const eyes = [-1, 1].map(s => {
    const e = new THREE.Group(); e.position.set(s * gap / 2, 0, o.eyeOut ?? 0);
    const ball = new THREE.Mesh(new THREE.SphereGeometry(R, 32, 24), white); e.add(ball);
    const look = new THREE.Group(); e.add(look);
    // iris/pupil as spherical caps hugging the eyeball (flat discs would intersect the sphere and read as rings)
    const cap = (rad, th, mat) => { const m = new THREE.Mesh(new THREE.SphereGeometry(R * rad, 32, 12, 0, Math.PI * 2, 0, th), mat); m.rotation.x = Math.PI / 2; return m; };
    const ir = cap(1.005, 0.58, iris); look.add(ir);
    const pu = cap(1.012, 0.28, pupil); look.add(pu);
    // lids: the top and bottom half-domes of a slightly larger sphere; rotating about x slides them over the eye
    const up = new THREE.Mesh(new THREE.SphereGeometry(R * 1.07, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2), skinM);
    const lo = new THREE.Mesh(new THREE.SphereGeometry(R * 1.05, 32, 16, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), skinM);
    up.scale.y = 0.985; lo.scale.y = 0.985;   // lids hug the eyeball (must stay > 1.0R in the bulge direction)
    const upPivot = new THREE.Group(), loPivot = new THREE.Group(); upPivot.add(up); loPivot.add(lo); e.add(upPivot, loPivot);
    G.add(e); return { e, look, upPivot, loPivot };
  });
  const browM = cloth(o.browColor ?? 0x3a2a20), lipM = skin(o.lipColor ?? 0xb0605a, { rough: 0.45 });
  let brows = [], mouth = null, last = {}; const by = o.browY ?? R * 1.9, mw = o.mouthW ?? gap * 0.9, my = o.mouthY ?? -gap * 1.15;
  let mz = o.mouthZ ?? 0, bz = 0;
  G.set = (p = {}) => { last = p;
    eyes.forEach((E, i) => {
      const s = i === 0 ? 'L' : 'R', open = p['lid' + s] ?? 1, low = p['low' + s] ?? 0;
      E.upPivot.rotation.x = 1.5708 - open * 2.45;   // open 1: lid tucked up and back; 0: dome covers the whole front (shut)
      E.loPivot.rotation.x = 1.0 - low * 0.75;       // low 0: lower lid tucked down; 1: raised over the bottom third (squint)
      // shrink the iris/pupil discs as the lid closes so their flat rims never poke through the lid dome
      E.look.scale.setScalar(0.001 + 0.999 * Math.min(1, Math.max(0, (open - 0.15) * 5)));
      const lk = p.look ?? [0, 0]; E.look.rotation.set(-lk[1] * 0.45, lk[0] * 0.55, 0);
    });
    brows.forEach(b => { G.remove(b); b.geometry.dispose(); }); brows = [];
    [-1, 1].forEach((s, i) => {
      const raise = (i === 0 ? p.browL : p.browR) ?? 0, tilt = (p.browTilt ?? 0) * 0.06;
      const x0 = s * gap * 0.18, x1 = s * gap * 0.82, yIn = by + raise * 0.06 + tilt, yOut = by + raise * 0.06 - tilt;
      const b = tube([[x0, yIn, bz + R * 0.6], [(x0 + x1) / 2, (yIn + yOut) / 2 + 0.02, bz + R * 0.75], [x1, yOut, bz + R * 0.55]], R * 0.16, browM, 16); G.add(b); brows.push(b);
    });
    if (mouth) { G.remove(mouth); mouth.traverse(m => m.geometry && m.geometry.dispose()); }
    const sm = p.smile ?? 0, as = p.asym ?? 0, pr = p.press ?? 0, op = (p.open ?? 0) * (1 - 0.8 * pr);
    const w = mw * (p.mouthW ?? 1) * (1 - 0.10 * pr);   // pressed lips pull in
    const k = w / 0.4;   // smile and asymmetry scale with mouth width
    const curve = (lift) => [[-w / 2, my + (sm * 0.07 - as * 0.05 - pr * 0.03) * k + lift, mz - w * 0.12], [-w / 4, my - sm * 0.02 * k + lift * 0.6, mz - w * 0.03], [0, my - sm * 0.035 * k + lift * 0.5, mz],
      [w / 4, my - sm * 0.02 * k + lift * 0.6, mz - w * 0.03], [w / 2, my + (sm * 0.07 + as * 0.05 - pr * 0.03) * k + lift, mz - w * 0.12]];
    mouth = new THREE.Group(); mouth.add(tube(curve(op * 0.05), R * (o.lipR ?? 0.2) * (1 + 0.3 * pr), lipM, 32));
    if (op > 0.02) { mouth.add(tube(curve(-op * 0.12), R * (o.lipR ?? 0.2), lipM, 32)); const hole = new THREE.Mesh(new THREE.CircleGeometry(1, 32), new THREE.MeshBasicMaterial({ color: 0x1a0606 }));
      hole.scale.set(w * 0.42, op * 0.075 + 0.005, 1); hole.position.set(0, my - op * 0.035, mz - 0.02); mouth.add(hole); }
    G.add(mouth);
  };
  // fit(headMesh): seat the eyes, brows and mouth on the head's real surface by casting rays along the face's -z axis.
  // Call it once after positioning the face group on the head (and again if you move or reshape the head).
  G.fit = (target, o2 = {}) => {
    target.updateMatrixWorld(true); G.updateMatrixWorld(true); const rc = new THREE.Raycaster();
    const dir = new THREE.Vector3(0, 0, -1).transformDirection(G.matrixWorld);
    const surf = (x, y) => { const org = G.localToWorld(new THREE.Vector3(x, y, 5)); rc.set(org, dir);
      const h = rc.intersectObject(target, true)[0]; return h ? G.worldToLocal(h.point.clone()).z : null; };
    eyes.forEach(E => { const z = surf(E.e.position.x, 0); if (z !== null) E.e.position.z = z - R * (o2.eyeDepth ?? 0.35); });
    const zb = surf(gap * 0.5, by); if (zb !== null) bz = zb - R * 0.45;
    const zm = surf(0, my), zc = surf(mw / 2, my); if (zm !== null) mz = Math.max(zm, zc ?? zm) + R * 0.05;
    G.set(last); return G;
  };
  G.set({}); return G;
}

// ---------- animation helpers ----------
export const smooth = (a, b, t) => { const x = Math.min(1, Math.max(0, (t - a) / (b - a))); return x * x * (3 - 2 * x); };
// track([[t0, v0], [t1, v1], ...]) -> f(t): eased keyframes (numbers or arrays), held flat before the first and after the last key
export function track(keys) {
  return (t) => {
    if (t <= keys[0][0]) return keys[0][1]; if (t >= keys[keys.length - 1][0]) return keys[keys.length - 1][1];
    let i = 0; while (keys[i + 1][0] < t) i++; const [t0, v0] = keys[i], [t1, v1] = keys[i + 1], e = smooth(t0, t1, t);
    return Array.isArray(v0) ? v0.map((x, j) => x + (v1[j] - x) * e) : v0 + (v1 - v0) * e;
  };
}
