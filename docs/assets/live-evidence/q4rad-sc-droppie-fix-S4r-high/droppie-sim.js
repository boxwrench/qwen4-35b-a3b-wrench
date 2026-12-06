// Droppie soft-body simulation. Pure ESM, no DOM: testable in node.
// Units: metres, y up, table top at y = 0. Fixed step 1/240 s.
//
// The droplet is a closed particle shell (subdivided icosahedron) solved with
// position-based dynamics:
//   - gravity + semi-implicit Euler
//   - edge distance constraints (surface tension-ish)
//   - weak second-neighbour bending constraints
//   - global volume constraint (water keeps its volume)
//   - rotation-only shape matching against the rest shape (shape recovery)
//   - collisions with the table plane, the pool box and the bucket box
// Deterministic: all randomness comes from a seeded LCG.

export const DT = 1 / 240;
export const GRAVITY = -9.81;

// ---------------------------------------------------------------- RNG (LCG)
function makeRng(seed) {
  let s = seed >>> 0;
  return function () {
    // Numerical Recipes LCG
    s = (Math.imul(s, 1664525) + 1013904223) >>> 0;
    return s / 4294967296;
  };
}

// ---------------------------------------------------------------- icosphere
function icosphere(subdiv, radius) {
  const t = (1 + Math.sqrt(5)) / 2;
  let verts = [
    [-1, t, 0], [1, t, 0], [-1, -t, 0], [1, -t, 0],
    [0, -1, t], [0, 1, t], [0, -1, -t], [0, 1, -t],
    [t, 0, -1], [t, 0, 1], [-t, 0, -1], [-t, 0, 1],
  ].map((v) => {
    const l = Math.hypot(v[0], v[1], v[2]);
    return [v[0] / l * radius, v[1] / l * radius, v[2] / l * radius];
  });
  let faces = [
    [0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11],
    [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8],
    [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9],
    [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1],
  ];
  for (let s = 0; s < subdiv; s++) {
    const cache = new Map();
    const nf = [];
    const mid = (a, b) => {
      const key = a < b ? a * 100000 + b : b * 100000 + a;
      if (cache.has(key)) return cache.get(key);
      const va = verts[a], vb = verts[b];
      let m = [(va[0] + vb[0]) / 2, (va[1] + vb[1]) / 2, (va[2] + vb[2]) / 2];
      const l = Math.hypot(m[0], m[1], m[2]);
      m = [m[0] / l * radius, m[1] / l * radius, m[2] / l * radius];
      verts.push(m);
      cache.set(key, verts.length - 1);
      return verts.length - 1;
    };
    for (const [a, b, c] of faces) {
      const ab = mid(a, b), bc = mid(b, c), ca = mid(c, a);
      nf.push([a, ab, ca], [b, bc, ab], [c, ca, bc], [ab, bc, ca]);
    }
    faces = nf;
  }
  // Make winding outward: flip any face whose normal points inward.
  const out = [];
  for (const [a, b, c] of faces) {
    const va = verts[a], vb = verts[b], vc = verts[c];
    const ux = vb[0] - va[0], uy = vb[1] - va[1], uz = vb[2] - va[2];
    const wx = vc[0] - va[0], wy = vc[1] - va[1], wz = vc[2] - va[2];
    const nx = uy * wz - uz * wy, ny = uz * wx - ux * wz, nz = ux * wy - uy * wx;
    const cx = (va[0] + vb[0] + vc[0]) / 3, cy = (va[1] + vb[1] + vc[1]) / 3, cz = (va[2] + vb[2] + vc[2]) / 3;
    out.push(nx * cx + ny * cy + nz * cz < 0 ? [a, c, b] : [a, b, c]);
  }
  return { verts, faces: out };
}

// ---------------------------------------------------------------- constraints
function buildEdges(nv, faces) {
  const set = new Set();
  const edges = [];
  const add = (a, b) => {
    const k = a < b ? a * 100000 + b : b * 100000 + a;
    if (!set.has(k)) { set.add(k); edges.push([a, b]); }
  };
  for (const [a, b, c] of faces) { add(a, b); add(b, c); add(c, a); }
  return edges;
}
function buildBendEdges(nv, faces) {
  // second neighbours (share an edge but not a face)
  const adj = Array.from({ length: nv }, () => new Set());
  for (const [a, b, c] of faces) {
    adj[a].add(b); adj[a].add(c);
    adj[b].add(a); adj[b].add(c);
    adj[c].add(a); adj[c].add(b);
  }
  const set = new Set();
  const edges = [];
  for (let a = 0; a < nv; a++) {
    for (const b of adj[a]) {
      if (b <= a) continue;
      for (const c of adj[b]) {
        if (c === a || adj[a].has(c)) continue;
        const k = a < c ? a * 100000 + c : c * 100000 + a;
        if (!set.has(k)) { set.add(k); edges.push([a, c]); }
      }
    }
  }
  return edges;
}

// 3x3 polar factor via Newton iteration: R <- 1.5 R - 0.5 R R^T R.
// Converges quadratically to the nearest orthogonal matrix (rotation if det>0).
function polar3(A) {
  // normalize
  let f = 0;
  for (let i = 0; i < 9; i++) f += A[i] * A[i];
  f = Math.sqrt(f) || 1;
  let R = A.map((v) => v / f);
  for (let it = 0; it < 12; it++) {
    // RR^T
    const P = [0, 0, 0, 0, 0, 0, 0, 0, 0];
    for (let i = 0; i < 3; i++)
      for (let j = 0; j < 3; j++) {
        let s = 0;
        for (let k = 0; k < 3; k++) s += R[i * 3 + k] * R[j * 3 + k];
        P[i * 3 + j] = s;
      }
    // N = R R^T R
    const N = [0, 0, 0, 0, 0, 0, 0, 0, 0];
    for (let i = 0; i < 3; i++)
      for (let j = 0; j < 3; j++) {
        let s = 0;
        for (let k = 0; k < 3; k++) s += P[i * 3 + k] * R[k * 3 + j];
        N[i * 3 + j] = s;
      }
    let maxd = 0;
    for (let i = 0; i < 9; i++) {
      const nr = 1.5 * R[i] - 0.5 * N[i];
      maxd = Math.max(maxd, Math.abs(nr - R[i]));
      R[i] = nr;
    }
    if (maxd < 1e-10) break;
  }
  // ensure det > 0 (reflection safeguard)
  const det = R[0] * (R[4] * R[8] - R[5] * R[7]) - R[1] * (R[3] * R[8] - R[5] * R[6]) + R[2] * (R[3] * R[7] - R[4] * R[6]);
  if (det < 0) { R[2] = -R[2]; R[5] = -R[5]; R[8] = -R[8]; }
  return R;
}

// ---------------------------------------------------------------- scene layout
export const TABLE = { halfX: 0.62, halfZ: 0.44, thickness: 0.04, legR: 0.028, legInset: 0.09 };
export const POOL = { cx: 0.26, cz: 0.10, hx: 0.14, hz: 0.10, depth: 0.030, waterY: -0.008 };
export const STOOL = { cx: -0.02, cz: 0.10, seatY: 0.16, seatR: 0.075, legR: 0.008 };
export const BUCKET = { r: 0.045, h: 0.075, pivotY: STOOL.seatY, wall: 0.004 };

// ---------------------------------------------------------------- sim
export class DroppieSim {
  constructor(opts = {}) {
    this.seed = opts.seed ?? 20240607;
    this.rng = makeRng(this.seed);
    this.startPos = opts.startPos ?? [-0.18, 0, 0.16]; // (x,z) resting spot, away from pool & stool
    this.radius = 0.025;

    const ico = icosphere(2, this.radius);
    this.nv = ico.verts.length;
    this.faces = ico.faces;
    this.rest = new Float64Array(this.nv * 3);
    for (let i = 0; i < this.nv; i++)
      for (let k = 0; k < 3; k++) this.rest[i * 3 + k] = ico.verts[i][k];
    // teardrop-ify the rest shape: slightly squashed, with a gentle point on top
    for (let i = 0; i < this.nv; i++) {
      let x = this.rest[i * 3], y = this.rest[i * 3 + 1], z = this.rest[i * 3 + 2];
      const t = Math.max(0, y / this.radius);
      y = y * 0.92 + 0.30 * this.radius * t * t;
      const pinch = 1 - 0.22 * t * t;
      x *= pinch; z *= pinch;
      this.rest[i * 3] = x; this.rest[i * 3 + 1] = y; this.rest[i * 3 + 2] = z;
    }
    this.edges = buildEdges(this.nv, this.faces);
    this.bend = buildBendEdges(this.nv, this.faces);

    this.pos = new Float64Array(this.nv * 3);
    this.prev = new Float64Array(this.nv * 3);
    this.restV = new Float64Array(this.nv * 3); // rest shape minus centroid

    this.V0 = this.meshVolume(this.rest);

    // rest edge lengths
    this.restEdge = this.edges.map(([a, b]) => this.dist(this.rest, a, b));
    this.restBend = this.bend.map(([a, b]) => this.dist(this.rest, a, b));

    // constraint stiffnesses
    this.kEdge = 0.42;
    this.kBend = 0.10;
    this.kVol = 0.85;
    this.kShape = 0.055;
    this.impactSoft = 0.85; // how much landing impact softens shape matching
    this.iterations = 7;
    this.friction = 0.22;
    this.airDrag = 0.0006;

    // interaction
    this.grab = null; // {idx, target:[x,y,z]}

    // state machines
    this.bucketState = 'idle';
    this.bucketTimer = 0;
    this.bucketAngle = 0; // 0 upright, positive tips toward pool
    this.bucketWater = 1; // fill fraction 0..1

    // visual-ish dynamic particles: splash droplets & poured water
    this.droplets = []; // {x,y,z,vx,vy,vz,life}
    this.stream = [];   // water pouring from the bucket

    // ripples on the pool surface
    this.ripN = 26; this.ripM = 18;
    this.ripH = new Float64Array(this.ripN * this.ripM);
    this.ripV = new Float64Array(this.ripN * this.ripM);

    this.time = 0;
    this.landedImpact = 0; // for rendering a flash of squash, decays
    this.reset();
  }

  dist(arr, a, b) {
    const dx = arr[a * 3] - arr[b * 3], dy = arr[a * 3 + 1] - arr[b * 3 + 1], dz = arr[a * 3 + 2] - arr[b * 3 + 2];
    return Math.hypot(dx, dy, dz);
  }

  meshVolume(p) {
    let v = 0;
    for (const [a, b, c] of this.faces) {
      const ax = p[a * 3], ay = p[a * 3 + 1], az = p[a * 3 + 2];
      const bx = p[b * 3], by = p[b * 3 + 1], bz = p[b * 3 + 2];
      const cx = p[c * 3], cy = p[c * 3 + 1], cz = p[c * 3 + 2];
      v += ax * (by * cz - bz * cy) + ay * (bz * cx - bx * cz) + az * (bx * cy - by * cx);
    }
    return v / 6;
  }

  centroid(p = this.pos) {
    let cx = 0, cy = 0, cz = 0;
    for (let i = 0; i < this.nv; i++) { cx += p[i * 3]; cy += p[i * 3 + 1]; cz += p[i * 3 + 2]; }
    return [cx / this.nv, cy / this.nv, cz / this.nv];
  }

  reset() {
    const [sx, , sz] = this.startPos;
    // rest the drop on the table: bottom at y=0, centroid at radius height
    for (let i = 0; i < this.nv; i++) {
      this.pos[i * 3] = sx + this.rest[i * 3];
      this.pos[i * 3 + 1] = Math.max(this.rest[i * 3 + 1] + this.radius, 0);
      this.pos[i * 3 + 2] = sz + this.rest[i * 3 + 2];
    }
    this.prev.set(this.pos);
    // relax onto the plane so the contact is a tiny flat patch
    this.grab = null;
    this.bucketState = 'idle'; this.bucketTimer = 0; this.bucketAngle = 0; this.bucketWater = 1;
    this.droplets.length = 0; this.stream.length = 0;
    this.ripH.fill(0); this.ripV.fill(0);
    this.time = 0; this.landedImpact = 0;
    this.rng = makeRng(this.seed);
    for (let i = 0; i < 60; i++) this.step(true); // settle quietly
  }

  hop() {
    const v = 1.05; // m/s upward
    for (let i = 0; i < this.nv; i++) {
      this.prev[i * 3 + 1] = this.pos[i * 3 + 1] - v * DT;
      // tiny deterministic asymmetry so it looks alive
      this.prev[i * 3] = this.pos[i * 3] + (this.rest[i * 3] > 0 ? 1 : -1) * 0.02 * DT;
    }
  }

  grabAt(x, y, z) {
    // nearest surface particle to the world point
    let best = 0, bd = Infinity;
    for (let i = 0; i < this.nv; i++) {
      const d = (this.pos[i * 3] - x) ** 2 + (this.pos[i * 3 + 1] - y) ** 2 + (this.pos[i * 3 + 2] - z) ** 2;
      if (d < bd) { bd = d; best = i; }
    }
    this.grab = { idx: best, target: [x, y, z] };
    // bucket also tips if grabbed near its rim (bump)
    this.bumpBucket(x, y, z);
  }

  dragTo(x, y, z) {
    if (this.grab) this.grab.target = [x, y, z];
  }

  release() {
    this.grab = null;
  }

  bumpBucket(x, y, z) {
    const bx = STOOL.cx, bz = STOOL.cz, by = BUCKET.pivotY + BUCKET.h / 2;
    const d = Math.hypot(x - bx, y - by, z - bz);
    if (d < BUCKET.r + 0.05 && this.bucketState === 'idle') {
      this.bucketState = 'tipping';
      this.bucketTimer = 0;
    }
  }

  tapBucket() {
    if (this.bucketState === 'idle') { this.bucketState = 'tipping'; this.bucketTimer = 0; }
  }

  // -------------------------------------------------------------- internals
  splat(x, y, z, vx, vy, vz, life = 0.9, r = 0.0035) {
    if (this.droplets.length > 260) return;
    this.droplets.push({ x, y, z, vx, vy, vz, life, r });
  }

  addRipple(wx, wz, strength) {
    const { cx, cz, hx, hz } = POOL;
    const u = Math.round(((wx - (cx - hx)) / (2 * hx)) * (this.ripN - 1));
    const v = Math.round(((wz - (cz - hz)) / (2 * hz)) * (this.ripM - 1));
    for (let dv = -1; dv <= 1; dv++) for (let du = -1; du <= 1; du++) {
      const iu = u + du, iv = v + dv;
      if (iu < 0 || iv < 0 || iu >= this.ripN || iv >= this.ripM) continue;
      this.ripV[iv * this.ripN + iu] -= strength * (du === 0 && dv === 0 ? 1 : 0.35);
    }
  }

  updateRipples() {
    const n = this.ripN, m = this.ripM, h = this.ripH, v = this.ripV;
    const c = 0.24, damp = 0.985;
    for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) {
      const k = j * n + i;
      const l = h[j * n + Math.max(0, i - 1)], r = h[j * n + Math.min(n - 1, i + 1)];
      const d = h[Math.max(0, j - 1) * n + i], u = h[Math.min(m - 1, j + 1) * n + i];
      const lap = (l + r + d + u - 4 * h[k]);
      v[k] = (v[k] + c * lap) * damp;
    }
    for (let k = 0; k < h.length; k++) {
      h[k] += v[k];
      h[k] *= 0.996;
      if (h[k] > 0.01) h[k] = 0.01; if (h[k] < -0.01) h[k] = -0.01;
    }
  }

  // collision resolution for a particle; returns true if touched something
  collide(i, inPool = true) {
    const p = this.pos, pr = this.prev;
    let x = p[i * 3], y = p[i * 3 + 1], z = p[i * 3 + 2];
    const { cx: pcx, cz: pcz, hx, hz, depth } = POOL;
    const inPoolXZ = x > pcx - hx && x < pcx + hx && z > pcz - hz && z < pcz + hz;
    let hit = false;

    if (inPoolXZ) {
      // pool floor
      if (y < -depth) { y = -depth; hit = true; this.floorFriction(i); }
      // pool walls: keep particle inside when below table top (splatty: no bounce)
      if (y < 0) {
        if (x < pcx - hx) { x = pcx - hx; this.normalKill(i, 0); hit = true; }
        else if (x > pcx + hx) { x = pcx + hx; this.normalKill(i, 0); hit = true; }
        if (z < pcz - hz) { z = pcz - hz; this.normalKill(i, 2); hit = true; }
        else if (z > pcz + hz) { z = pcz + hz; this.normalKill(i, 2); hit = true; }
      }
    } else if (y < 0) {
      // table top, but not over the pool hole: treat table as solid
      y = 0; hit = true; this.floorFriction(i);
    }
    // bucket body collision (upright approx; while tipping ignore)
    if (this.bucketAngle < 0.2) {
      const dx = x - STOOL.cx, dz = z - STOOL.cz;
      const rr = BUCKET.r + 0.012;
      const by = BUCKET.pivotY;
      if (dx * dx + dz * dz < rr * rr && y > by && y < by + BUCKET.h) {
        const l = Math.hypot(dx, dz) || 1e-6;
        // a solid bump (thrown droplet hitting the wall) tips the bucket over
        if (this.bucketState === 'idle') {
          const vin = -((x - this.prev[i * 3]) * dx + (z - this.prev[i * 3 + 2]) * dz) / (l * DT);
          if (vin > 0.45) this.tapBucket();
        }
        const push = rr;
        x = STOOL.cx + dx / l * push; z = STOOL.cz + dz / l * push;
        hit = true;
      }
    }
    // stool seat
    {
      const dx = x - STOOL.cx, dz = z - STOOL.cz;
      const rr = STOOL.seatR + 0.006;
      if (dx * dx + dz * dz < rr * rr && Math.abs(y - STOOL.seatY) < 0.01) {
        y = y > STOOL.seatY ? STOOL.seatY + 0.01 : STOOL.seatY - 0.01;
        hit = true;
      }
    }
    // invisible low lip around the table edge: hard throws stay on the table
    {
      const bx = TABLE.halfX - 0.008, bz = TABLE.halfZ - 0.008, rim = 0.035;
      if (y < rim) {
        if (x < -bx) { x = -bx; hit = true; this.wallBounce(i, 0); }
        else if (x > bx) { x = bx; hit = true; this.wallBounce(i, 0); }
        if (z < -bz) { z = -bz; hit = true; this.wallBounce(i, 2); }
        else if (z > bz) { z = bz; hit = true; this.wallBounce(i, 2); }
      }
    }
    p[i * 3] = x; p[i * 3 + 1] = y; p[i * 3 + 2] = z;
    return hit;
  }

  floorFriction(i) {
    const p = this.pos, pr = this.prev;
    const vx = p[i * 3] - pr[i * 3], vz = p[i * 3 + 2] - pr[i * 3 + 2];
    pr[i * 3] = p[i * 3] - vx * (1 - this.friction);
    pr[i * 3 + 2] = p[i * 3 + 2] - vz * (1 - this.friction);
    pr[i * 3 + 1] = p[i * 3 + 1]; // water splats: no floor bounce
  }

  normalKill(i, axis) {
    this.prev[i * 3 + axis] = this.pos[i * 3 + axis];
  }

  wallBounce(i, axis) {
    // damp + slightly reflect the normal component of velocity
    const p = this.pos, pr = this.prev;
    const j = i * 3 + axis;
    const v = p[j] - pr[j];
    pr[j] = p[j] + 0.25 * v;
  }

  stepShapeMatching() {
    const p = this.pos, n = this.nv;
    // centroid of current and rest
    let cx = 0, cy = 0, cz = 0;
    for (let i = 0; i < n; i++) { cx += p[i * 3]; cy += p[i * 3 + 1]; cz += p[i * 3 + 2]; }
    cx /= n; cy /= n; cz /= n;
    // covariance A = sum (p_i - c) (q_i - c0)^T ; rest centroid is origin-ish
    let rx = 0, ry = 0, rz = 0;
    for (let i = 0; i < n; i++) { rx += this.rest[i * 3]; ry += this.rest[i * 3 + 1]; rz += this.rest[i * 3 + 2]; }
    rx /= n; ry /= n; rz /= n;
    const A = new Array(9).fill(0);
    for (let i = 0; i < n; i++) {
      const px = p[i * 3] - cx, py = p[i * 3 + 1] - cy, pz = p[i * 3 + 2] - cz;
      const qx = this.rest[i * 3] - rx, qy = this.rest[i * 3 + 1] - ry, qz = this.rest[i * 3 + 2] - rz;
      A[0] += px * qx; A[1] += px * qy; A[2] += px * qz;
      A[3] += py * qx; A[4] += py * qy; A[5] += py * qz;
      A[6] += pz * qx; A[7] += pz * qy; A[8] += pz * qz;
    }
    const U = polar3(A);
    // water deforms easily on impact: soften shape matching while the
    // landing flash is hot, so landings squash visibly, then springs back
    const k = this.kShape * (1 - this.impactSoft * Math.min(1, this.landedImpact));
    for (let i = 0; i < n; i++) {
      const qx = this.rest[i * 3] - rx, qy = this.rest[i * 3 + 1] - ry, qz = this.rest[i * 3 + 2] - rz;
      const tx = cx + U[0] * qx + U[1] * qy + U[2] * qz;
      const ty = cy + U[3] * qx + U[4] * qy + U[5] * qz;
      const tz = cz + U[6] * qx + U[7] * qy + U[8] * qz;
      p[i * 3] += k * (tx - p[i * 3]);
      p[i * 3 + 1] += k * (ty - p[i * 3 + 1]);
      p[i * 3 + 2] += k * (tz - p[i * 3 + 2]);
    }
  }

  stepVolume() {
    const p = this.pos, n = this.nv;
    // V and gradients
    let V = 0;
    const grad = new Float64Array(n * 3);
    for (const [a, b, c] of this.faces) {
      const ax = p[a * 3], ay = p[a * 3 + 1], az = p[a * 3 + 2];
      const bx = p[b * 3], by = p[b * 3 + 1], bz = p[b * 3 + 2];
      const cx = p[c * 3], cy = p[c * 3 + 1], cz = p[c * 3 + 2];
      V += ax * (by * cz - bz * cy) + ay * (bz * cx - bx * cz) + az * (bx * cy - by * cx);
      // dV/da = (b x c)/6 etc.
      grad[a * 3] += (by * cz - bz * cy) / 6;
      grad[a * 3 + 1] += (bz * cx - bx * cz) / 6;
      grad[a * 3 + 2] += (bx * cy - by * cx) / 6;
      grad[b * 3] += (cy * az - cz * ay) / 6;
      grad[b * 3 + 1] += (cz * ax - cx * az) / 6;
      grad[b * 3 + 2] += (cx * ay - cy * ax) / 6;
      grad[c * 3] += (ay * bz - az * by) / 6;
      grad[c * 3 + 1] += (az * bx - ax * bz) / 6;
      grad[c * 3 + 2] += (ax * by - ay * bx) / 6;
    }
    V /= 6;
    const C = V - this.V0;
    let denom = 0;
    for (let i = 0; i < n * 3; i++) denom += grad[i] * grad[i];
    if (denom < 1e-14) return;
    const lam = (-C / denom) * this.kVol;
    for (let i = 0; i < n * 3; i++) p[i] += lam * grad[i];
  }

  stepDist(edgeList, restList, k) {
    const p = this.pos;
    for (let e = 0; e < edgeList.length; e++) {
      const [a, b] = edgeList[e];
      const dx = p[b * 3] - p[a * 3], dy = p[b * 3 + 1] - p[a * 3 + 1], dz = p[b * 3 + 2] - p[a * 3 + 2];
      const d = Math.hypot(dx, dy, dz) || 1e-9;
      const diff = (d - restList[e]) / d * 0.5 * k;
      const ox = dx * diff, oy = dy * diff, oz = dz * diff;
      p[a * 3] += ox; p[a * 3 + 1] += oy; p[a * 3 + 2] += oz;
      p[b * 3] -= ox; p[b * 3 + 1] -= oy; p[b * 3 + 2] -= oz;
    }
  }

  updateGrab() {
    if (!this.grab) return;
    const p = this.pos;
    const i = this.grab.idx;
    const t = this.grab.target;
    // pull grabbed particle hard toward the target
    p[i * 3] += 0.30 * (t[0] - p[i * 3]);
    p[i * 3 + 1] += 0.30 * (t[1] - p[i * 3 + 1]);
    p[i * 3 + 2] += 0.30 * (t[2] - p[i * 3 + 2]);
    // cap the implied velocity so a fast drag can't launch it off the table
    const vmax = 1.7 * DT;
    for (let k = 0; k < 3; k++) {
      const j = i * 3 + k;
      const d = p[j] - this.prev[j];
      if (d > vmax) p[j] = this.prev[j] + vmax;
      else if (d < -vmax) p[j] = this.prev[j] - vmax;
    }
  }

  updateBucket() {
    const B = this.bucketState;
    this.bucketTimer += DT;
    const tipDir = Math.atan2(POOL.cz - STOOL.cz, POOL.cx - STOOL.cx); // toward pool
    const MAX = 1.95; // radians past vertical, pouring over the lip
    if (B === 'tipping') {
      const t = Math.min(1, this.bucketTimer / 0.7);
      this.bucketAngle = MAX * (t * t * (3 - 2 * t));
      if (this.bucketAngle > 1.2 && this.bucketWater > 0) {
        // pour: emit stream particles from the lip toward the pool
        this.bucketWater = Math.max(0, this.bucketWater - DT * 0.55);
        const lipR = BUCKET.r;
        const tipT = Math.min(1, this.bucketAngle / MAX);
        const slide = tipT * tipT * (3 - 2 * tipT) * 0.03; // matches the render-side slide
        const lx = STOOL.cx + Math.cos(tipDir) * (lipR + slide);
        const lz = STOOL.cz + Math.sin(tipDir) * (lipR + slide);
        const ly = BUCKET.pivotY + BUCKET.h * 0.55 + slide * 0.15;
        for (let s = 0; s < 3; s++) {
          if (this.stream.length > 120) break;
          const sp = 0.55 + this.rng() * 0.5;
          this.stream.push({
            x: lx, y: ly - this.rng() * 0.02, z: lz,
            vx: Math.cos(tipDir) * sp + (this.rng() - 0.5) * 0.15,
            vy: -0.2 - this.rng() * 0.3,
            vz: Math.sin(tipDir) * sp + (this.rng() - 0.5) * 0.15,
            life: 2.0,
          });
        }
      }
      if (this.bucketWater <= 0 && this.bucketAngle >= MAX) {
        this.bucketState = 'righting'; this.bucketTimer = 0;
      }
      if (this.bucketTimer > 2.6) { this.bucketState = 'righting'; this.bucketTimer = 0; }
    } else if (B === 'righting') {
      const t = Math.min(1, this.bucketTimer / 0.8);
      const s = t * t * (3 - 2 * t);
      this.bucketAngle = MAX * (1 - s);
      if (t >= 1) { this.bucketAngle = 0; this.bucketState = 'refilling'; this.bucketTimer = 0; }
    } else if (B === 'refilling') {
      this.bucketWater = Math.min(1, this.bucketWater + DT * 0.35);
      if (this.bucketWater >= 1) { this.bucketState = 'idle'; this.bucketTimer = 0; }
    }
    // stream particles
    for (let i = this.stream.length - 1; i >= 0; i--) {
      const s = this.stream[i];
      s.vy += GRAVITY * DT;
      s.x += s.vx * DT; s.y += s.vy * DT; s.z += s.vz * DT;
      s.life -= DT;
      const inPool = Math.abs(s.x - POOL.cx) < POOL.hx && Math.abs(s.z - POOL.cz) < POOL.hz;
      const floorY = inPool ? -POOL.depth : 0;
      if (s.y <= floorY || s.life <= 0) {
        if (inPool && s.y <= POOL.waterY + 0.004) this.addRipple(s.x, s.z, 0.0025 + this.rng() * 0.002);
        this.stream.splice(i, 1);
      }
    }
  }

  step(silent = false) {
    const p = this.pos, pr = this.prev, n = this.nv;
    this.time += DT;
    this.landedImpact *= 0.94;

    // splash droplets & ripples
    for (let i = this.droplets.length - 1; i >= 0; i--) {
      const d = this.droplets[i];
      d.vy += GRAVITY * DT;
      d.x += d.vx * DT; d.y += d.vy * DT; d.z += d.vz * DT;
      d.life -= DT;
      const inPool = Math.abs(d.x - POOL.cx) < POOL.hx && Math.abs(d.z - POOL.cz) < POOL.hz;
      const floorY = inPool ? -POOL.depth : 0;
      if (d.y <= floorY || d.life <= 0) {
        if (inPool && d.y <= POOL.waterY + 0.002) this.addRipple(d.x, d.z, 0.01);
        this.droplets.splice(i, 1);
      }
    }
    this.updateRipples();
    this.updateBucket();

    // integrate
    for (let i = 0; i < n; i++) {
      for (let k = 0; k < 3; k++) {
        const j = i * 3 + k;
        const v = (p[j] - pr[j]) * (1 - this.airDrag);
        pr[j] = p[j];
        p[j] += v + (k === 1 ? GRAVITY * DT * DT : 0);
      }
    }

    // solve
    const edgeK = this.kEdge * (1 - 0.45 * Math.min(1, this.landedImpact));
    for (let it = 0; it < this.iterations; it++) {
      this.stepDist(this.edges, this.restEdge, edgeK);
      this.stepDist(this.bend, this.restBend, this.kBend);
      this.stepVolume();
      this.stepShapeMatching();
      this.updateGrab();
      for (let i = 0; i < n; i++) this.collide(i);
    }

    // derive velocities, detect landing impact
    let cyBefore = this.centroid(pr);
    const cAfter = this.centroid(p);
    const vy = (cAfter[1] - cyBefore[1]) / DT;
    if (!silent && vy < -0.35 && this.lowestY() < 0.004) {
      const imp = Math.min(1, -vy / 1.6);
      this.landedImpact = Math.max(this.landedImpact, imp);
      // small splash on landing
      if (!silent && imp > 0.25) {
        const cnt = Math.floor(4 + imp * 10);
        for (let s = 0; s < cnt; s++) {
          const a = this.rng() * Math.PI * 2, sp = 0.25 + this.rng() * 0.55 * imp;
          const inPool = Math.abs(cAfter[0] - POOL.cx) < POOL.hx && Math.abs(cAfter[2] - POOL.cz) < POOL.hz;
          this.splat(cAfter[0] + Math.cos(a) * 0.02, 0.004, cAfter[2] + Math.sin(a) * 0.02,
            Math.cos(a) * sp, 0.4 + this.rng() * 0.8 * imp, Math.sin(a) * sp,
            0.7 + this.rng() * 0.4, 0.002 + this.rng() * 0.002);
          if (inPool) this.addRipple(cAfter[0], cAfter[2], 0.004);
        }
      }
    }
    // droplet entering pool water
    {
      const inPool = cAfter[0] > POOL.cx - POOL.hx && cAfter[0] < POOL.cx + POOL.hx &&
        cAfter[2] > POOL.cz - POOL.hz && cAfter[2] < POOL.cz + POOL.hz;
      if (inPool && cAfter[1] < POOL.waterY + 0.01 && this.wasAboveWater !== true) {
        this.addRipple(cAfter[0], cAfter[2], 0.02);
        for (let s = 0; s < 10; s++) {
          const a = this.rng() * Math.PI * 2, sp = 0.2 + this.rng() * 0.5;
          this.splat(cAfter[0] + Math.cos(a) * 0.015, POOL.waterY + 0.003, cAfter[2] + Math.sin(a) * 0.015,
            Math.cos(a) * sp, 0.5 + this.rng() * 0.7, Math.sin(a) * sp);
        }
      }
      this.wasAboveWater = !(inPool && cAfter[1] < POOL.waterY + 0.005);
    }
  }

  lowestY() {
    let m = Infinity;
    for (let i = 0; i < this.nv; i++) m = Math.min(m, this.pos[i * 3 + 1]);
    return m;
  }

  height() {
    let lo = Infinity, hi = -Infinity;
    for (let i = 0; i < this.nv; i++) { const y = this.pos[i * 3 + 1]; lo = Math.min(lo, y); hi = Math.max(hi, y); }
    return hi - lo;
  }

  volume() {
    return this.meshVolume(this.pos);
  }

  surface() {
    const out = new Array(this.nv * 3);
    for (let i = 0; i < this.nv * 3; i++) out[i] = this.pos[i];
    return { positions: out, indices: this.faces.flat() };
  }
}