/* Galaxy collision physics core.
 * Units: G = 1, total mass = 1, Plummer softening eps = 0.05.
 * Pair potential: U = -G m_i m_j / sqrt(r^2 + eps^2)  ->  force from -grad(U).
 * Integrator: leapfrog (kick-drift-kick), symplectic.
 * Plain script: works in browser (window.GalaxyPhysics) and node (module.exports).
 */
(function (root) {
  'use strict';

  var EPS2 = 0.05 * 0.05;      // softening squared
  var DT = 0.005;              // integration step (time units)
  var DM = 0.5;                // mass of each galaxy (total mass 1)
  var A_P = 0.35;              // Plummer scale of each disk's rotation potential
  var RD = 0.50;               // exponential disk scale length
  var RMAX = 2.0;              // disk truncation radius
  var D0 = 5.5;                // encounter: z-separation scale
  var B_OFF = 3.0;             // encounter: impact-parameter offset in x
  var F_REL = 0.92;            // fraction of escape speed (slightly bound, near-parabolic)
  var ROT = 'expdisk';         // rotation-curve mode: 'expdisk' | 'plummer'
  var ROTBOOST = 1.0;          // multiplier on circular speed (disk-in-halo support)

  // deterministic RNG
  function mulberry32(seed) {
    var a = seed >>> 0;
    return function () {
      a |= 0; a = (a + 0x6D2B79F5) | 0;
      var t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function gauss(rng) { // Box-Muller
    var u = Math.max(rng(), 1e-12), v = rng();
    return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v);
  }

  // rotation matrix (3x3, row-major) taking local z-axis onto n, with roll alpha
  function frameMatrix(nx, ny, nz, alpha) {
    // pick an auxiliary axis not parallel to n
    var ax = 0, ay = 1, az = 0;
    if (Math.abs(ny) > 0.9) { ax = 1; ay = 0; az = 0; }
    // e1 = normalize(cross(n, a))
    var e1x = ny * az - nz * ay, e1y = nz * ax - nx * az, e1z = nx * ay - ny * ax;
    var l = Math.sqrt(e1x * e1x + e1y * e1y + e1z * e1z);
    e1x /= l; e1y /= l; e1z /= l;
    // e2 = cross(n, e1)
    var e2x = ny * e1z - nz * e1y, e2y = nz * e1x - nx * e1z, e2z = nx * e1y - ny * e1x;
    var ca = Math.cos(alpha), sa = Math.sin(alpha);
    // columns of M*RotZ(alpha): col0 = ca*e1 + sa*e2 ... actually RotZ maps x->ca x+sa y, y->-sa x+ca y
    // world = M * (RotZ(a) * p):  M cols are (e1,e2,n); RotZ(a)*p = (ca px - sa py, sa px + ca py, pz)
    return [
      ca * e1x - sa * e2x, -sa * e1x - ca * e2x, nx,
      ca * e1y - sa * e2y, -sa * e1y - ca * e2y, ny,
      ca * e1z - sa * e2z, -sa * e1z - ca * e2z, nz
    ]; // row-major: M[r*3+c]
  }

  function applyM(m, x, y, z, out) {
    out[0] = m[0] * x + m[1] * y + m[2] * z;
    out[1] = m[3] * x + m[4] * y + m[5] * z;
    out[2] = m[6] * x + m[7] * y + m[8] * z;
  }

  /**
   * Build the initial conditions.
   * mode: 'prograde' | 'retrograde' | 'polar'
   * Orbit: relative position R = (B_OFF, 0, D0); relative velocity (0,0,-F_REL*v_esc),
   * so orbital angular momentum L is along +y. Center of mass at rest at origin.
   */
  function create(seed, n, mode) {
    seed = (seed === undefined) ? 12345 : (seed | 0);
    n = Math.max(2, n | 0);
    if (n % 2) n += 1;
    var rng = mulberry32(seed);

    var n1 = n >> 1, n2 = n - n1;
    var N = n;
    var pos = new Float32Array(3 * N);
    var vel = new Float32Array(3 * N);
    var mass = new Float64Array(N);
    var galaxy = new Uint8Array(N);

    // --- encounter geometry ---
    var R = [B_OFF, 0, D0];                       // r2 - r1
    var vrel = F_REL * Math.sqrt(2.0 / D0);       // |v2 - v1|
    var c1 = [-R[0] / 2, -R[1] / 2, -R[2] / 2];   // galaxy 1 center (equal masses -> CM at origin)
    var c2 = [R[0] / 2, R[1] / 2, R[2] / 2];
    var v1 = [0, 0, +vrel / 2];                   // v1 = -(m2/M) vrel
    var v2 = [0, 0, -vrel / 2];

    // orbital angular momentum direction L = R x vrel  ->  +y here
    var Lhat = [0, 1, 0];
    var nHat, spin;
    if (mode === 'retrograde') { nHat = Lhat; spin = -1; }
    else if (mode === 'polar') { nHat = [1, 0, 0]; spin = (rng() < 0.5 ? -1 : 1); }
    else { nHat = Lhat; spin = +1; }              // prograde (default)

    var eMax = Math.exp(-RMAX / RD);
    var tmp = [0, 0, 0];

    function fillGalaxy(g, count, center, cvel, nHatV, spinV) {
      var alpha = rng() * 2 * Math.PI;
      var M = frameMatrix(nHatV[0], nHatV[1], nHatV[2], alpha);
      var mPart = DM / count;
      for (var k = 0; k < count; k++) {
        var i = g * count + k; // galaxies laid out contiguously: g0 first
        var u = rng();
        var r = -RD * Math.log(1 - u * (1 - eMax));       // truncated exponential disk
        var phi = rng() * 2 * Math.PI;
        var zz = 0.04 * gauss(rng);                        // thin disk thickness
        // local disk coords (disk in local xy plane)
        var lx = r * Math.cos(phi), ly = r * Math.sin(phi), lz = zz;
        // circular speed: chosen rotation-curve model
        var rr = Math.max(r, 0.05), vc;
        if (ROT === 'plummer') {
          vc = Math.sqrt(DM * r * r / Math.pow(r * r + A_P * A_P, 1.5));
        } else {
          // enclosed mass of the exponential disk: M(<r) = DM*(1 - e^{-r/RD}(1+r/RD))
          var menc = DM * (1 - Math.exp(-r / RD) * (1 + r / RD));
          vc = Math.sqrt(menc / rr);
        }
        vc *= ROTBOOST;
        // local velocity: circular + small dispersion
        var lvx = -vc * Math.sin(phi) * spinV + 0.02 * gauss(rng);
        var lvy = vc * Math.cos(phi) * spinV + 0.02 * gauss(rng);
        var lvz = 0.02 * gauss(rng);
        applyM(M, lx, ly, lz, tmp);
        pos[3 * i] = center[0] + tmp[0];
        pos[3 * i + 1] = center[1] + tmp[1];
        pos[3 * i + 2] = center[2] + tmp[2];
        applyM(M, lvx, lvy, lvz, tmp);
        vel[3 * i] = cvel[0] + tmp[0];
        vel[3 * i + 1] = cvel[1] + tmp[1];
        vel[3 * i + 2] = cvel[2] + tmp[2];
        mass[i] = mPart;
        galaxy[i] = g;
      }
    }
    fillGalaxy(0, n1, c1, v1, nHat, spin);
    fillGalaxy(1, n2, c2, v2, nHat, spin);

    var sim = {
      N: N, t: 0, dt: DT, eps2: EPS2,
      pos: pos, vel: vel, mass: mass, galaxy: galaxy,
      acc: new Float32Array(3 * N),
      mode: mode || 'prograde', seed: seed,
      E0: null
    };
    computeAccel(sim);
    sim.E0 = energy(sim);
    return sim;
  }

  function computeAccel(sim) {
    var N = sim.N, pos = sim.pos, mass = sim.mass, acc = sim.acc, eps2 = sim.eps2;
    acc.fill(0);
    for (var i = 0; i < N; i++) {
      var ix = 3 * i, xi = pos[ix], yi = pos[ix + 1], zi = pos[ix + 2], mi = mass[i];
      var ax = 0, ay = 0, az = 0;
      for (var j = i + 1; j < N; j++) {
        var jx = 3 * j;
        var dx = pos[jx] - xi, dy = pos[jx + 1] - yi, dz = pos[jx + 2] - zi;
        var r2 = dx * dx + dy * dy + dz * dz + eps2;
        var invr3 = 1.0 / (r2 * Math.sqrt(r2));
        var mj = mass[j];
        var fijx = dx * invr3, fijy = dy * invr3, fijz = dz * invr3;
        // force per unit mass on i from j:  mj * d / r~^3
        ax += mj * fijx; ay += mj * fijy; az += mj * fijz;
        // on j from i: -mi * d / r~^3
        acc[jx] -= mi * fijx; acc[jx + 1] -= mi * fijy; acc[jx + 2] -= mi * fijz;
      }
      acc[ix] += ax; acc[ix + 1] += ay; acc[ix + 2] += az;
    }
  }

  function step(sim, k) {
    if (k === undefined) k = 1;
    var N = sim.N, pos = sim.pos, vel = sim.vel, acc = sim.acc, dt = sim.dt, h = dt / 2;
    for (var s = 0; s < k; s++) {
      for (var i = 0; i < 3 * N; i++) vel[i] += h * acc[i];
      for (i = 0; i < 3 * N; i++) pos[i] += dt * vel[i];
      computeAccel(sim);
      for (i = 0; i < 3 * N; i++) vel[i] += h * acc[i];
      sim.t += dt;
    }
  }

  function energy(sim) {
    var N = sim.N, pos = sim.pos, vel = sim.vel, mass = sim.mass, eps2 = sim.eps2;
    var KE = 0, PE = 0;
    for (var i = 0; i < N; i++) {
      var ix = 3 * i;
      KE += 0.5 * mass[i] * (vel[ix] * vel[ix] + vel[ix + 1] * vel[ix + 1] + vel[ix + 2] * vel[ix + 2]);
      for (var j = i + 1; j < N; j++) {
        var jx = 3 * j;
        var dx = pos[jx] - pos[ix], dy = pos[jx + 1] - pos[ix + 1], dz = pos[jx + 2] - pos[ix + 2];
        PE -= mass[i] * mass[j] / Math.sqrt(dx * dx + dy * dy + dz * dz + eps2);
      }
    }
    return KE + PE;
  }

  function state(sim) {
    var N = sim.N, p = [], v = [], m = [], g = new Array(N);
    for (var i = 0; i < N; i++) {
      p.push([sim.pos[3 * i], sim.pos[3 * i + 1], sim.pos[3 * i + 2]]);
      v.push([sim.vel[3 * i], sim.vel[3 * i + 1], sim.vel[3 * i + 2]]);
      m.push(sim.mass[i]);
      g[i] = sim.galaxy[i];
    }
    return { t: sim.t, mass: m, pos: p, vel: v, galaxy: g };
  }

  var api = {
    create: create, step: step, energy: energy, state: state,
    DT: DT, EPS2: EPS2,
    setParams: function (p) {
      if (p.rot) ROT = p.rot;
      if (p.rd) RD = p.rd;
      if (p.d0) D0 = p.d0;
      if (p.b) B_OFF = p.b;
      if (p.f) F_REL = p.f;
      if (p.boost) ROTBOOST = p.boost;
    },
    _computeAccel: computeAccel
  };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  root.GalaxyPhysics = api;
})(typeof window !== 'undefined' ? window : globalThis);
