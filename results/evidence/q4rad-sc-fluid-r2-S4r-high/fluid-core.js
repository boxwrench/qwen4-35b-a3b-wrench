/* fluid-core.js — numerical core for the interactive fluid lab.
 *
 * Cavity: vorticity-streamfunction finite differences on a square grid.
 *   - Poisson/Helmholtz solves by 2D DST-I (antisymmetric-extension FFT), exact.
 *   - Advection: RK2 with 2nd-order upwind (or central).
 *   - Diffusion: Crank-Nicolson (spectral, unconditionally stable) so the time
 *     step is limited only by the advective CFL, not by h^2/nu.
 *   - Wall vorticity: Thom/ghost-reflection condition (enforces no-slip):
 *       stationary wall: omega = -2 psi_int / h^2
 *       moving lid:      omega = -2 psi_int / h^2 - 2 U / h
 *
 * Cylinder: D2Q9 lattice Boltzmann (BGK), halfway bounce-back on the cylinder,
 *   parabolic inflow (nonequilibrium extrapolation), zero-gradient outflow.
 *
 * No DOM access; runs under node for testing.
 */
(function (global) {
'use strict';

// ------------------------------------------------------------------ FFT
function fftRadix2(re, im) {
  const n = re.length;
  for (let i = 1, j = 0; i < n; i++) {
    let bit = n >> 1;
    for (; j & bit; bit >>= 1) j ^= bit;
    j ^= bit;
    if (i < j) {
      let t = re[i]; re[i] = re[j]; re[j] = t;
      t = im[i]; im[i] = im[j]; im[j] = t;
    }
  }
  for (let len = 2; len <= n; len <<= 1) {
    const half = len >> 1;
    const ang = -2 * Math.PI / len;
    const w1r = Math.cos(ang), w1i = Math.sin(ang);
    for (let i = 0; i < n; i += len) {
      let wr = 1, wi = 0;
      for (let j = 0; j < half; j++) {
        const ur = re[i + j], ui = im[i + j];
        const xr = re[i + j + half], xi = im[i + j + half];
        const vr = xr * wr - xi * wi;
        const vi = xr * wi + xi * wr;
        re[i + j] = ur + vr; im[i + j] = ui + vi;
        re[i + j + half] = ur - vr; im[i + j + half] = ui - vi;
        const nwr = wr * w1r - wi * w1i;
        wi = wr * w1i + wi * w1r; wr = nwr;
      }
    }
  }
}
function isPow2(n) { return (n & (n - 1)) === 0; }

// FFT of arbitrary length via Bluestein (power-of-2 core).
function fftAny(re, im) {
  const L = re.length;
  if (isPow2(L)) { fftRadix2(re, im); return; }
  let M = 1; while (M < 2 * L) M <<= 1;
  const ar = new Float64Array(M), ai = new Float64Array(M);
  const br = new Float64Array(M), bi = new Float64Array(M);
  for (let n = 0; n < L; n++) {
    const a = -Math.PI * ((n * n) % (2 * L)) / L;
    const cr = Math.cos(a), ci = Math.sin(a);
    ar[n] = re[n] * cr - im[n] * ci;
    ai[n] = re[n] * ci + im[n] * cr;
    if (n > 0) { br[n] = cr; bi[n] = -ci; br[M - n] = cr; bi[M - n] = -ci; }
  }
  br[0] = 1;
  fftRadix2(ar, ai); fftRadix2(br, bi);
  for (let k = 0; k < M; k++) {
    const xr = ar[k] * br[k] - ai[k] * bi[k];
    const xi = ar[k] * bi[k] + ai[k] * br[k];
    ar[k] = xr; ai[k] = xi;
  }
  for (let k = 0; k < M; k++) ai[k] = -ai[k];
  fftRadix2(ar, ai);
  const inv = 1 / M;
  for (let k = 0; k < L; k++) {
    const a = -Math.PI * ((k * k) % (2 * L)) / L;
    const cr = Math.cos(a), ci = Math.sin(a);
    const xr = ar[k] * inv, xi = -ai[k] * inv;
    re[k] = xr * cr - xi * ci;
    im[k] = xr * ci + xi * cr;
  }
}

// ------------------------------------------------------------------ DST-I (2D square)
// b[k,l] = sum_mn sin(pi m k/(M+1)) sin(pi n l/(M+1)) a[m,n]
function dst2d(a, M) {
  const L = 2 * (M + 1);
  const zr = new Float64Array(L), zi = new Float64Array(L);
  const b = new Float64Array(M * M);
  for (let j = 0; j < M; j++) {                 // along axis 0 (columns)
    zr.fill(0); zi.fill(0);
    for (let i = 0; i < M; i++) zr[1 + i] = a[i * M + j];
    for (let i = 0; i < M; i++) zr[L - 1 - i] = -a[i * M + j];
    fftAny(zr, zi);
    for (let k = 0; k < M; k++) b[k * M + j] = -zi[1 + k] / 2;
  }
  for (let i = 0; i < M; i++) {                 // along axis 1 (rows)
    zr.fill(0); zi.fill(0);
    for (let j = 0; j < M; j++) zr[1 + j] = b[i * M + j];
    for (let j = 0; j < M; j++) zr[L - 1 - j] = -b[i * M + j];
    fftAny(zr, zi);
    for (let k = 0; k < M; k++) a[i * M + k] = -zi[1 + k] / 2;
  }
  return a;
}
function dst2dInv(a, M) {
  dst2d(a, M);
  const s = 4 / ((M + 1) * (M + 1));
  for (let i = 0; i < a.length; i++) a[i] *= s;
  return a;
}

// ------------------------------------------------------------------ Cavity
function CavitySim(Re, N, opts) {
  opts = opts || {};
  this.N = N; this.h = 1 / (N - 1); this.nu = 1 / Re;
  this.scheme = opts.scheme || 'upwind2';
  const NN = N * N;
  this.om = new Float64Array(NN);
  this.psi = new Float64Array(NN);
  this.u = new Float64Array(NN);
  this.v = new Float64Array(NN);
  this.t = 0; this.nstep = 0; this.steady = false;
  this.U = opts.U !== undefined ? opts.U : 1.0;
  this.convTol = opts.conv_tol || 1e-5;
  this.tMin = opts.t_min || 6;
  this.Tmax = opts.T_max || 60;
  const M = this.M = N - 2;
  this.lam = new Float64Array(M * M);
  for (let k = 1; k <= M; k++) {
    const s2 = Math.sin(k * Math.PI * this.h / 2); const s2s = s2 * s2;
    for (let l = 1; l <= M; l++) {
      const s2l = Math.sin(l * Math.PI * this.h / 2);
      this.lam[(k - 1) * M + (l - 1)] = 4 / (this.h * this.h) * (s2s + s2l * s2l);
    }
  }
  this.omInt = new Float64Array(M * M);
  this.psiInt = new Float64Array(M * M);
  this.omS = new Float64Array(NN);
  this.r1 = new Float64Array(NN);
  this.r2 = new Float64Array(NN);
  this.uPrev = new Float64Array(NN);
  // nodes adjacent to a wall + their wall-neighbour bookkeeping
  this.wallNbr = [];   // list of {idx, wsum-refs}
  for (let i = 1; i < N - 1; i++) {
    for (let j = 1; j < N - 1; j++) {
      const idx = i * N + j;
      const refs = [];
      if (i === 1) refs.push(idx - N);
      if (j === 1) refs.push(idx - 1);
      if (i === N - 2) refs.push(idx + N);
      if (j === N - 2) refs.push(idx + 1);
      if (refs.length) this.wallNbr.push({ idx: idx, refs: refs });
    }
  }
  this.wallOm = new Float64Array(NN); // wall vorticity from previous psi (lagged)
  this._scratch = new Float64Array(NN);
}

CavitySim.prototype.updateVelocities = function () {
  const N = this.N, h = this.h, u = this.u, v = this.v, psi = this.psi;
  for (let i = 1; i < N - 1; i++)
    for (let j = 1; j < N - 1; j++) {
      const idx = i * N + j;
      u[idx] = (psi[idx + 1] - psi[idx - 1]) / (2 * h);
      v[idx] = -(psi[idx + N] - psi[idx - N]) / (2 * h);
    }
  const U = this.U;
  for (let i = 0; i < N; i++) {
    u[i] = 0; v[i] = 0;                          // bottom j=0
    u[i * N + N - 1] = U; v[i * N + N - 1] = 0;  // lid j=N-1
    u[(N - 1) * N + i] = 0; v[(N - 1) * N + i] = 0; // right i=N-1 (v over u)
  }
  for (let j = 0; j < N; j++) {
    u[j * N] = 0; v[j * N] = 0;                  // left i=0
    u[(N - 1) * N + j] = 0; v[(N - 1) * N + j] = 0;
  }
};

CavitySim.prototype.wallOmega = function () {
  const N = this.N, h = this.h, psi = this.psi, om = this.om, w = this.wallOm;
  const NN = N * N;
  for (let j = 1; j < N - 1; j++) {
    om[j] = -2 * psi[N + j] / (h * h);                    // left i=0
    om[(N - 1) * N + j] = -2 * psi[(N - 2) * N + j] / (h * h); // right
  }
  for (let i = 1; i < N - 1; i++) {
    om[i * N] = -2 * psi[i * N + 1] / (h * h);            // bottom j=0
    om[i * N + N - 1] = -2 * psi[i * N + N - 2] / (h * h) - 2 * this.U / h; // lid
  }
  om[0] = 0.5 * (om[1] + om[N]);
  om[N - 1] = 0.5 * (om[N - 2] + om[2 * N - 1]);
  om[(N - 1) * N] = 0.5 * (om[(N - 2) * N] + om[(N - 1) * N + 1]);
  om[NN - 1] = 0.5 * (om[(N - 2) * N + N - 1] + om[(N - 1) * N + N - 2]);
  w.set(om); // wall values for lagged RHS correction
};

CavitySim.prototype.advect = function (omF, out) {
  const N = this.N, h = this.h, u = this.u, v = this.v, nu = this.nu;
  const central = this.scheme === 'central';
  for (let i = 1; i < N - 1; i++) {
    for (let j = 1; j < N - 1; j++) {
      const idx = i * N + j;
      const ux = u[idx], uy = v[idx];
      let omx, omy;
      if (central) {
        omx = (omF[idx + N] - omF[idx - N]) / (2 * h);
        omy = (omF[idx + 1] - omF[idx - 1]) / (2 * h);
      } else {
        const im2 = i > 1 ? idx - 2 * N : idx - N;
        const ip2 = i < N - 2 ? idx + 2 * N : idx + N;
        const jm2 = j > 1 ? idx - 2 : idx - 1;
        const jp2 = j < N - 2 ? idx + 2 : idx + 1;
        if (ux >= 0) omx = (3 * omF[idx] - 4 * omF[idx - N] + omF[im2]) / (2 * h);
        else omx = (-3 * omF[idx] + 4 * omF[idx + N] - omF[ip2]) / (2 * h);
        if (uy >= 0) omy = (3 * omF[idx] - 4 * omF[idx - 1] + omF[jm2]) / (2 * h);
        else omy = (-3 * omF[idx] + 4 * omF[idx + 1] - omF[jp2]) / (2 * h);
      }
      out[idx] = -(ux * omx + uy * omy);
    }
  }
};

// Solve (I - a*L) x = rhs_int spectrally (DST), return into psiInt-style buffer.
// rhs already includes wall corrections.
CavitySim.prototype._solveHelmholtz = function (rhsInt, outInt, a) {
  const M = this.M, lam = this.lam;
  this.omInt.set(rhsInt);
  dst2d(this.omInt, M);
  for (let i = 0; i < M * M; i++) outInt[i] = this.omInt[i] / (1 + a * lam[i]);
  dst2dInv(outInt, M);
};

CavitySim.prototype.step = function () {
  const N = this.N, h = this.h, NN = N * N, M = this.M;
  const om = this.om, omS = this.omS, r1 = this.r1, r2 = this.r2;
  this.uPrev.set(this.u);
  this.updateVelocities();
  let umax = 1e-9;
  for (let k = 0; k < NN; k++) umax = Math.max(umax, Math.abs(this.u[k]), Math.abs(this.v[k]));
  const dt = 0.8 * Math.min(h / umax, 0.05);
  // RK2 advection (advection only)
  this.advect(om, r1);
  for (let k = 0; k < NN; k++) omS[k] = om[k] + dt * r1[k];
  this.advect(omS, r2);
  // mid state
  const omM = this._scratch;
  for (let k = 0; k < NN; k++) omM[k] = om[k] + 0.5 * dt * (r1[k] + r2[k]);
  // CN diffusion with lagged wall correction:
  // (I - a L) om_new = omM + a*L_applied(omM) + a*(wall part)/h^2 ... derive:
  // full Laplacian at interior node uses wall om; spectral solve assumes 0 ghosts.
  const a = this.nu * dt / 2, hh = h * h;
  for (let i = 1; i < N - 1; i++)
    for (let j = 1; j < N - 1; j++) {
      const idx = i * N + j;
      const lap = (omM[idx - N] + omM[idx + N] + omM[idx - 1] + omM[idx + 1] - 4 * omM[idx]) / hh;
      this.omInt[(i - 1) * M + (j - 1)] = omM[idx] + a * lap;
    }
  for (let w = 0; w < this.wallNbr.length; w++) {
    const e = this.wallNbr[w];
    let s = 0;
    for (let r = 0; r < e.refs.length; r++) s += this.wallOm[e.refs[r]];
    this.omInt[(Math.floor(e.idx / N) - 1) * M + (e.idx % N - 1)] += a * s / hh;
  }
  // spectral Helmholtz solve
  const psiInt = this.psiInt;
  this._solveHelmholtz(this.omInt, psiInt, a);
  // write new om interior, then psi = poisson(om)
  for (let i = 0; i < M * M; i++) om[(Math.floor(i / M) + 1) * N + (i % M) + 1] = psiInt[i];
  // poisson for psi: psihat = omhat / lam
  for (let i = 1; i < N - 1; i++)
    for (let j = 1; j < N - 1; j++)
      this.omInt[(i - 1) * M + (j - 1)] = om[i * N + j];
  dst2d(this.omInt, M);
  for (let i = 0; i < M * M; i++) psiInt[i] = this.omInt[i] / this.lam[i];
  dst2dInv(psiInt, M);
  for (let i = 1; i < N - 1; i++)
    for (let j = 1; j < N - 1; j++)
      this.psi[i * N + j] = psiInt[(i - 1) * M + (j - 1)];
  this.wallOmega();
  this.updateVelocities(); // recompute u,v from the NEW psi
  this.t += dt; this.nstep++;
  let dch = 0;
  for (let k = 0; k < NN; k++) dch = Math.max(dch, Math.abs(this.u[k] - this.uPrev[k]));
  if (this.t > this.tMin && dch < this.convTol) this.steady = true;
  if (this.t >= this.Tmax) this.steady = true;
  return dt;
};

function cavitySolve(Re, N, opts) {
  const sim = new CavitySim(Re, N, opts);
  while (!sim.steady) sim.step();
  return sim;
}

// ------------------------------------------------------------------ LBM channel
const EX = [0, 1, 0, -1, 0, 1, -1, -1, 1];
const EY = [0, 0, 1, 0, -1, 1, 1, -1, -1];
const W = [4 / 9, 1 / 9, 1 / 9, 1 / 9, 1 / 9, 1 / 36, 1 / 36, 1 / 36, 1 / 36];
// D2Q9 ordering: 0 rest; 1:(1,0) 2:(0,1) 3:(-1,0) 4:(0,-1); 5:(1,1) 6:(-1,1) 7:(-1,-1) 8:(1,-1)
const OPP9 = [0, 3, 4, 1, 2, 7, 8, 5, 6]; // 1<->3, 2<->4, 5<->7, 6<->8

function LBMSim(Re, opts) {
  opts = opts || {};
  this.Re = Re;
  const Dl = opts.D_lu || 20;                 // lattice diameter
  this.Dl = Dl;
  this.nx = 22 * Dl + 1;
  this.ny = Math.round(4.1 * Dl) + 1;
  this.dx = 2.2 / (this.nx - 1);
  this.dy = 0.41 / (this.ny - 1);
  this.U = 5 / (3 * Dl);                      // mean inflow in LU (U*D = 5/3)
  this.tau = 0.5 + 3 * (this.U * Dl / Re);
  this.omega = 1 / this.tau;
  const nx = this.nx, ny = this.ny, NN = nx * ny;
  this.nx = nx; this.ny = ny;
  this.f = new Float32Array(9 * NN);
  this.f2 = new Float32Array(9 * NN);
  this.rho = new Float64Array(NN);
  this.ux = new Float64Array(NN);
  this.uy = new Float64Array(NN);
  this.solid = new Uint8Array(NN);
  // cylinder: centre (0.2, 0.2), radius 0.05
  const cx = 0.2 / this.dx, cy = 0.2 / this.dy, R = Dl / 2;
  for (let j = 0; j < ny; j++)
    for (let i = 0; i < nx; i++) {
      const d2 = (i - cx) * (i - cx) + (j - cy) * (j - cy);
      if (d2 < R * R) this.solid[j * nx + i] = 1;
    }
  // channel walls: top and bottom rows are no-slip (halfway bounce-back)
  for (let i = 0; i < nx; i++) { this.solid[i] = 1; this.solid[(ny - 1) * nx + i] = 1; }
  this.probeTop = this._nodeAt(0.45, 0.26);
  this.probeBot = this._nodeAt(0.45, 0.14);
  this.dye = new Float32Array(NN);
  this.init();
}

LBMSim.prototype._nodeAt = function (x, y) {
  const i = Math.min(this.nx - 1, Math.max(0, Math.round(x / this.dx)));
  const j = Math.min(this.ny - 1, Math.max(0, Math.round(y / this.dy)));
  return j * this.nx + i;
};

LBMSim.prototype.init = function () {
  const nx = this.nx, ny = this.ny, U = this.U, f = this.f;
  for (let j = 0; j < ny; j++) {
    const yn = j / (ny - 1);
    const u = 6 * U * yn * (1 - yn);
    for (let i = 0; i < nx; i++) {
      const idx = j * nx + i;
      if (this.solid[idx]) continue;
      const ux = u, uy = 0;
      for (let d = 0; d < 9; d++) {
        const cu = EX[d] * ux + EY[d] * uy;
        f[9 * idx + d] = W[d] * (1 + 3 * cu + 4.5 * cu * cu - 1.5 * (ux * ux + uy * uy));
      }
    }
  }
};

LBMSim.prototype.fequality = function (idx, rho, ux, uy, out) {
  const u2 = ux * ux + uy * uy;
  for (let d = 0; d < 9; d++) {
    const cu = EX[d] * ux + EY[d] * uy;
    out[d] = W[d] * rho * (1 + 3 * cu + 4.5 * cu * cu - 1.5 * u2);
  }
};

LBMSim.prototype.moments = function () {
  const nx = this.nx, ny = this.ny, f = this.f;
  for (let idx = 0; idx < nx * ny; idx++) {
    if (this.solid[idx]) { this.rho[idx] = 1; this.ux[idx] = 0; this.uy[idx] = 0; continue; }
    let r = 0, mx = 0, my = 0;
    for (let d = 0; d < 9; d++) {
      const fd = f[9 * idx + d];
      r += fd; mx += fd * EX[d]; my += fd * EY[d];
    }
    this.rho[idx] = r; this.ux[idx] = mx / r; this.uy[idx] = my / r;
  }
};

const _feq = new Float64Array(9);
LBMSim.prototype.collide = function () {
  const nx = this.nx, ny = this.ny, f = this.f, om = this.omega;
  for (let idx = 0; idx < nx * ny; idx++) {
    if (this.solid[idx]) continue;
    const r = this.rho[idx], ux = this.ux[idx], uy = this.uy[idx];
    this.fequality(idx, r, ux, uy, _feq);
    for (let d = 0; d < 9; d++) f[9 * idx + d] += om * (_feq[d] - f[9 * idx + d]);
  }
};

LBMSim.prototype.boundary = function () {
  const nx = this.nx, ny = this.ny, f = this.f, U = this.U;
  // inlet (i=0): nonequilibrium extrapolation + parabolic profile
  const feq1 = new Float64Array(9), feq0 = new Float64Array(9);
  for (let j = 1; j < ny - 1; j++) {
    const i1 = j * nx + 1, i2 = j * nx + 2, i0 = j * nx;
    if (this.solid[i1]) continue;
    let r1 = 0, m1x = 0, m1y = 0;
    for (let d = 0; d < 9; d++) { const fd = f[9 * i1 + d]; r1 += fd; m1x += fd * EX[d]; m1y += fd * EY[d]; }
    const ux1 = m1x / r1, uy1 = m1y / r1;
    this.fequality(i1, r1, ux1, uy1, feq1);
    let r2 = 0; for (let d = 0; d < 9; d++) r2 += f[9 * i2 + d];
    let r0 = 2 * r1 - r2;
    if (!(r0 > 0.2 && r0 < 2)) r0 = r1;
    const yn = j / (ny - 1);
    const u0 = 6 * U * yn * (1 - yn);
    this.fequality(i0, r0, u0, 0, feq0);
    for (let d = 0; d < 9; d++) f[9 * i0 + d] = feq0[d] + (f[9 * i1 + d] - feq1[d]);
  }
  // outflow (i=nx-1): zero gradient
  for (let j = 1; j < ny - 1; j++) {
    const iO = j * nx + (nx - 1), iN = j * nx + (nx - 2);
    for (let d = 0; d < 9; d++) f[9 * iO + d] = f[9 * iN + d];
  }
};

LBMSim.prototype.stream = function () {
  const nx = this.nx, ny = this.ny, f = this.f, f2 = this.f2, solid = this.solid;
  f2.set(f);
  for (let j = 1; j < ny - 1; j++) {
    for (let i = 0; i < nx; i++) {
      const idx = j * nx + i;
      if (solid[idx]) continue;
      for (let d = 0; d < 9; d++) {
        const ii = i + EX[d], jj = j + EY[d];
        if (ii < 0 || ii >= nx || jj < 0 || jj >= ny) continue; // handled by BC
        const y = jj * nx + ii;
        if (solid[y]) { f2[9 * idx + OPP9[d]] = f[9 * idx + d]; } // bounce back at link midpoint
        else f2[9 * y + d] = f[9 * idx + d];
      }
    }
  }
  const t = this.f; this.f = this.f2; this.f2 = t;
};

LBMSim.prototype.stir = function (x, y, dx, dy, rad) {
  // velocity kick + dye injection around physical point (x,y)
  const nx = this.nx, ny = this.ny;
  const ci = x / this.dx, cj = y / this.dy;
  const r2 = rad * rad;
  const i0 = Math.max(1, Math.floor(ci - rad)), i1 = Math.min(nx - 2, Math.ceil(ci + rad));
  const j0 = Math.max(1, Math.floor(cj - rad)), j1 = Math.min(ny - 2, Math.ceil(cj + rad));
  for (let j = j0; j <= j1; j++)
    for (let i = i0; i <= i1; i++) {
      const idx = j * nx + i;
      if (this.solid[idx]) continue;
      const d2 = (i - ci) * (i - ci) + (j - cj) * (j - cj);
      if (d2 > r2) continue;
      const g = Math.exp(-d2 / r2 * 3);
      const f = this.f;
      for (let d = 0; d < 9; d++) f[9 * idx + d] += 3 * W[d] * (EX[d] * dx + EY[d] * dy) * g;
      this.dye[idx] = Math.min(1, this.dye[idx] + g * 0.5);
    }
};

LBMSim.prototype.advectDye = function (steps) {
  // semi-Lagrangian dye advection over `steps` lattice steps
  const nx = this.nx, ny = this.ny, dye = this.dye;
  const nd = new Float32Array(nx * ny);
  for (let j = 1; j < ny - 1; j++)
    for (let i = 1; i < nx - 1; i++) {
      const idx = j * nx + i;
      if (this.solid[idx]) { nd[idx] = 0; continue; }
      let x = i - this.ux[idx] * steps, y = j - this.uy[idx] * steps;
      x = Math.min(nx - 1.001, Math.max(0, x)); y = Math.min(ny - 1.001, Math.max(0, y));
      const i0 = Math.floor(x), j0 = Math.floor(y);
      const fx = x - i0, fy = y - j0;
      const a00 = dye[j0 * nx + i0], a10 = dye[j0 * nx + i0 + 1];
      const a01 = dye[(j0 + 1) * nx + i0], a11 = dye[(j0 + 1) * nx + i0 + 1];
      nd[idx] = (a00 * (1 - fx) + a10 * fx) * (1 - fy) + (a01 * (1 - fx) + a11 * fx) * fy;
    }
  // decay + copy
  for (let k = 0; k < nd.length; k++) this.dye[k] = nd[k] * 0.999;
};

LBMSim.prototype.step = function () {
  this.moments();
  this.collide();
  this.boundary();
  this.stream();
};

function spectrumPeak(sig, fMin, fMax) {
  const n = sig.length;
  // remove mean
  let m = 0; for (let k = 0; k < n; k++) m += sig[k]; m /= n;
  const re = new Float64Array(n), im = new Float64Array(n);
  // Hann window
  for (let k = 0; k < n; k++) {
    const w = 0.5 - 0.5 * Math.cos(2 * Math.PI * k / (n - 1));
    re[k] = (sig[k] - m) * w;
  }
  fftRadix2(re, im); // n power of two
  let best = -1, bestK = -1;
  const kLo = Math.max(1, Math.ceil(fMin * n)), kHi = Math.min(n / 2, Math.floor(fMax * n));
  for (let k = kLo; k <= kHi; k++) {
    const a = re[k] * re[k] + im[k] * im[k];
    if (a > best) { best = a; bestK = k; }
  }
  if (bestK < 1 || bestK >= n / 2) return null;
  // parabolic interpolation
  const y0 = Math.log(re[bestK - 1] * re[bestK - 1] + im[bestK - 1] * im[bestK - 1] + 1e-300);
  const y1 = Math.log(best + 1e-300);
  const y2 = Math.log(re[bestK + 1] * re[bestK + 1] + im[bestK + 1] * im[bestK + 1] + 1e-300);
  const denom = y0 - 2 * y1 + y2;
  let p = 0;
  if (Math.abs(denom) > 1e-12) p = 0.5 * (y0 - y2) / denom;
  const fLattice = (bestK + p) / n; // cycles per sample (sample = step)
  // amplitude estimate
  let amp = 0; for (let k = 0; k < n; k++) amp += Math.abs(sig[k] - m); amp /= n;
  return { f: fLattice, amp: amp, peak: Math.sqrt(best) };
}

global.FluidCore = {
  fftRadix2, fftAny, dst2d, dst2dInv,
  CavitySim, cavitySolve,
  LBMSim, spectrumPeak,
};
})(typeof window !== 'undefined' ? window : globalThis);