/* site.js — view switching, deep links into collapsed content, reveal-on-scroll.
   No libraries. Without this file both views render stacked, in order. */
(function () {
  "use strict";

  var VIEWS = ["machines", "apps"];

  function viewEl(name) { return document.getElementById("view-" + name); }
  function btnEl(name) { return document.getElementById("btn-" + name); }

  function show(name, pushHash) {
    if (VIEWS.indexOf(name) < 0) name = "machines";
    VIEWS.forEach(function (v) {
      var panel = viewEl(v), btn = btnEl(v);
      var on = v === name;
      if (panel) panel.hidden = !on;
      if (btn) btn.setAttribute("aria-pressed", on ? "true" : "false");
    });
    // stop any video audio when switching views
    var vids = document.querySelectorAll("video");
    for (var i = 0; i < vids.length; i++) { try { vids[i].pause(); } catch (e) {} }
    if (pushHash) {
      try { history.replaceState(null, "", "#" + name); }
      catch (e) { location.hash = name; }
    }
  }

  // buttons
  VIEWS.forEach(function (v) {
    var b = btnEl(v);
    if (b) b.addEventListener("click", function () { show(v, true); });
  });

  // ---- older-run loading (pagination) -------------------------------
  // Strips keep only the newest run in the page source; earlier runs load
  // from data/site-data.json the first time the section is opened, so the
  // page stays fast at 500 runs. Nothing is removed, only loaded on demand.
  var dataPromise = null;
  function siteData() {
    if (!dataPromise) {
      dataPromise = fetch("data/site-data.json",
        { headers: { Accept: "application/json" } })
        .then(function (r) {
          if (!r.ok) throw new Error("site-data " + r.status);
          return r.json();
        })
        .catch(function () { dataPromise = null; return null; });
    }
    return dataPromise;
  }

  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;")
      .replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }
  function fmtWall(s) {
    if (s === null || s === undefined || isNaN(s)) return "n/a";
    return Math.round(s).toLocaleString("en-US") + " s";
  }
  function checkerTag(c) {
    if (!c) return "";
    var good = c.indexOf("FAIL") < 0 &&
      (c.indexOf("passed") >= 0 || c.indexOf("judged by eye") >= 0 ||
       /\d+\/\d+/.test(c));
    return '<span class="tag ' + (good ? "good" : "warn") + '">' + esc(c) + "</span>";
  }
  function olderCard(row) {
    var media;
    if (row.video) {
      media = '<div class="ov" data-meta="assets/runs/' + row.label + '/meta.json">' +
        '<video controls preload="none" playsinline poster="' +
        esc((row.posters && row.posters[0]) || "") + '" aria-label="' +
        esc(row.arm_name + " older run") + '"><source src="' + esc(row.video) +
        '" type="video/mp4"></video></div>';
    } else if (row.stills && row.stills.length) {
      var cls = row.stills.length === 1 ? " one"
        : row.stills.length === 2 ? " two" : " grid4";
      media = '<div class="card-stills' + cls + '">' + row.stills.map(function (p) {
        return '<img src="' + esc(p) + '" alt="" loading="lazy">';
      }).join("") + "</div>";
    } else {
      media = '<div class="media-empty">No video or still recorded for this ' +
        "run — numbers only.</div>";
    }
    var tags = checkerTag(row.checker) +
      '<span class="tag">' + esc(row.effort) + "</span>" +
      '<span class="tag">' + esc(row.machine_sub) + "</span>" +
      '<span class="tag">wall ' + esc(fmtWall(row.wall_s)) + "</span>" +
      (row.stopped_at ? '<span class="tag">stopped at ' + esc(row.stopped_at) +
        " of budget</span>" : "");
    var eye = row.eye
      ? '<p class="eyeball"><b>By eye</b> (' + esc(row.eye[1]) + "): " +
        esc(row.eye[0]) + "</p>"
      : "";
    var notes = (row.notes || []).map(function (n) {
      return '<p class="eyeball"><b>Note</b> (' + esc(n[1]) + "): " + esc(n[0]) + "</p>";
    }).join("");
    var live = row.live
      ? '<p class="live-row"><a class="btn" href="' + esc(row.live) +
        '" target="_blank" rel="noopener">Open it live — orbit and walk ' +
        "(new tab)</a></p>"
      : "";
    return '<article class="card mini" id="run-' + row.label + '">' +
      '<div class="card-media">' + media + "</div>" +
      '<div class="card-body">' +
      '<h4 class="card-title">' + esc(row.arm_name) +
      ' <span class="effort-tag">' + esc(row.effort) + "</span></h4>" +
      '<div class="badges">' + tags + "</div>" + eye + notes +
      '<p class="facts"></p>' + live + "</div></article>";
  }

  function loadOlder(app) {
    var grid = document.querySelector('[data-older-grid="' + app + '"]');
    if (!grid || grid.getAttribute("data-loaded") === "1") return Promise.resolve();
    grid.setAttribute("data-loaded", "1");
    return siteData().then(function (rows) {
      if (!rows) {
        grid.innerHTML = '<p class="older-note">data/site-data.json could not be loaded.</p>';
        return;
      }
      grid.innerHTML = rows.filter(function (r) { return r.arm === app; })
        .map(olderCard).join("");
      if (window.ovRefresh) window.ovRefresh();
    });
  }

  // details toggle does not bubble; bind per element
  Array.prototype.forEach.call(
    document.querySelectorAll("details.older"), function (d) {
      d.addEventListener("toggle", function () {
        if (d.open) loadOlder(d.getAttribute("data-app"));
      });
    });

  // deep link into an older run that is not in the page source yet
  function ensureRun(label, done) {
    siteData().then(function (rows) {
      var row = rows && rows.filter(function (r) { return r.label === label; })[0];
      if (!row) { done(); return; }
      var d = document.querySelector(
        'details.older[data-app="' + row.arm + '"]');
      if (d) d.open = true;
      loadOlder(row.arm).then(done);
    });
  }

  function centerEl(el) {
    var view = el.closest ? el.closest(".view") : null;
    if (view && view.hidden) show(view.id.replace(/^view-/, ""), false);
    var d = el.closest ? el.closest("details") : null;
    if (d) d.open = true;
    function center() { if (el.scrollIntoView) el.scrollIntoView({ block: "center" }); }
    center();
    // lazy media above the target loads and shifts the layout after this
    // first pass; re-center once so the target is actually in view
    setTimeout(center, 300);
  }

  // Deep links: #run-<label> may point inside a hidden view, a collapsed
  // <details>, or an older run not in the page source yet.
  function gotoHash() {
    var h = "";
    try { h = decodeURIComponent(location.hash.slice(1)); } catch (e) { return; }
    if (!h) { show("machines", false); return; }
    if (h === "machines" || h === "apps") { show(h, false); return; }
    var el = document.getElementById(h);
    if (!el && h.indexOf("run-") === 0) {
      ensureRun(h.slice(4), function () {
        var el2 = document.getElementById(h);
        if (el2) centerEl(el2);
      });
      return;
    }
    if (!el) return;
    centerEl(el);
  }

  window.addEventListener("hashchange", gotoHash);

  // initial state
  if (location.hash) gotoHash(); else show("machines", false);

  // reveal on scroll, unless the user prefers reduced motion
  var reduce = window.matchMedia &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (!reduce && "IntersectionObserver" in window) {
    var targets = document.querySelectorAll(
      ".strip, .machine, .lead-hero, .archive, .pair");
    Array.prototype.forEach.call(targets, function (el) {
      el.classList.add("reveal");
    });
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) {
          en.target.classList.add("in");
          io.unobserve(en.target);
        }
      });
    }, { rootMargin: "0px 0px -8% 0px" });
    Array.prototype.forEach.call(targets, function (el) { io.observe(el); });
  }
})();