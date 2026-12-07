/* Meme captions for a meme-gif-maker page: classic top and bottom text over the scene, editable by the viewer.
   Include after the page's canvas:  <script src="caption.js"></script>
   Text comes from the URL (?top=...&bottom=...), else from window.MEME_DEFAULTS = {top, bottom}, else none.
   ?clean=1 hides the caption editor (render.py uses it). API: window.__meme.set(top, bottom), window.__meme.get().
   Text is white, upper case, with a black outline, and shrinks to fit at most two lines across the width. */
(() => {
  const q = new URLSearchParams(location.search), D = window.MEME_DEFAULTS || {};
  const state = { top: q.has("top") ? q.get("top") : (D.top || ""), bottom: q.has("bottom") ? q.get("bottom") : (D.bottom || "") };
  const css = document.createElement("style");
  css.textContent = `
  .meme-cap{position:fixed;left:3%;right:3%;z-index:20;pointer-events:none;text-align:center;color:#fff;text-transform:uppercase;
    font-family:Impact,"Anton","Haettenschweiler","Arial Narrow Bold","Arial Black","DejaVu Sans Condensed","DejaVu Sans",sans-serif;
    font-weight:900;line-height:1.04;letter-spacing:.01em;overflow-wrap:anywhere;
    -webkit-text-stroke:var(--stroke) #000;paint-order:stroke fill;text-shadow:0 0 3px #000,0 2px 4px rgba(0,0,0,.6)}
  .meme-top{top:3%}.meme-bottom{bottom:3%}
  .meme-ed{position:fixed;left:12px;bottom:12px;z-index:30;font:13px system-ui,sans-serif}
  .meme-ed button{background:rgba(0,0,0,.55);color:#fff;border:1px solid rgba(255,255,255,.35);border-radius:8px;padding:6px 10px;cursor:pointer}
  .meme-ed .pan{display:none;margin-top:8px;background:rgba(10,12,16,.88);border:1px solid rgba(255,255,255,.2);border-radius:10px;padding:10px;width:min(320px,80vw)}
  .meme-ed.open .pan{display:grid;gap:6px}.meme-ed input{width:100%;box-sizing:border-box;padding:6px 8px;border-radius:6px;border:1px solid #445;background:#11151c;color:#fff}`;
  document.head.appendChild(css);
  const mk = (cls) => { const d = document.createElement("div"); d.className = "meme-cap " + cls; document.body.appendChild(d); return d; };
  const topEl = mk("meme-top"), botEl = mk("meme-bottom");
  function fit(el) {   // largest size (up to 11% of the shorter side) that keeps the text within two lines
    if (!el.textContent) return;
    const H = Math.min(innerWidth, innerHeight); let s = Math.max(14, H * 0.11);
    for (let k = 0; k < 30; k++) {
      el.style.fontSize = s + "px"; el.style.setProperty("--stroke", Math.max(1.5, s / 14) + "px");
      if (el.scrollHeight <= s * 1.04 * 2 + 2 && el.scrollWidth <= el.clientWidth + 1) break;
      s *= 0.92;
    }
  }
  function render() { topEl.textContent = state.top; botEl.textContent = state.bottom; fit(topEl); fit(botEl); }
  window.__meme = { set(top, bottom) { state.top = top || ""; state.bottom = bottom || ""; render(); }, get() { return { ...state }; } };
  addEventListener("resize", render);
  if (!q.has("clean")) {   // the viewer's caption editor; it also keeps the text in the URL so the link shares the meme
    const ed = document.createElement("div"); ed.className = "meme-ed";
    ed.innerHTML = '<button type="button">✎ Caption</button><div class="pan"><input placeholder="Top text" aria-label="Top text"><input placeholder="Bottom text" aria-label="Bottom text"></div>';
    document.body.appendChild(ed);
    const [ti, bi] = ed.querySelectorAll("input"); ti.value = state.top; bi.value = state.bottom;
    ed.querySelector("button").onclick = () => ed.classList.toggle("open");
    const upd = () => { window.__meme.set(ti.value, bi.value); const u = new URL(location.href);
      ti.value ? u.searchParams.set("top", ti.value) : u.searchParams.delete("top");
      bi.value ? u.searchParams.set("bottom", bi.value) : u.searchParams.delete("bottom"); history.replaceState(null, "", u); };
    ti.oninput = bi.oninput = upd;
  }
  (document.fonts ? document.fonts.ready : Promise.resolve()).then(render); render();
})();
