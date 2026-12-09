// Dependency-free playback of qwenscaler v1 and v2 scenes.
export async function loadScene(url, options) {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`Cannot load scene (${response.status})`);
  return createPlayer(await response.json(), options);
}

export function createPlayer(scene, { loop = true } = {}) {
  const { frames, clip, people } = scene;
  if (![1, 2].includes(scene.version) || !frames?.length || !(clip?.duration > 0)) {
    throw new TypeError("Expected a qwenscaler v1 or v2 scene");
  }
  const { duration } = clip;
  const defaultPerson = Object.keys(people)[0];

  function framePair(seconds) {
    if (!Number.isFinite(seconds)) throw new TypeError("Expected finite clip time in seconds");
    let t = Math.min(duration, Math.max(0, seconds));
    if (loop) {
      t = seconds % duration;
      if (t < 0) t += duration;
    }

    let low = 0;
    let high = frames.length;
    while (high - low > 1) {
      const mid = Math.floor((low + high) / 2);
      if (frames[mid].t <= t + 1e-9) low = mid;
      else high = mid;
    }
    const first = frames[low];
    const next = frames[low + 1];
    if (!next || first.shot !== next.shot || t <= first.t) return [first, null, 0];
    return [first, next, (t - first.t) / (next.t - first.t)];
  }

  function read(seconds, person, select, interpolate) {
    const [first, next, weight] = framePair(seconds);
    const a = select(first.people[person]);
    if (!a) return null;
    const b = next && select(next.people[person]);
    return b ? interpolate(a, b, weight) : a;
  }

  const mix = (a, b, t) => a + (b - a) * t;
  const arrayMix = (a, b, t) => a.map((value, i) => mix(value, b[i], t));
  const objectMix = (a, b, t) => Object.fromEntries(Object.entries(a).map(([key, value]) => [
    key, Array.isArray(value) ? arrayMix(value, b[key], t) : mix(value, b[key], t),
  ]));
  const angleMix = (a, b, t) => Object.fromEntries(Object.entries(a).map(([key, value]) => [
    key, value + ((((b[key] - value + 180) % 360) + 360) % 360 - 180) * t,
  ]));

  return {
    duration,
    cameraAt(t) {
      const [first, next, weight] = framePair(t);
      const a = first.camera;
      if (!a || a.anchored === false) return null;
      const b = next?.camera;
      const interpolate = b && b.anchored !== false;
      const motion = interpolate ? objectMix(
        { pan_x: a.pan_x, pan_y: a.pan_y, zoom: a.zoom },
        { pan_x: b.pan_x, pan_y: b.pan_y, zoom: b.zoom },
        weight,
      ) : a;
      const roll = interpolate ? angleMix({ roll: a.roll }, { roll: b.roll }, weight).roll : a.roll;
      return {
        offset: { x: -motion.pan_x / clip.width, y: motion.pan_y / clip.height },
        fovScale: 1 / motion.zoom,
        roll: roll * Math.PI / 180,
      };
    },
    faceAt(t, person = defaultPerson) {
      const face = read(t, person, sample => sample?.face?.kit, objectMix);
      return face && { ...face, look: [...face.look] };
    },
    headAt(t, person = defaultPerson) {
      const head = read(t, person, sample => sample?.face?.head, angleMix);
      return head && Object.fromEntries(Object.entries(head).map(([key, degrees]) => [key, degrees * Math.PI / 180]));
    },
    poseAt(t, person = defaultPerson) {
      const joints = read(t, person, sample => sample?.pose?.joints,
        (a, b, weight) => a.map((joint, i) => arrayMix(joint, b[i], weight)));
      return joints && joints.map(joint => [...joint]);
    },
  };
}
