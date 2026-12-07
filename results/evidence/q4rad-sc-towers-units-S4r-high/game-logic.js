/* Tower defense core logic — pure, deterministic, no DOM/THREE.
 * Exposed as global TDLogic (browser) or module.exports (node). */
(function (g) {
  'use strict';

  var STEP = 1 / 60;
  var WIN_WAVES = 12;
  var START_GOLD = 120;
  var START_LIVES = 20;

  // Deterministic PRNG
  function mulberry32(a) {
    return function () {
      a |= 0; a = (a + 0x6D2B79F5) | 0;
      var t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  var TOWER_TYPES = {
    gun: {
      cost: 50, range: 2.6, dmg: 7, rate: 3.5, projSpeed: 11,
      color: 0x4fc3f7, desc: 'Fast single-target'
    },
    cannon: {
      cost: 90, range: 3.1, dmg: 26, rate: 0.9, projSpeed: 7.5, splash: 1.25,
      color: 0xff8a50, desc: 'Slow, splash damage'
    },
    frost: {
      cost: 70, range: 2.6, dmg: 3, rate: 1.5, projSpeed: 9,
      slowFactor: 0.45, slowDur: 1.6,
      color: 0x9be8ff, desc: 'Slows enemies'
    }
  };
  var TYPE_NAMES = ['gun', 'cannon', 'frost'];
  var MAX_LEVEL = 3;

  // 4-neighbour order used everywhere (deterministic tie-breaks)
  var N4 = [[0, -1], [0, 1], [-1, 0], [1, 0]];

  function key(x, y) { return x + ',' + y; }

  function statsFor(type, level) {
    var b = TOWER_TYPES[type];
    var m = level - 1;
    return {
      dmg: b.dmg * Math.pow(1.55, m),
      rate: b.rate * Math.pow(1.12, m),
      range: b.range + 0.35 * m,
      splash: b.splash ? b.splash + 0.15 * m : 0,
      projSpeed: b.projSpeed,
      slowFactor: b.slowFactor, slowDur: b.slowDur
    };
  }

  function upgradeCost(t) {
    return Math.round(TOWER_TYPES[t.type].cost * 0.8 * t.level);
  }

  function createGame(seed) {
    var width = 16, height = 11;
    var G = {
      seed: seed >>> 0,
      width: width, height: height,
      step: STEP,
      winWaves: WIN_WAVES,
      gold: START_GOLD, lives: START_LIVES,
      wave: 0, over: false, won: false,
      waveActive: false,
      spawn: null, goal: null,
      scenery: {},          // "x,y" -> true
      towers: [],           // {type,x,y,level,cd,invested, id}
      towerAt: {},          // "x,y" -> tower
      enemies: [],          // {id,x,y,hp,maxHp,speed,slowT,slowF,kind,reward}
      projectiles: [],      // {x,y,target,speed,dmg,splash,slowFactor,slowDur,type}
      spawnQueue: [],       // pending enemy specs for current wave
      spawnTimer: 0, spawnInterval: 0.7,
      events: [],           // consumed by the renderer
      nextId: 1,
      rng: null
    };
    G.rng = mulberry32(G.seed);
    genBoard(G);
    recomputeFlow(G);
    return G;
  }

  function free(G, x, y) {
    if (x < 0 || y < 0 || x >= G.width || y >= G.height) return false;
    var k = key(x, y);
    return !G.scenery[k] && !G.towerAt[k];
  }

  function genBoard(G) {
    var w = G.width, h = G.height;
    var rng = G.rng;
    for (var attempt = 0; attempt < 50; attempt++) {
      G.scenery = {};
      var sy = 1 + Math.floor(rng() * (h - 2));
      var gy = 1 + Math.floor(rng() * (h - 2));
      G.spawn = [0, sy];
      G.goal = [w - 1, gy];
      var count = Math.floor(w * h * 0.08);
      for (var i = 0; i < count; i++) {
        var x = Math.floor(rng() * w), y = Math.floor(rng() * h);
        if ((x === 0 && y === sy) || (x === w - 1 && y === gy)) continue;
        G.scenery[key(x, y)] = true;
      }
      // ensure a path exists
      var d = bfsDist(G, G.goal);
      if (d[G.spawn[1] * w + G.spawn[0]] >= 0) break;
    }
  }

  // BFS distance field from `from` over free cells. -1 = unreachable.
  function bfsDist(G, from) {
    var w = G.width, h = G.height;
    var dist = new Int32Array(w * h).fill(-1);
    var q = [from[1] * w + from[0]];
    dist[from[1] * w + from[0]] = 0;
    for (var head = 0; head < q.length; head++) {
      var c = q[head], cx = c % w, cy = (c / w) | 0, d = dist[c];
      for (var i = 0; i < 4; i++) {
        var nx = cx + N4[i][0], ny = cy + N4[i][1];
        if (nx < 0 || ny < 0 || nx >= w || ny >= h) continue;
        var ni = ny * w + nx;
        if (dist[ni] !== -1) continue;
        if (!free(G, nx, ny)) continue;
        dist[ni] = d + 1;
        q.push(ni);
      }
    }
    return dist;
  }

  function recomputeFlow(G) {
    G.flow = bfsDist(G, G.goal);
  }

  function inGrid(G, x, y) {
    return x >= 0 && y >= 0 && x < G.width && y < G.height;
  }

  // Shortest path spawn -> goal as [[x,y],...], or [] if unreachable.
  function path(G) {
    var w = G.width;
    var dist = bfsDist(G, G.goal);
    var si = G.spawn[1] * w + G.spawn[0];
    if (dist[si] < 0) return [];
    var out = [];
    var cx = G.spawn[0], cy = G.spawn[1];
    out.push([cx, cy]);
    var guard = w * G.height + 1;
    while (!(cx === G.goal[0] && cy === G.goal[1]) && guard-- > 0) {
      var d = dist[cy * w + cx], moved = false;
      for (var i = 0; i < 4 && !moved; i++) {
        var nx = cx + N4[i][0], ny = cy + N4[i][1];
        if (!inGrid(G, nx, ny)) continue;
        if (dist[ny * w + nx] === d - 1) { cx = nx; cy = ny; moved = true; }
      }
      if (!moved) return [];
      out.push([cx, cy]);
    }
    return out;
  }

  function pathIfTower(G, x, y) {
    var k = key(x, y);
    G.towerAt[k] = { type: 'gun', x: x, y: y, level: 1, cd: 0, invested: 0, id: -1 };
    var flow = bfsDist(G, G.goal);
    delete G.towerAt[k];
    var si = G.spawn[1] * G.width + G.spawn[0];
    if (flow[si] < 0) return [];
    // rebuild concrete path with the tentative tower in place
    var saved = G.towerAt[k];
    G.towerAt[k] = saved;
    var p = [];
    var cx = G.spawn[0], cy = G.spawn[1];
    p.push([cx, cy]);
    var guard = G.width * G.height + 1;
    while (!(cx === G.goal[0] && cy === G.goal[1]) && guard-- > 0) {
      var d = flow[cy * G.width + cx], moved = false;
      for (var i = 0; i < 4 && !moved; i++) {
        var nx = cx + N4[i][0], ny = cy + N4[i][1];
        if (!inGrid(G, nx, ny)) continue;
        if (flow[ny * G.width + nx] === d - 1) { cx = nx; cy = ny; moved = true; }
      }
      if (!moved) { G.towerAt[k] = undefined; delete G.towerAt[k]; return []; }
      p.push([cx, cy]);
    }
    delete G.towerAt[k];
    return p;
  }

  function canPlace(G, type, x, y) {
    if (!TOWER_TYPES[type]) return false;
    if (!inGrid(G, x, y)) return false;
    var k = key(x, y);
    if (G.scenery[k] || G.towerAt[k]) return false;
    if (G.spawn[0] === x && G.spawn[1] === y) return false;
    if (G.goal[0] === x && G.goal[1] === y) return false;
    if (G.gold < TOWER_TYPES[type].cost) return false;
    // tentative placement must keep spawn->goal connected and every
    // living enemy able to still reach the goal
    G.towerAt[k] = { type: type, x: x, y: y, level: 1, cd: 0, invested: 0, id: -1 };
    var flow = bfsDist(G, G.goal);
    var ok = flow[G.spawn[1] * G.width + G.spawn[0]] >= 0;
    if (ok) {
      for (var i = 0; i < G.enemies.length; i++) {
        var e = G.enemies[i];
        var ex = Math.floor(e.x), ey = Math.floor(e.y);
        if (flow[ey * G.width + ex] < 0) { ok = false; break; }
      }
    }
    delete G.towerAt[k];
    return ok;
  }

  function place(G, type, x, y) {
    if (G.over) return false;
    if (!canPlace(G, type, x, y)) return false;
    var t = {
      type: type, x: x, y: y, level: 1, cd: 0,
      invested: TOWER_TYPES[type].cost, id: G.nextId++
    };
    G.gold -= TOWER_TYPES[type].cost;
    G.towers.push(t);
    G.towerAt[key(x, y)] = t;
    recomputeFlow(G);
    G.events.push({ type: 'place', x: x, y: y, towerType: type });
    return true;
  }

  function upgrade(G, x, y) {
    var t = G.towerAt[key(x, y)];
    if (!t || t.level >= MAX_LEVEL || G.over) return false;
    var cost = upgradeCost(t);
    if (G.gold < cost) return false;
    G.gold -= cost;
    t.invested += cost;
    t.level++;
    G.events.push({ type: 'upgrade', x: x, y: y, level: t.level });
    return true;
  }

  function sell(G, x, y) {
    var t = G.towerAt[key(x, y)];
    if (!t || G.over) return false;
    G.gold += Math.floor(t.invested * 0.6);
    delete G.towerAt[key(x, y)];
    var i = G.towers.indexOf(t);
    if (i >= 0) G.towers.splice(i, 1);
    recomputeFlow(G);
    G.events.push({ type: 'sell', x: x, y: y });
    return true;
  }

  // Wave composition is drawn from a per-wave PRNG seeded by (seed, wave),
  // so the mix of enemy kinds is deterministic for a seed.
  // Kinds: normal (walker), fast (dart runner), tank (armoured brute),
  // swarm (wave >= 6: a slot becomes a cluster of 3 small scuttlers),
  // boss (every 4th wave: one huge slow colossus leads the wave).
  function waveSpec(G, wave) {
    var rng = mulberry32((G.seed ^ Math.imul(wave, 2654435761)) >>> 0);
    var count = 5 + wave * 2;
    var list = [];
    if (wave % 4 === 0) {
      rng(); // keep the draw stream stable for boss waves
      list.push({
        kind: 'boss',
        hp: Math.round(16 * Math.pow(1.24, wave - 1) * 7),
        speed: (1.05 + wave * 0.02) * 0.5,
        reward: 40 + wave * 6
      });
    }
    for (var i = 0; i < count; i++) {
      var r = rng();
      var kind = 'normal', n = 1;
      if (wave >= 6 && r < 0.20) { kind = 'swarm'; n = 3; }
      else if (wave >= 3 && r < 0.42) kind = 'fast';
      else if (wave >= 5 && r < 0.58) kind = 'tank';
      var hpMult = kind === 'fast' ? 0.55 : kind === 'tank' ? 3.2 :
                   kind === 'swarm' ? 0.30 : 1;
      var spMult = kind === 'fast' ? 1.7 : kind === 'tank' ? 0.6 :
                   kind === 'swarm' ? 1.4 : 1;
      var reward = (kind === 'tank' ? 12 : kind === 'fast' ? 6 :
                    kind === 'swarm' ? 3 : 5) + wave;
      for (var j = 0; j < n; j++) {
        list.push({
          kind: kind,
          hp: Math.round(16 * Math.pow(1.24, wave - 1) * hpMult),
          speed: (1.05 + wave * 0.02) * spMult,
          reward: reward
        });
      }
    }
    return { list: list, interval: Math.max(0.35, 0.8 - wave * 0.02) };
  }

  function startWave(G) {
    if (G.over || G.won) return false;
    G.wave++;
    var spec = waveSpec(G, G.wave);
    G.spawnQueue = spec.list.slice();
    G.spawnInterval = spec.interval;
    G.spawnTimer = 0.001; // first enemy spawns almost immediately
    G.waveActive = true;
    G.events.push({ type: 'wavestart', wave: G.wave });
    return true;
  }

  function spawnEnemy(G, spec) {
    G.enemies.push({
      id: G.nextId++,
      x: G.spawn[0] + 0.5, y: G.spawn[1] + 0.5,
      hp: spec.hp, maxHp: spec.hp,
      speed: spec.speed,
      slowT: 0, slowF: 1,
      kind: spec.kind, reward: spec.reward
    });
    G.events.push({ type: 'spawn', x: G.spawn[0], y: G.spawn[1] });
  }

  function leak(G, e) {
    G.lives--;
    G.events.push({ type: 'leak', x: e.x, y: e.y });
    if (G.lives <= 0) {
      G.lives = 0;
      G.over = true;
      G.events.push({ type: 'gameover' });
    }
  }

  function killEnemy(G, e) {
    G.gold += e.reward;
    G.events.push({ type: 'kill', x: e.x, y: e.y, kind: e.kind, reward: e.reward });
  }

  function damage(G, e, dmg) {
    e.hp -= dmg;
    if (e.hp <= 0 && e.hp > -1e9) {
      // guard against double-kill handled by caller filtering hp<=0
    }
  }

  function step(G) {
    if (G.over || G.won) return;
    var dt = G.step;
    var w = G.width;

    // --- spawn ---
    if (G.waveActive && G.spawnQueue.length > 0) {
      G.spawnTimer -= dt;
      while (G.spawnTimer <= 0 && G.spawnQueue.length > 0) {
        spawnEnemy(G, G.spawnQueue.shift());
        G.spawnTimer += G.spawnInterval;
      }
    }

    // --- enemies move along the flow field ---
    var goal = G.goal;
    for (var i = G.enemies.length - 1; i >= 0; i--) {
      var e = G.enemies[i];
      if (e.hp <= 0) { killEnemy(G, e); G.enemies.splice(i, 1); continue; }
      if (e.slowT > 0) e.slowT -= dt;
      var factor = e.slowT > 0 ? e.slowF : 1;
      var budget = e.speed * factor * dt;
      var guard = 8;
      while (budget > 1e-9 && guard-- > 0) {
        var cx = Math.floor(e.x), cy = Math.floor(e.y);
        if (cx === goal[0] && cy === goal[1] &&
            Math.abs(e.x - (cx + 0.5)) < 1e-6 && Math.abs(e.y - (cy + 0.5)) < 1e-6) {
          leak(G, e); G.enemies.splice(i, 1); budget = 0; break;
        }
        var d = G.flow[cy * w + cx];
        if (d < 0) { leak(G, e); G.enemies.splice(i, 1); budget = 0; break; }
        var tx = -1, ty = -1;
        for (var n = 0; n < 4; n++) {
          var nx = cx + N4[n][0], ny = cy + N4[n][1];
          if (nx < 0 || ny < 0 || nx >= w || ny >= G.height) continue;
          if (G.flow[ny * w + nx] === d - 1) { tx = nx + 0.5; ty = ny + 0.5; break; }
        }
        if (tx < 0) { leak(G, e); G.enemies.splice(i, 1); budget = 0; break; }
        var vx = tx - e.x, vy = ty - e.y;
        var len = Math.sqrt(vx * vx + vy * vy);
        if (len <= budget) { e.x = tx; e.y = ty; budget -= len; }
        else { e.x += vx / len * budget; e.y += vy / len * budget; budget = 0; }
      }
    }

    // --- towers fire ---
    for (var ti = 0; ti < G.towers.length; ti++) {
      var t = G.towers[ti];
      t.cd -= dt;
      if (t.cd > 0) continue;
      var st = statsFor(t.type, t.level);
      var tcx = t.x + 0.5, tcy = t.y + 0.5;
      var best = null, bestScore = Infinity;
      for (var ei = 0; ei < G.enemies.length; ei++) {
        var en = G.enemies[ei];
        if (en.hp <= 0) continue;
        var dx = en.x - tcx, dy = en.y - tcy;
        if (dx * dx + dy * dy > st.range * st.range) continue;
        var ecx = Math.floor(en.x), ecy = Math.floor(en.y);
        var score = G.flow[ecy * w + ecx] * 1000 + en.id; // closest to goal wins
        if (score < bestScore) { bestScore = score; best = en; }
      }
      if (best) {
        t.cd = 1 / st.rate;
        G.projectiles.push({
          x: tcx, y: tcy, target: best,
          speed: st.projSpeed, dmg: st.dmg,
          splash: st.splash, slowFactor: st.slowFactor || 0, slowDur: st.slowDur || 0,
          towerType: t.type
        });
        G.events.push({ type: 'shoot', x: tcx, y: tcy, towerType: t.type });
      }
    }

    // --- projectiles ---
    for (var pi = G.projectiles.length - 1; pi >= 0; pi--) {
      var p = G.projectiles[pi];
      var tgt = p.target;
      if (!tgt || tgt.hp <= 0 || G.enemies.indexOf(tgt) < 0) {
        G.projectiles.splice(pi, 1); continue;
      }
      var px = tgt.x - p.x, py = tgt.y - p.y;
      var pl = Math.sqrt(px * px + py * py);
      var mv = p.speed * dt;
      if (pl <= mv + 0.12) {
        // impact
        p.x = tgt.x; p.y = tgt.y;
        G.events.push({ type: 'hit', x: tgt.x, y: tgt.y, towerType: p.towerType, splash: p.splash });
        var hits = [];
        if (p.splash > 0) {
          for (var hi = 0; hi < G.enemies.length; hi++) {
            var he = G.enemies[hi];
            if (he.hp <= 0) continue;
            var sdx = he.x - p.x, sdy = he.y - p.y;
            if (sdx * sdx + sdy * sdy <= p.splash * p.splash) hits.push(he);
          }
        } else hits.push(tgt);
        for (var hj = 0; hj < hits.length; hj++) {
          var hit = hits[hj];
          hit.hp -= p.dmg;
          if (p.slowDur > 0) { hit.slowT = p.slowDur; hit.slowF = p.slowFactor; }
          if (hit.hp <= 0) {
            killEnemy(G, hit);
            var idx = G.enemies.indexOf(hit);
            if (idx >= 0) G.enemies.splice(idx, 1);
          }
        }
        G.projectiles.splice(pi, 1);
      } else {
        p.x += px / pl * mv; p.y += py / pl * mv;
      }
    }

    // --- wave finished? ---
    if (G.waveActive && G.spawnQueue.length === 0 && G.enemies.length === 0) {
      G.waveActive = false;
      G.gold += 20 + G.wave * 5; // wave-clear bonus
      G.events.push({ type: 'wavclear', wave: G.wave });
      if (G.wave >= G.winWaves) {
        G.won = true;
        G.events.push({ type: 'win' });
      }
    }
  }

  function tick(G, n) {
    for (var i = 0; i < n; i++) step(G);
  }

  function state(G) {
    var enemies = [];
    for (var i = 0; i < G.enemies.length; i++) {
      var e = G.enemies[i];
      enemies.push({ x: e.x, y: e.y, hp: e.hp });
    }
    return {
      wave: G.wave, lives: G.lives, gold: G.gold,
      over: G.over, won: G.won, enemies: enemies
    };
  }

  function gridInfo(G) {
    var blocked = [];
    for (var y = 0; y < G.height; y++) {
      for (var x = 0; x < G.width; x++) {
        var k = key(x, y);
        if (G.scenery[k] || G.towerAt[k]) blocked.push([x, y]);
      }
    }
    return {
      width: G.width, height: G.height,
      spawn: [G.spawn[0], G.spawn[1]],
      goal: [G.goal[0], G.goal[1]],
      blocked: blocked
    };
  }

  var TDLogic = {
    STEP: STEP, WIN_WAVES: WIN_WAVES,
    TOWER_TYPES: TOWER_TYPES, TYPE_NAMES: TYPE_NAMES, MAX_LEVEL: MAX_LEVEL,
    createGame: createGame, step: step, tick: tick,
    path: path, pathIfTower: pathIfTower,
    place: place, canPlace: canPlace, upgrade: upgrade, sell: sell,
    startWave: startWave, state: state, gridInfo: gridInfo,
    statsFor: statsFor, upgradeCost: upgradeCost, key: key
  };

  if (typeof module !== 'undefined' && module.exports) module.exports = TDLogic;
  else g.TDLogic = TDLogic;
})(typeof window !== 'undefined' ? window : globalThis);