// Droppie app: three.js scene, rendering and interaction around DroppieSim.
// Globals: THREE (from vendored three.module.min.js), DroppieSim + constants.
(function () {
  'use strict';
  const { DroppieSim, DT, TABLE, POOL, STOOL, BUCKET } = window.__droppieSim;

  // ------------------------------------------------------------- renderer
  const canvas = document.getElementById('c');
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(window.innerWidth, window.innerHeight);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x2a2e35);
  scene.fog = new THREE.Fog(0x2a2e35, 2.2, 4.5);

  const camera = new THREE.PerspectiveCamera(42, window.innerWidth / window.innerHeight, 0.01, 20);

  // ------------------------------------------------------------- environment (for refraction)
  {
    const env = new THREE.Scene();
    const grad = (() => {
      const cv = document.createElement('canvas');
      cv.width = 16; cv.height = 128;
      const g = cv.getContext('2d');
      const gr = g.createLinearGradient(0, 0, 0, 128);
      gr.addColorStop(0, '#cfe8ff'); gr.addColorStop(0.55, '#8fa8c0'); gr.addColorStop(1, '#4a4440');
      g.fillStyle = gr; g.fillRect(0, 0, 16, 128);
      return new THREE.CanvasTexture(cv);
    })();
    const sky = new THREE.Mesh(new THREE.SphereGeometry(8, 16, 16),
      new THREE.MeshBasicMaterial({ map: grad, side: THREE.BackSide }));
    env.add(sky);
    const lightPanel = (w, h, x, y, z, intensity) => {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h),
        new THREE.MeshBasicMaterial({ color: new THREE.Color(intensity, intensity, intensity) }));
      m.position.set(x, y, z); m.lookAt(0, 0, 0); env.add(m);
    };
    lightPanel(3, 1.4, 2.5, 3.5, 1.5, 6);
    lightPanel(1.2, 2.5, -3, 1.6, -2, 2.2);
    const pmrem = new THREE.PMREMGenerator(renderer);
    scene.environment = pmrem.fromScene(env, 0.04).texture;
    pmrem.dispose();
  }

  // ------------------------------------------------------------- lights
  const hemi = new THREE.HemisphereLight(0xbfd4e8, 0x54452f, 0.75);
  scene.add(hemi);
  const sun = new THREE.DirectionalLight(0xfff2dd, 2.4);
  sun.position.set(0.55, 1.1, 0.45);
  sun.castShadow = true;
  sun.shadow.mapSize.set(1024, 1024);
  sun.shadow.camera.left = -0.8; sun.shadow.camera.right = 0.8;
  sun.shadow.camera.top = 0.8; sun.shadow.camera.bottom = -0.8;
  sun.shadow.camera.near = 0.1; sun.shadow.camera.far = 3;
  sun.shadow.bias = -0.0004;
  sun.shadow.radius = 4;
  scene.add(sun);
  const fill = new THREE.DirectionalLight(0x9db8d8, 0.5);
  fill.position.set(-0.7, 0.5, -0.6);
  scene.add(fill);

  // ------------------------------------------------------------- wood texture
  function woodTexture(base, dark, planks) {
    const cv = document.createElement('canvas');
    cv.width = 512; cv.height = 512;
    const g = cv.getContext('2d');
    g.fillStyle = base; g.fillRect(0, 0, 512, 512);
    let seed = 7;
    const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    const ph = 512 / planks;
    for (let p = 0; p < planks; p++) {
      const y0 = p * ph;
      g.fillStyle = `rgba(0,0,0,${0.04 + rnd() * 0.05})`;
      g.fillRect(0, y0, 512, ph);
      for (let i = 0; i < 26; i++) {
        const y = y0 + rnd() * ph;
        g.strokeStyle = `rgba(${dark},${0.05 + rnd() * 0.10})`;
        g.lineWidth = 0.6 + rnd() * 1.6;
        g.beginPath();
        g.moveTo(0, y);
        for (let x = 0; x <= 512; x += 32) g.lineTo(x, y + Math.sin(x * 0.02 + rnd() * 6) * 2.4);
        g.stroke();
      }
      g.strokeStyle = 'rgba(0,0,0,0.35)'; g.lineWidth = 2;
      g.beginPath(); g.moveTo(0, y0); g.lineTo(512, y0); g.stroke();
    }
    const tex = new THREE.CanvasTexture(cv);
    tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
    tex.colorSpace = THREE.SRGBColorSpace;
    return tex;
  }

  // ------------------------------------------------------------- table
  const woodMat = new THREE.MeshStandardMaterial({ map: woodTexture('#8a5a33', '60,35,15', 6), roughness: 0.62, metalness: 0.0 });
  const woodDark = new THREE.MeshStandardMaterial({ map: woodTexture('#6e4526', '45,26,10', 3), roughness: 0.7 });

  const tableGroup = new THREE.Group();
  scene.add(tableGroup);
  {
    // tabletop as 4 slabs around the pool opening
    const t = TABLE.thickness;
    const px0 = POOL.cx - POOL.hx, px1 = POOL.cx + POOL.hx;
    const pz0 = POOL.cz - POOL.hz, pz1 = POOL.cz + POOL.hz;
    const x0 = -TABLE.halfX, x1 = TABLE.halfX, z0 = -TABLE.halfZ, z1 = TABLE.halfZ;
    const slabs = [
      [x0, px0, z0, z1],           // left of pool (full z)
      [px1, x1, z0, z1],           // right of pool
      [px0, px1, z0, pz0],         // front strip
      [px0, px1, pz1, z1],         // back strip
    ];
    for (const [ax, bx, az, bz] of slabs) {
      const w = bx - ax, d = bz - az;
      const m = new THREE.Mesh(new THREE.BoxGeometry(w, t, d), woodMat);
      m.position.set((ax + bx) / 2, -t / 2, (az + bz) / 2);
      m.receiveShadow = true; m.castShadow = true;
      tableGroup.add(m);
    }
    // legs
    const legGeo = new THREE.CylinderGeometry(TABLE.legR, TABLE.legR * 0.8, 0.55, 10);
    for (const [lx, lz] of [[x0 + 0.09, z0 + 0.09], [x1 - 0.09, z0 + 0.09], [x0 + 0.09, z1 - 0.09], [x1 - 0.09, z1 - 0.09]]) {
      const leg = new THREE.Mesh(legGeo, woodDark);
      leg.position.set(lx, -t - 0.275, lz);
      leg.castShadow = true;
      tableGroup.add(leg);
    }
    // pool basin
    const basinMat = new THREE.MeshStandardMaterial({ color: 0x3f6d7a, roughness: 0.35, metalness: 0.1 });
    const floor = new THREE.Mesh(new THREE.BoxGeometry(POOL.hx * 2 + 0.02, 0.008, POOL.hz * 2 + 0.02), basinMat);
    floor.position.set(POOL.cx, -POOL.depth - 0.004, POOL.cz);
    floor.receiveShadow = true;
    tableGroup.add(floor);
    const wallGeoX = new THREE.BoxGeometry(0.01, POOL.depth, POOL.hz * 2 + 0.02);
    const wallGeoZ = new THREE.BoxGeometry(POOL.hx * 2 + 0.02, POOL.depth, 0.01);
    for (const [geo, x, z] of [[wallGeoX, px0 - 0.005, POOL.cz], [wallGeoX, px1 + 0.005, POOL.cz],
      [wallGeoZ, POOL.cx, pz0 - 0.005], [wallGeoZ, POOL.cx, pz1 + 0.005]]) {
      const w = new THREE.Mesh(geo, basinMat);
      w.position.set(x, -POOL.depth / 2 - 0.002, z);
      w.receiveShadow = true;
      tableGroup.add(w);
    }
  }

  // ------------------------------------------------------------- pool water (ripples)
  const ripGeo = new THREE.PlaneGeometry(POOL.hx * 2 - 0.004, POOL.hz * 2 - 0.004, 25, 17);
  ripGeo.rotateX(-Math.PI / 2);
  const ripBase = ripGeo.attributes.position.array.slice();
  const ripMat = new THREE.MeshPhysicalMaterial({
    color: 0x18688a, transmission: 0.65, thickness: 0.02, roughness: 0.05,
    transparent: true, opacity: 0.72, metalness: 0, ior: 1.33,
  });
  const ripMesh = new THREE.Mesh(ripGeo, ripMat);
  ripMesh.position.set(POOL.cx, POOL.waterY, POOL.cz);
  ripMesh.receiveShadow = true;
  scene.add(ripMesh);

  // ------------------------------------------------------------- stool
  {
    const g = new THREE.Group();
    const seat = new THREE.Mesh(new THREE.CylinderGeometry(STOOL.seatR, STOOL.seatR, 0.016, 20), woodMat);
    seat.position.y = STOOL.seatY;
    seat.castShadow = true; seat.receiveShadow = true;
    g.add(seat);
    const legGeo = new THREE.CylinderGeometry(STOOL.legR, STOOL.legR, STOOL.seatY, 8);
    for (let i = 0; i < 3; i++) {
      const a = i * Math.PI * 2 / 3 + 0.5;
      const leg = new THREE.Mesh(legGeo, woodDark);
      leg.position.set(Math.cos(a) * STOOL.seatR * 0.62, STOOL.seatY / 2, Math.sin(a) * STOOL.seatR * 0.62);
      leg.rotation.z = Math.cos(a) * 0.12;
      leg.rotation.x = -Math.sin(a) * 0.12;
      leg.castShadow = true;
      g.add(leg);
    }
    g.position.set(STOOL.cx, 0, STOOL.cz);
    scene.add(g);
  }

  // ------------------------------------------------------------- bucket
  const bucketGroup = new THREE.Group();
  bucketGroup.position.set(STOOL.cx, BUCKET.pivotY, STOOL.cz);
  scene.add(bucketGroup);
  const tipDir = Math.atan2(POOL.cz - STOOL.cz, POOL.cx - STOOL.cx);
  const bucketMeshes = {};
  {
    const metal = new THREE.MeshStandardMaterial({ color: 0x6f7a85, roughness: 0.42, metalness: 0.8 });
    const body = new THREE.Mesh(new THREE.CylinderGeometry(BUCKET.r, BUCKET.r * 0.82, BUCKET.h, 20, 1, true), metal);
    body.position.y = BUCKET.h / 2;
    body.castShadow = true;
    bucketGroup.add(body);
    const bottom = new THREE.Mesh(new THREE.CircleGeometry(BUCKET.r * 0.82, 20), metal);
    bottom.rotation.x = -Math.PI / 2;
    bottom.position.y = 0.001;
    bucketGroup.add(bottom);
    const rim = new THREE.Mesh(new THREE.TorusGeometry(BUCKET.r, 0.0035, 8, 24), metal);
    rim.rotation.x = Math.PI / 2;
    rim.position.y = BUCKET.h;
    bucketGroup.add(rim);
    const handle = new THREE.Mesh(new THREE.TorusGeometry(BUCKET.r * 0.98, 0.0022, 6, 20, Math.PI), metal);
    handle.position.y = BUCKET.h;
    handle.rotation.y = -tipDir;
    bucketGroup.add(handle);
    const water = new THREE.Mesh(new THREE.CircleGeometry(BUCKET.r * 0.94, 20),
      new THREE.MeshPhysicalMaterial({ color: 0x3fa8d8, transmission: 0.55, roughness: 0.1, transparent: true, opacity: 0.95 }));
    water.rotation.x = -Math.PI / 2;
    bucketGroup.add(water);
    bucketMeshes.water = water;
    bucketGroup.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  }

  // ------------------------------------------------------------- droppie mesh
  const sim = new DroppieSim();
  const NV = sim.nv;
  const dropGeo = new THREE.BufferGeometry();
  const posAttr = new THREE.BufferAttribute(new Float32Array(NV * 3), 3);
  posAttr.setUsage(THREE.DynamicDrawUsage);
  dropGeo.setAttribute('position', posAttr);
  dropGeo.setIndex(sim.faces.flat());

  const dropMat = new THREE.MeshPhysicalMaterial({
    color: 0xffffff,
    transmission: 1.0,
    thickness: 0.05,
    roughness: 0.04,
    ior: 1.33,
    attenuationColor: new THREE.Color(0x2fa8d8),
    attenuationDistance: 0.06,
    clearcoat: 1.0,
    clearcoatRoughness: 0.05,
    envMapIntensity: 1.6,
    specularIntensity: 1.0,
  });
  const dropMesh = new THREE.Mesh(dropGeo, dropMat);
  dropMesh.castShadow = true;
  scene.add(dropMesh);

  // bright rim (fresnel, additive) so the drop reads as water at any angle
  const rimMat = new THREE.ShaderMaterial({
    transparent: true,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
    uniforms: { uColor: { value: new THREE.Color(0x9fdcff) } },
    vertexShader: `
      varying vec3 vN; varying vec3 vV;
      void main(){
        vec4 wp = modelMatrix * vec4(position,1.0);
        vN = normalize(mat3(modelMatrix) * normal);
        vV = normalize(cameraPosition - wp.xyz);
        gl_Position = projectionMatrix * viewMatrix * wp;
      }`,
    fragmentShader: `
      uniform vec3 uColor; varying vec3 vN; varying vec3 vV;
      void main(){
        float f = pow(1.0 - abs(dot(normalize(vN), normalize(vV))), 2.6);
        gl_FragColor = vec4(uColor * f * 1.1, f * 0.85);
      }`,
  });
  const rimMesh = new THREE.Mesh(dropGeo, rimMat);
  rimMesh.scale.setScalar(1.003);
  scene.add(rimMesh);

  // contact shadow blob
  const blobTex = (() => {
    const cv = document.createElement('canvas');
    cv.width = cv.height = 128;
    const g = cv.getContext('2d');
    const gr = g.createRadialGradient(64, 64, 4, 64, 64, 62);
    gr.addColorStop(0, 'rgba(0,0,0,0.55)');
    gr.addColorStop(0.6, 'rgba(0,0,0,0.22)');
    gr.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
    return new THREE.CanvasTexture(cv);
  })();
  const blob = new THREE.Mesh(new THREE.PlaneGeometry(1, 1),
    new THREE.MeshBasicMaterial({ map: blobTex, transparent: true, depthWrite: false }));
  blob.rotation.x = -Math.PI / 2;
  scene.add(blob);

  // ------------------------------------------------------------- splash droplets & stream (instanced)
  const MAXD = 300;
  const dropInst = new THREE.InstancedMesh(
    new THREE.SphereGeometry(1, 6, 5),
    new THREE.MeshStandardMaterial({ color: 0x8fd0ea, roughness: 0.25, metalness: 0.05, transparent: true, opacity: 0.9 }),
    MAXD);
  dropInst.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  dropInst.count = 0;
  dropInst.frustumCulled = false; // instances move; cached bounding sphere would cull them
  scene.add(dropInst);
  const streamInst = new THREE.InstancedMesh(
    new THREE.SphereGeometry(1, 6, 5),
    new THREE.MeshStandardMaterial({ color: 0x8fd0ea, roughness: 0.25, metalness: 0.05, transparent: true, opacity: 0.9 }),
    160);
  streamInst.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  streamInst.count = 0;
  streamInst.frustumCulled = false;
  scene.add(streamInst);
  const _m = new THREE.Matrix4();

  // ------------------------------------------------------------- camera orbit (hand-rolled)
  const orbit = { theta: 0.62, phi: 1.10, dist: 0.78, target: new THREE.Vector3(0.0, 0.03, 0.04) };
  function applyCamera() {
    orbit.phi = Math.max(0.18, Math.min(1.45, orbit.phi));
    orbit.dist = Math.max(0.25, Math.min(2.2, orbit.dist));
    const sp = Math.sin(orbit.phi), cp = Math.cos(orbit.phi);
    camera.position.set(
      orbit.target.x + orbit.dist * sp * Math.sin(orbit.theta),
      orbit.target.y + orbit.dist * cp,
      orbit.target.z + orbit.dist * sp * Math.cos(orbit.theta));
    camera.lookAt(orbit.target);
  }
  applyCamera();

  // ------------------------------------------------------------- interaction
  const ray = new THREE.Raycaster();
  const ndc = new THREE.Vector2();
  let mode = null; // 'orbit' | 'droppie'
  let downPos = null, downTime = 0, lastPos = null;
  let autoRun = true; // simulation advances by itself until a test hook is used

  function setNdc(e) {
    ndc.set((e.clientX / window.innerWidth) * 2 - 1, -(e.clientY / window.innerHeight) * 2 + 1);
  }
  function pickDroppie(e) {
    setNdc(e);
    ray.setFromCamera(ndc, camera);
    const hits = ray.intersectObject(dropMesh, false);
    return hits.length ? hits[0] : null;
  }
  function pickBucket(e) {
    setNdc(e);
    ray.setFromCamera(ndc, camera);
    const hits = ray.intersectObjects(bucketGroup.children, false);
    return hits.length ? hits[0] : null;
  }

  canvas.addEventListener('pointerdown', (e) => {
    try { canvas.setPointerCapture(e.pointerId); } catch (_) { /* synthetic pointers may not be capturable */ }
    downPos = [e.clientX, e.clientY];
    downTime = performance.now();
    lastPos = [e.clientX, e.clientY];
    autoRun = true; // user interaction resumes the on-screen animation
    const hit = pickDroppie(e);
    if (hit) {
      mode = 'droppie';
      sim.grabAt(hit.point.x, hit.point.y, hit.point.z);
    } else if (pickBucket(e)) {
      mode = null;
      sim.tapBucket();
    } else {
      mode = 'orbit';
    }
  });
  canvas.addEventListener('pointermove', (e) => {
    if (!mode) return;
    if (mode === 'orbit') {
      const dx = e.clientX - lastPos[0], dy = e.clientY - lastPos[1];
      orbit.theta -= dx * 0.006;
      orbit.phi -= dy * 0.006;
      applyCamera();
    } else if (mode === 'droppie') {
      // drag on a camera-facing plane through the current grab point
      setNdc(e);
      ray.setFromCamera(ndc, camera);
      const g = sim.grab;
      if (g) {
        const plane = new THREE.Plane().setFromNormalAndCoplanarPoint(
          camera.getWorldDirection(new THREE.Vector3()).negate(),
          new THREE.Vector3(g.target[0], g.target[1], g.target[2]));
        const pt = new THREE.Vector3();
        if (ray.ray.intersectPlane(plane, pt)) sim.dragTo(pt.x, pt.y, pt.z);
      }
    }
    lastPos = [e.clientX, e.clientY];
  });
  canvas.addEventListener('pointerup', (e) => {
    if (mode === 'droppie') {
      const quick = performance.now() - downTime < 220 &&
        Math.hypot(e.clientX - downPos[0], e.clientY - downPos[1]) < 6;
      sim.release();
      if (quick) sim.hop(); // a tap makes it hop
    }
    mode = null;
  });
  canvas.addEventListener('wheel', (e) => {
    orbit.dist *= 1 + Math.sign(e.deltaY) * 0.08;
    applyCamera();
    e.preventDefault();
  }, { passive: false });
  window.addEventListener('keydown', (e) => {
    if (e.code === 'Space') { autoRun = true; sim.hop(); e.preventDefault(); }
  });
  document.getElementById('reset').addEventListener('click', () => {
    sim.reset();
    autoRun = true;
  });

  // ------------------------------------------------------------- test hooks
  window.__droppie = {
    reset() { autoRun = false; sim.reset(); },
    step(n) { autoRun = false; for (let i = 0; i < n; i++) sim.step(); },
    hop() { autoRun = false; sim.hop(); },
    grab(x, y, z) { autoRun = false; sim.grabAt(x, y, z); },
    drag(x, y, z) { autoRun = false; sim.dragTo(x, y, z); },
    release() { autoRun = false; sim.release(); },
    tipBucket() { autoRun = false; sim.tapBucket(); },
    surface() { return sim.surface(); },
    pick(x, y) {
      ndc.set((x / window.innerWidth) * 2 - 1, -(y / window.innerHeight) * 2 + 1);
      ray.setFromCamera(ndc, camera);
      const hits = ray.intersectObject(dropMesh, false);
      return { innerW: window.innerWidth, innerH: window.innerHeight,
        dropHit: hits.length ? hits[0].point.toArray() : null,
        meshVisible: dropMesh.visible, hasBS: !!dropMesh.geometry.boundingSphere };
    },
    project(x, y, z) {
      const v = new THREE.Vector3(x, y, z).project(camera);
      return [(v.x + 1) / 2 * window.innerWidth, (1 - v.y) / 2 * window.innerHeight];
    },
    debugInfo() {
      return { streamLen: sim.stream.length, dropLen: sim.droplets.length,
        bucketAngle: sim.bucketAngle, bucketWater: sim.bucketWater,
        streamCount: streamInst.count, dropCount: dropInst.count,
        centroid: sim.centroid(), bucketState: sim.bucketState, autoRun: autoRun,
        firstStream: sim.stream[0] ? [sim.stream[0].x, sim.stream[0].y, sim.stream[0].z] : null };
    },
  };

  // ------------------------------------------------------------- per-frame sync
  function syncMeshes() {
    const p = sim.pos;
    posAttr.array.set(p);
    posAttr.needsUpdate = true;
    dropGeo.computeVertexNormals();
    dropGeo.computeBoundingSphere();

    // ripples
    const rp = ripGeo.attributes.position;
    for (let i = 0; i < rp.count; i++) {
      const x = ripBase[i * 3], z = ripBase[i * 3 + 2];
      const u = Math.round(((x + POOL.hx) / (2 * POOL.hx)) * (sim.ripN - 1));
      const v = Math.round(((z + POOL.hz) / (2 * POOL.hz)) * (sim.ripM - 1));
      rp.array[i * 3 + 1] = sim.ripH[v * sim.ripN + u] * 0.8;
    }
    rp.needsUpdate = true;
    ripGeo.computeVertexNormals();

    // bucket: tip toward the pool, sliding over the stool edge as it pours
    bucketGroup.rotation.set(0, 0, 0);
    bucketGroup.rotateOnWorldAxis(new THREE.Vector3(Math.sin(tipDir), 0, -Math.cos(tipDir)), sim.bucketAngle);
    const tipT = Math.min(1, sim.bucketAngle / 1.95);
    const slide = tipT * tipT * (3 - 2 * tipT) * 0.03;
    bucketGroup.position.set(STOOL.cx + Math.cos(tipDir) * slide, BUCKET.pivotY + slide * 0.15 - tipT * 0.022, STOOL.cz + Math.sin(tipDir) * slide);
    const w = sim.bucketWater;
    bucketMeshes.water.position.y = 0.006 + w * (BUCKET.h - 0.014);
    bucketMeshes.water.scale.setScalar(0.7 + 0.3 * w);
    bucketMeshes.water.visible = w > 0.02 && sim.bucketAngle < 0.9; // hide once tipped (it would poke through the seat)

    // splash droplets
    let n = 0;
    for (const d of sim.droplets) {
      if (n >= MAXD) break;
      const s = d.r * (0.5 + 0.5 * Math.min(1, d.life));
      _m.makeScale(s, s, s);
      _m.setPosition(d.x, d.y, d.z);
      dropInst.setMatrixAt(n++, _m);
    }
    dropInst.count = n;
    dropInst.instanceMatrix.needsUpdate = true;

    n = 0;
    for (const s of sim.stream) {
      if (n >= 160) break;
      _m.makeScale(0.0028, 0.0028, 0.005);
      _m.setPosition(s.x, s.y, s.z);
      streamInst.setMatrixAt(n++, _m);
    }
    streamInst.count = n;
    streamInst.instanceMatrix.needsUpdate = true;

    // contact shadow
    const c = sim.centroid();
    const inPool = Math.abs(c[0] - POOL.cx) < POOL.hx && Math.abs(c[2] - POOL.cz) < POOL.hz;
    const surfY = inPool ? POOL.waterY : 0;
    const hgt = Math.max(0, c[1] - 0.025 - surfY);
    const spread = 1 + hgt * 14;
    blob.position.set(c[0], surfY + 0.0012, c[2]);
    blob.scale.setScalar(0.075 * spread);
    blob.material.opacity = Math.max(0, 0.9 - hgt * 9);
    blob.visible = blob.material.opacity > 0.02;
  }

  // ------------------------------------------------------------- main loop
  let last = performance.now();
  let acc = 0;
  function frame(now) {
    requestAnimationFrame(frame);
    let dt = Math.min(0.05, (now - last) / 1000);
    last = now;
    if (autoRun) {
      acc += dt;
      let steps = 0;
      while (acc >= DT && steps < 16) { sim.step(); acc -= DT; steps++; }
      if (steps === 16) acc = 0;
    }
    syncMeshes();
    renderer.render(scene, camera);
  }
  requestAnimationFrame(frame);

  window.addEventListener('resize', () => {
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
  });
})();