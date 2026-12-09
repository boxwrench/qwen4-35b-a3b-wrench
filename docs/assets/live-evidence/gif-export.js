/* Download the loop as a GIF with your caption, made in the browser. No libraries, no uploads.
   Needs the meme page contract: window.__loop = {duration, seek(t)} (seek renders that moment at once) and
   caption.js (window.__meme.get()). Optional window.MEME_GIF = {w, h}: the shape of the original export, so the GIF
   is cropped to it whatever the window shape. The GIF gets the caption and the Qwen4-35B-A3B corner label. */
(() => {
  const LABEL = "Qwen4-35B-A3B"; let MAXSIDE = 480, FPS = 15, DITHER = 0;
  const opts = () => { const O = window.MEME_GIF_OPTS || {}; MAXSIDE = O.side || 480; FPS = O.fps || 15; DITHER = O.dither ?? 0; BAYER = BAYER0.map(v => (v / 16 - 0.5) * DITHER); };
  const sleep = () => new Promise(r => setTimeout(r, 0));

  function mainCanvas() {
    let best = null, area = 0;
    for (const c of document.querySelectorAll("canvas")) { const a = c.width * c.height; if (a > area) { area = a; best = c; } }
    return best;
  }

  // ---- captions, drawn like caption.js: white, upper case, black outline, up to 11% of the short side, two lines max
  const FONT = s => `900 ${s}px Impact, "Anton", "Haettenschweiler", "Arial Narrow Bold", "Arial Black", "DejaVu Sans Condensed", "DejaVu Sans", sans-serif`;
  function wrap(ctx, text, maxW) {
    const lines = []; let cur = "";
    for (const word of text.split(/\s+/).filter(Boolean)) {
      const t = cur ? cur + " " + word : word;
      if (ctx.measureText(t).width <= maxW) { cur = t; continue; }
      if (cur) lines.push(cur);
      cur = word;
      while (ctx.measureText(cur).width > maxW && cur.length > 1) {   // a single word wider than the frame breaks anywhere
        let k = cur.length - 1; while (k > 1 && ctx.measureText(cur.slice(0, k)).width > maxW) k--;
        lines.push(cur.slice(0, k)); cur = cur.slice(k);
      }
    }
    if (cur) lines.push(cur);
    return lines;
  }
  function layout(ctx, text, W, H) {
    let s = Math.max(14, Math.min(W, H) * 0.11), lines = [];
    for (let k = 0; k < 30; k++) {
      ctx.font = FONT(s); lines = wrap(ctx, text, W * 0.94);
      if (lines.length <= 2) break;
      s *= 0.92;
    }
    return { s, lines };
  }
  const labelSize = (W, H) => Math.max(10, Math.round(Math.min(W, H) * 0.04));
  function drawText(ctx, text, W, H, where, lift = 0) {
    text = (text || "").toUpperCase().trim(); if (!text) return;
    const { s, lines } = layout(ctx, text, W, H), lh = s * 1.04;
    let y = where === "top" ? H * 0.03 : H * 0.97 - lift - lh * lines.length;
    ctx.font = FONT(s); ctx.textAlign = "center"; ctx.textBaseline = "top"; ctx.lineJoin = "round";
    for (const line of lines) {
      ctx.lineWidth = Math.max(1.5, s / 14) * 2; ctx.strokeStyle = "#000";
      ctx.shadowColor = "rgba(0,0,0,.6)"; ctx.shadowBlur = 4; ctx.shadowOffsetY = 2; ctx.strokeText(line, W / 2, y);
      ctx.shadowColor = "transparent"; ctx.fillStyle = "#fff"; ctx.fillText(line, W / 2, y);
      y += lh;
    }
  }
  function drawLabel(ctx, W, H, cap) {
    const s = labelSize(W, H);
    ctx.font = `bold ${s}px "DejaVu Sans", system-ui, sans-serif`; ctx.textBaseline = "alphabetic";
    const top = cap.bottom && !cap.top, x = W - 8, y = top ? 8 + s : H - 8;
    ctx.textAlign = "right"; ctx.lineWidth = Math.max(2, s / 5); ctx.strokeStyle = "rgba(0,0,0,.75)"; ctx.lineJoin = "round";
    ctx.strokeText(LABEL, x, y); ctx.fillStyle = "#fff"; ctx.fillText(LABEL, x, y);
  }

  // ---- palette: median cut over a 5-bit histogram of every frame
  function palette(frames) {
    const hist = new Uint32Array(32768);
    for (const f of frames) for (let i = 0; i < f.length; i += 8) hist[((f[i] >> 3) << 10) | ((f[i + 1] >> 3) << 5) | (f[i + 2] >> 3)]++;
    const bins = []; for (let b = 0; b < 32768; b++) if (hist[b]) bins.push(b);
    const ch = (b, c) => c === 0 ? b >> 10 : c === 1 ? (b >> 5) & 31 : b & 31;
    const box = list => {
      let lo = [31, 31, 31], hi = [0, 0, 0], n = 0;
      for (const b of list) { n += hist[b]; for (let c = 0; c < 3; c++) { const v = ch(b, c); if (v < lo[c]) lo[c] = v; if (v > hi[c]) hi[c] = v; } }
      const r = [hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]], c = r[0] >= r[1] && r[0] >= r[2] ? 0 : r[1] >= r[2] ? 1 : 2;
      return { list, n, c, score: r[c] * Math.sqrt(n) };
    };
    const boxes = [box(bins)];
    while (boxes.length < 256) {
      let bi = -1, best = 0; boxes.forEach((b, i) => { if (b.list.length > 1 && b.score > best) { best = b.score; bi = i; } });
      if (bi < 0) break;
      const b = boxes[bi], sorted = b.list.slice().sort((x, y) => ch(x, b.c) - ch(y, b.c));
      let acc = 0, cut = 1; for (; cut < sorted.length - 1; cut++) { acc += hist[sorted[cut - 1]]; if (acc >= b.n / 2) break; }
      boxes.splice(bi, 1, box(sorted.slice(0, cut)), box(sorted.slice(cut)));
    }
    const pal = new Uint8Array(768);
    boxes.forEach((b, i) => {
      let r = 0, g = 0, bl = 0; for (const x of b.list) { const w = hist[x]; r += ((x >> 10) * 8 + 4) * w; g += (((x >> 5) & 31) * 8 + 4) * w; bl += ((x & 31) * 8 + 4) * w; }
      pal[i * 3] = Math.round(r / b.n); pal[i * 3 + 1] = Math.round(g / b.n); pal[i * 3 + 2] = Math.round(bl / b.n);
    });
    return { pal, count: boxes.length };
  }
  // ---- map each frame to the palette; ordered dithering is off by default (MEME_GIF_OPTS.dither) as it grew files by a third with no visible gain
  const BAYER0 = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5]; let BAYER = [];
  function indexer(pal, count) {
    const cache = new Int16Array(262144).fill(-1);
    return (r, g, b) => {
      const key = ((r >> 2) << 12) | ((g >> 2) << 6) | (b >> 2);
      let v = cache[key]; if (v >= 0) return v;
      const R = (r & ~3) + 2, G = (g & ~3) + 2, B = (b & ~3) + 2; let bd = 1e9;
      for (let i = 0; i < count; i++) { const dr = pal[i * 3] - R, dg = pal[i * 3 + 1] - G, db = pal[i * 3 + 2] - B, d = 2 * dr * dr + 4 * dg * dg + 3 * db * db; if (d < bd) { bd = d; v = i; } }
      return (cache[key] = v);
    };
  }
  function quantize(f, W, H, idx) {
    const out = new Uint8Array(W * H), cl = x => x < 0 ? 0 : x > 255 ? 255 : x;
    for (let y = 0, p = 0; y < H; y++) for (let x = 0; x < W; x++, p++) {
      const d = BAYER[((y & 3) << 2) | (x & 3)], i = p * 4;
      out[p] = idx(cl(f[i] + d), cl(f[i + 1] + d), cl(f[i + 2] + d));
    }
    return out;
  }

  // ---- GIF89a writer with LZW (8-bit minimum code size)
  function Bytes() { let a = new Uint8Array(1 << 20), n = 0; return {
    push(...v) { for (const x of v) { if (n === a.length) { const b = new Uint8Array(a.length * 2); b.set(a); a = b; } a[n++] = x; } },
    u16(v) { this.push(v & 255, (v >> 8) & 255); }, str(s) { for (const c of s) this.push(c.charCodeAt(0)); },
    get() { return a.subarray(0, n); } }; }
  function lzw(out, px) {
    const MIN = 8, CLEAR = 256, EOI = 257, dict = new Int16Array(4096 * 256), used = [];
    let size = MIN + 1, next = EOI + 1, cur = 0, shift = 0, block = [];
    const flushBlock = () => { if (block.length) { out.push(block.length, ...block); block = []; } };
    const emit = code => { cur |= code << shift; shift += size; while (shift >= 8) { block.push(cur & 255); cur >>>= 8; shift -= 8; if (block.length === 255) flushBlock(); } };
    out.push(MIN); emit(CLEAR);
    let prefix = px[0];
    for (let i = 1; i < px.length; i++) {
      const k = px[i], key = (prefix << 8) | k, c = dict[key];
      if (c) { prefix = c; continue; }
      emit(prefix);
      if (next === 4096) { emit(CLEAR); for (const u of used) dict[u] = 0; used.length = 0; next = EOI + 1; size = MIN + 1; }
      else { if (next >= (1 << size)) size++; dict[key] = next++; used.push(key); }
      prefix = k;
    }
    emit(prefix); emit(EOI);
    if (shift > 0) { block.push(cur & 255); if (block.length === 255) flushBlock(); }
    flushBlock(); out.push(0);
  }
  function gif(W, H, pal, frames, delays) {
    const o = Bytes(); o.str("GIF89a"); o.u16(W); o.u16(H); o.push(0xF7, 0, 0); o.push(...pal);
    o.push(0x21, 0xFF, 11); o.str("NETSCAPE2.0"); o.push(3, 1, 0, 0, 0);   // loop forever
    frames.forEach((px, i) => {
      o.push(0x21, 0xF9, 4, 0x04); o.u16(delays[i]); o.push(0, 0);
      o.push(0x2C); o.u16(0); o.u16(0); o.u16(W); o.u16(H); o.push(0);
      lzw(o, px);
    });
    o.push(0x3B); return o.get();
  }

  // ---- pretend the window has the meme's shape while recording: pages size their renderer from innerWidth/innerHeight on resize
  const REC = 960;
  function fakeViewport(w, h) {
    const saved = {};
    for (const [k, v] of [["innerWidth", w], ["innerHeight", h], ["devicePixelRatio", 1]]) {
      saved[k] = Object.getOwnPropertyDescriptor(window, k);
      try { Object.defineProperty(window, k, { configurable: true, get: () => v }); } catch (e) {}
    }
    dispatchEvent(new Event("resize"));
    return () => {
      for (const k in saved) { try { if (saved[k]) Object.defineProperty(window, k, saved[k]); else delete window[k]; } catch (e) {} }
      dispatchEvent(new Event("resize"));
    };
  }
  const frames2 = () => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));

  // ---- record, encode, download, then keep the loop playing through seek
  async function record(btn) {
    opts();
    const L = window.__loop, gl = mainCanvas(); if (!L || !L.seek || !gl) throw new Error("this page has no loop to record");
    const cap = window.__meme ? window.__meme.get() : { top: "", bottom: "" }, lab = labelOn();
    const A = window.MEME_GIF ? window.MEME_GIF.w / window.MEME_GIF.h : gl.width / gl.height;
    const W = 2 * Math.round((A >= 1 ? MAXSIDE : MAXSIDE * A) / 2), H = 2 * Math.round((A >= 1 ? MAXSIDE / A : MAXSIDE) / 2);
    // render at the meme's own shape, as the site video and the pack GIF were, instead of cropping the window's shape
    const RW = Math.round(A >= 1 ? REC : REC * A), RH = Math.round(A >= 1 ? REC / A : REC);
    const cover = document.createElement("div"); cover.className = "meme-gif-cover"; cover.textContent = "Making your GIF…"; document.body.appendChild(cover);
    const restore = fakeViewport(RW, RH); await frames2();
    const cv = document.createElement("canvas"); cv.width = W; cv.height = H; const ctx = cv.getContext("2d", { willReadFrequently: true });
    const D = Number(L.duration) || 3, n = Math.max(2, Math.round(D * FPS)), frames = [], delays = [];
    try {
      let sw = gl.width, sh = gl.height;   // pages that size their canvas some other way: fall back to a centred crop
      if (Math.abs(sw / sh - A) > 0.02) { if (sw / sh > A) sw = Math.round(sh * A); else sh = Math.round(sw / A); }
      const sx = (gl.width - sw) / 2, sy = (gl.height - sh) / 2;
      window.__gifInfo = {   // test readout: recorded canvas size, target shape, whether it fell back to a crop
        canvas: [gl.width, gl.height], shape: +A.toFixed(3), cropped: sw !== gl.width || sh !== gl.height };
      let done = 0;
      for (let i = 0; i < n; i++) {
        L.seek(i * D / n);
        ctx.drawImage(gl, sx, sy, sw, sh, 0, 0, W, H);   // read straight after seek renders, before the canvas is cleared
        drawText(ctx, cap.top, W, H, "top"); drawText(ctx, cap.bottom, W, H, "bottom", lab && cap.bottom && cap.top ? labelSize(W, H) + 4 : 0);   // with both captions the label keeps the bottom corner, so lift the text clear of it
        if (lab) drawLabel(ctx, W, H, cap);
        frames.push(ctx.getImageData(0, 0, W, H).data);
        const end = Math.round((i + 1) * D * 100 / n); delays.push(end - done); done = end;   // centiseconds that add up to the loop
        btn.textContent = `Recording ${i + 1}/${n}`; if (i % 3 === 2) await sleep();
      }
    } finally { restore(); cover.remove(); }
    btn.textContent = "Making colours…"; await sleep();
    const { pal, count } = palette(frames), idx = indexer(pal, count), px = [];
    for (let i = 0; i < n; i++) { px.push(quantize(frames[i], W, H, idx)); frames[i] = null; btn.textContent = `Encoding ${i + 1}/${n}`; if (i % 2) await sleep(); }
    const name = "qwen-meme-" + ((location.pathname.split("/").filter(Boolean).slice(-2, -1)[0] || "loop").replace(/^more-/, "").replace(/[^a-z0-9-]/gi, "")) + ".gif";
    return { blob: new Blob([gif(W, H, pal, px, delays)], { type: "image/gif" }), name };
  }
  function resume() {   // seek pauses the page's own clock, so play on by seeking every frame
    const L = window.__loop; if (!L) return;
    if (typeof L.play === "function") { L.play(); return; }
    const t0 = performance.now(), D = Number(L.duration) || 3;
    (function tick(now) { L.seek(((now - t0) / 1000) % D); requestAnimationFrame(tick); })(t0);
  }
  function save({ blob, name }) {
    const url = URL.createObjectURL(blob), a = document.createElement("a");
    a.href = url; a.download = name; document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 60000);
  }

  // the model-name label on downloads: on by default, like the pack GIFs; ?label=0 in the link turns it off
  const labelOn = () => new URLSearchParams(location.search).get("label") !== "0";
  function setLabel(on) { const u = new URL(location.href); on ? u.searchParams.delete("label") : u.searchParams.set("label", "0"); history.replaceState(null, "", u); }
  function mount() {
    if (!window.__loop || !window.__meme) return false;
    const css = document.createElement("style");
    css.textContent = ".meme-gif{margin-left:6px;background:rgba(0,0,0,.55);color:#fff;border:1px solid rgba(255,255,255,.35);border-radius:8px;padding:6px 10px;cursor:pointer;font:13px system-ui,sans-serif}.meme-gif[disabled]{opacity:.8;cursor:progress}.meme-lab{margin-left:6px;display:inline-flex;white-space:nowrap;vertical-align:middle;align-items:center;gap:5px;background:rgba(0,0,0,.55);color:#fff;border:1px solid rgba(255,255,255,.35);border-radius:8px;padding:5px 9px;cursor:pointer;font:13px system-ui,sans-serif;user-select:none}.meme-lab input{margin:0;accent-color:#ff9d5c}.meme-gif-cover{position:fixed;inset:0;z-index:25;display:grid;place-items:center;background:#0b0d11;color:#fff;font:600 18px system-ui,sans-serif}";
    document.head.appendChild(css);
    const btn = document.createElement("button"); btn.type = "button"; btn.className = "meme-gif"; btn.textContent = "⬇ GIF";
    btn.title = "Download this loop as a GIF with your caption";
    const ed = document.querySelector(".meme-ed");
    const tog = document.createElement("label"); tog.className = "meme-lab"; tog.title = "Put " + LABEL + " in the corner of the GIF";
    tog.innerHTML = '<input type="checkbox"> Model label'; const box = tog.querySelector("input"); box.checked = labelOn(); box.onchange = () => setLabel(box.checked);
    if (ed) { ed.insertBefore(btn, ed.querySelector(".pan")); ed.insertBefore(tog, ed.querySelector(".pan")); }
    else { const w = document.createElement("div"); w.style.cssText = "position:fixed;left:12px;bottom:12px;z-index:30"; w.append(btn, tog); document.body.appendChild(w); }
    let resumed = false;
    btn.onclick = async () => {
      btn.disabled = true;
      try { save(await record(btn)); btn.textContent = "Saved ✓"; }
      catch (e) { console.error(e); btn.textContent = "GIF failed"; }
      if (!resumed) { resume(); resumed = true; }
      setTimeout(() => { btn.textContent = "⬇ GIF"; btn.disabled = false; }, 2500);
    };
    return true;
  }
  if (new URLSearchParams(location.search).has("clean")) return;   // render.py's clean view stays clean
  let tries = 0; (function wait() { if (!mount() && ++tries < 100) setTimeout(wait, 100); })();
})();
