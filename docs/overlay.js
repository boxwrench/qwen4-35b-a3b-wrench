(function () {
  "use strict";

  // overlay.js — page overlay (form 2). Pairs with docs/overlay.css.
  // No external requests except the local meta.json named by data-meta.
  //
  // For every <video> inside an element with class "ov" and a data-meta
  // attribute pointing at a JSON file, add a small round "i" chip in the
  // corner of the video (top-right, not covering the native controls)
  // which on hover, focus or click opens a translucent panel with the
  // same fields as the burned-in label. Escape or click outside closes it.
  // pointer-events only on the chip and panel, so the video stays playable.
  // Shows every field verbatim, nothing hidden. Missing fields show "n/a".

  var FIELDS = [
    ["label", "Run"],
    ["prompt", "Prompt"],
    ["model", "Model"],
    ["engine", "Engine"],
    ["gpus", "GPUs"],
    ["effort", "Effort"],
    ["decode_tok_s", "Decode tok/s"],
    ["wall_s", "Wall time (s)"],
    ["model_s", "Model time (s)"],
    ["tool_s", "Tool time (s)"],
    ["tokens", "Output tokens"],
    ["turns", "Turns"],
    ["render", "Render"],
    ["wording", "Wording (ladder id)"],
    ["notes", "Notes"]
  ];

  function esc(str) {
    return String(str == null ? "n/a" : str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function val(meta, key) {
    var v = meta && meta[key];
    if (v === undefined || v === null || String(v).trim() === "") return "n/a";
    return String(v);
  }

  function buildPanel(meta, idSuffix) {
    var panel = document.createElement("div");
    panel.className = "ov__panel";
    panel.hidden = true;
    panel.setAttribute("role", "region");
    panel.setAttribute("aria-label", "Info about this video run");
    panel.id = "ov-panel-" + idSuffix;

    var html = '<h4>About this video</h4>';
    html += '<button type="button" class="ov__close" aria-label="Close">\u00d7</button>';
    html += "<dl>";
    for (var i = 0; i < FIELDS.length; i++) {
      var key = FIELDS[i][0];
      var label = FIELDS[i][1];
      if (key === "prompt") {
        html += '<dd class="ov__prompt">' + esc(val(meta, key)) + "</dd>";
      } else {
        html += "<dt>" + esc(label) + "</dt><dd>" + esc(val(meta, key)) + "</dd>";
      }
    }
    html += "</dl>";
    panel.innerHTML = html;
    return panel;
  }

  function enhance(wrapper, index) {
    if (wrapper.getAttribute("data-ov-bound")) return;
    wrapper.setAttribute("data-ov-bound", "1");
    var video = wrapper.querySelector("video");
    var metaUrl = wrapper.getAttribute("data-meta") || (video && video.getAttribute("data-meta")) || "";
    if (!video || !metaUrl) return;

    var chip = document.createElement("button");
    chip.type = "button";
    chip.className = "ov__chip";
    chip.textContent = "i";
    chip.setAttribute("aria-label", "Show info about this video");
    chip.setAttribute("aria-haspopup", "true");
    chip.setAttribute("aria-expanded", "false");
    // aria-controls points at the panel once it exists (see load).
    chip.id = "ov-chip-" + index;

    var panel = null;
    var loading = false;
    var data = null;

    function setExpanded(on) {
      chip.setAttribute("aria-expanded", on ? "true" : "false");
      if (panel) panel.hidden = !on;
    }

    function render() {
      if (!panel) {
        panel = buildPanel(data || {}, index);
        chip.setAttribute("aria-controls", panel.id);
        var closeBtn = panel.querySelector(".ov__close");
        if (closeBtn) {
          closeBtn.addEventListener("click", function (e) {
            e.stopPropagation();
            setExpanded(false);
            chip.focus();
          });
        }
        wrapper.appendChild(panel);
      }
      // The panel is built after the data loads; honour a chip that was already opened while it loaded.
      panel.hidden = chip.getAttribute("aria-expanded") !== "true";
    }

    function fetchData() {
      if (loading) return;
      loading = true;
      fetch(metaUrl, { headers: { "Accept": "application/json" } })
        .then(function (r) {
          if (!r.ok) throw new Error("meta " + r.status);
          return r.json();
        })
        .then(function (j) {
          data = j || {};
          render();
          loading = false;
        })
        .catch(function () {
          data = { label: "n/a", prompt: "Meta file not found: " + metaUrl };
          render();
          loading = false;
        });
    }

    function open() {
      if (!data && !panel) fetchData();
      else if (data && !panel) render();
      setExpanded(true);
    }
    function close() {
      setExpanded(false);
    }
    function toggle() {
      if (panel && !panel.hidden) close();
      else open();
    }

    // Hover opens (only when the pointer is over the chip or panel).
    wrapper.addEventListener("mouseenter", function () {
      // mouseenter on the wrapper fires even for the video; keep it chip-only
      // by checking the event target is the chip.
    }, true);

    chip.addEventListener("click", function (e) {
      e.stopPropagation();
      toggle();
    });
    chip.addEventListener("mouseenter", function () {
      open();
    });
    chip.addEventListener("focus", function () {
      open();
    });
    chip.addEventListener("blur", function () {
      // Keep open while focus moves to the panel; close when focus leaves both.
      setTimeout(function () {
        if (panel && panel.contains(document.activeElement)) return;
        if (document.activeElement === chip) return;
        close();
      }, 120);
    });
    // Pointer leaves chip: keep panel open until the pointer leaves the panel too.
    chip.addEventListener("mouseleave", function () {
      // do not close immediately; the panel's mouseleave will close if the
      // pointer has left both. A short timeout keeps hover usable.
      setTimeout(function () {
        if (panel && !panel.hidden && panel.matches(":hover")) return;
        if (panel && panel.contains(document.activeElement)) return;
        // Only close for hover-opened state; click-opened stays until click/Escape.
        if (chip.getAttribute("aria-expanded") === "true" && document.activeElement !== chip) {
          // keep it — the user may want to read it. Escape or click closes.
        }
      }, 180);
    });

    wrapper.addEventListener("keydown", function (e) {
      if (e.key === "Escape" || e.key === "Esc") {
        close();
        chip.focus();
      }
    });
    document.addEventListener("keydown", function (e) {
      if ((e.key === "Escape" || e.key === "Esc") && chip.getAttribute("aria-expanded") === "true") {
        close();
      }
    });

    // Click outside chip/panel closes.
    document.addEventListener("click", function (e) {
      if (!panel || panel.hidden) return;
      if (e.target === chip || chip.contains(e.target)) return;
      if (panel.contains(e.target)) return;
      close();
    }, true);

    // Panel mouseleave closes hover state, but not when focus is inside.
    // We add the leave handler after the panel is created; for now the
    // document click and Escape are the primary closers for touch/keyboard,
    // and hover-close is a nicety. The panel itself stops propagation.
    // (The render() function adds the close button listener.)

    // Attach panel hover handlers when the panel appears.
    var obs = new MutationObserver(function () {
      if (panel && panel.parentNode === wrapper) {
        if (!panel._ovBound) {
          panel._ovBound = true;
          panel.addEventListener("mouseleave", function () {
            if (panel.contains(document.activeElement)) return;
            close();
          });
          panel.addEventListener("mouseenter", function () {
            // hover keeps it open
          });
        }
      }
    });
    obs.observe(wrapper, { childList: true });

    // The wrapper itself must not intercept video clicks: CSS keeps
    // pointer-events:none on .ov and auto only on .ov__chip/.ov__panel.
    wrapper.appendChild(chip);
  }

  function init() {
    var wrappers = document.querySelectorAll(".ov[data-meta], .ov:has(video[data-meta])");
    // Fallback for browsers without :has
    if (!wrappers.length) {
      wrappers = document.querySelectorAll(".ov");
    }
    var list = Array.prototype.slice.call(wrappers).filter(function (el) {
      return el.querySelector("video");
    });
    list.forEach(function (el, i) {
      enhance(el, i);
    });
  }

  // site.js injects older-run cards after load; it calls ovRefresh() so the
  // injected .ov wrappers get their "i" chips too.
  window.ovRefresh = init;

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
