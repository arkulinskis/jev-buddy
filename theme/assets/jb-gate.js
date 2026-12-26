/* The decision gate in 3D (landing and Tools -> Threshold simulator). Every block is one decision from the data it gets:
   it stands at its confidence, from 0 on the left to 1 on the right. The "act" gate stands at the threshold.
     right of the gate + right answer = automatic (ink)      right of the gate + wrong answer = slipped through (red)
     between the confirm and the act gate = someone confirms (mid grey)      left of it = a person decides (light grey)
   JB.gate(el, json) -> { set(actStep, confirmStep), drop(i), counts() }
     json = {blocks: [[bucket 0..100, right 1|0], ..], act, confirm}   buckets and steps are calib.py's, so the picture and
     the numbers beside it (calib.sim) can't disagree; counts() is what the picture shows, for the tests.
   Uses nd-stage.js; the still picture (an SVG with the same blocks) stays without WebGL. Changing a threshold is always
   also possible with the slider under it. */
(function () {
  'use strict';
  var JB = window.JB, W = 10.4, BIN = 2, BINS = 51;   // track length; 2 hundredths per column
  function layout(blocks) {   // column, height and depth of every block: a histogram, right answers first, wrong on top
    var cols = [], i;
    for (i = 0; i < BINS; i++) cols.push([]);
    blocks.forEach(function (b, k) { cols[Math.min(BINS - 1, Math.floor(b[0] / BIN))].push(k); });
    var most = Math.max.apply(null, cols.map(function (c) { return c.length; }).concat([1]));
    var deep = Math.max(2, Math.min(5, Math.ceil(most / 14))), high = Math.ceil(most / deep);
    var place = new Array(blocks.length);
    cols.forEach(function (c, x) {
      c.sort(function (a, b) { return blocks[b][1] - blocks[a][1] || blocks[a][0] - blocks[b][0]; });
      c.forEach(function (k, n) { place[k] = { x: x, y: Math.floor(n / deep), z: n % deep }; });
    });
    return { place: place, deep: deep, high: high };
  }
  function kind(b, act, confirm) { return b[0] >= act ? (b[1] ? 'auto' : 'wrong') : b[0] >= confirm ? 'confirm' : 'human'; }

  JB.gate = function (el, json) {
    var d = JSON.parse(json), blocks = d.blocks, act = d.act, confirm = Math.min(d.confirm, d.act);
    var L = layout(blocks), still = el.querySelector('.nd-still'), labels = el.querySelector('.nx-g-labels');
    var stage = null, S = null;

    /* the still picture */
    function svg() {
      var w = 520, h = 250, base = 214, cw = w / BINS, uh = Math.min(9, 170 / L.high / 1), out = '';
      var cols = {};
      blocks.forEach(function (b, k) { var x = L.place[k].x, t = kind(b, act, confirm); (cols[x] = cols[x] || {})[t] = (cols[x][t] || 0) + 1; });
      Object.keys(cols).forEach(function (x) {
        var y = base;
        ['human', 'confirm', 'auto', 'wrong'].forEach(function (t) {
          var n = cols[x][t]; if (!n) return;
          var hh = n / L.deep * uh; y -= hh;
          out += '<rect class="g-' + t + '" x="' + (x * cw + .6).toFixed(1) + '" y="' + y.toFixed(1) + '" width="' + (cw - 1.2).toFixed(1) + '" height="' + hh.toFixed(1) + '"/>';
        });
      });
      function gate(s, c) { var x = Math.min(BINS, s / BIN) * cw; return '<line class="' + c + '" x1="' + x + '" x2="' + x + '" y1="18" y2="' + base + '"/>'; }
      still.innerHTML = '<svg viewBox="0 0 ' + w + ' ' + h + '" preserveAspectRatio="xMidYMid meet" aria-hidden="true">' + out + '<line class="g-base" x1="0" x2="' + w + '" y1="' + base + '" y2="' + base + '"/>' +
        (confirm < act ? gate(confirm, 'g-line2') : '') + gate(act, 'g-line') + '</svg>';
    }

    function build(ctx) {
      var T = ctx.THREE, scene = ctx.scene, R = ctx.renderer, cw = W / BINS, size = cw * .86, uh = Math.min(cw, 3.3 / L.high);
      R.shadowMap.enabled = true; R.shadowMap.type = T.PCFSoftShadowMap;
      scene.add(new T.HemisphereLight(0xffffff, 0x888888, 1.5));
      var sun = new T.DirectionalLight(0xffffff, 2.1); sun.position.set(-4, 9, 6); sun.castShadow = true;
      sun.shadow.mapSize.set(1024, 1024); var c = sun.shadow.camera; c.left = -7; c.right = 7; c.top = 6; c.bottom = -4; c.far = 24; sun.shadow.bias = -.002;
      scene.add(sun);
      var floor = new T.Mesh(new T.PlaneGeometry(40, 20), new T.ShadowMaterial({ opacity: .2 })); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
      var mesh = new T.InstancedMesh(new T.BoxGeometry(size, uh * .88, size), new T.MeshLambertMaterial({ color: 0xffffff }), Math.max(1, blocks.length));
      mesh.castShadow = mesh.receiveShadow = true; mesh.count = blocks.length; mesh.frustumCulled = false; scene.add(mesh);
      var depth = L.deep * cw, gateH = Math.max(1.5, L.high * uh + .55);
      function plate(thick) {   // an open frame across the track: the blocks stand on both sides of it
        var g = new T.Group(), m = new T.MeshLambertMaterial({ color: 0x111111 }), z = depth / 2 + .28;
        [[0, gateH / 2, -z, gateH], [0, gateH / 2, z, gateH]].forEach(function (p) { var b = new T.Mesh(new T.BoxGeometry(thick, p[3], thick), m); b.position.set(p[0], p[1], p[2]); b.castShadow = true; g.add(b); });
        var top = new T.Mesh(new T.BoxGeometry(thick, thick, z * 2 + thick), m); top.position.y = gateH; top.castShadow = true; g.add(top);
        var sill = new T.Mesh(new T.BoxGeometry(thick, .02, z * 2 + thick), m); sill.position.y = .01; g.add(sill);
        g.userData.m = m; scene.add(g); return g;
      }
      var gAct = plate(.09), gConf = plate(.045);
      var tick = new T.Group(), tm = new T.MeshBasicMaterial({ color: 0x888888 });
      for (var i = 0; i <= 10; i++) { var t = new T.Mesh(new T.BoxGeometry(.02, .012, i % 5 ? .12 : .26), tm); t.position.set(-W / 2 + W * i * 10 / BIN / BINS, .006, depth / 2 + .45); tick.add(t); }
      scene.add(tick);

      var pos = blocks.map(function (b, k) { var p = L.place[k]; return [-W / 2 + (p.x + .5) * cw, (p.y + .5) * uh, (p.z - (L.deep - 1) / 2) * cw]; });
      var y = new Float32Array(blocks.length), v = new Float32Array(blocks.length), wait = new Float32Array(blocks.length), hot = new Float32Array(blocks.length);
      var M = new T.Matrix4(), col = {}, C = new T.Color(), busy = true, at = [xOf(act), xOf(confirm)], moving = !matchMedia('(prefers-reduced-motion: reduce)').matches;
      function xOf(step) { return -W / 2 + Math.min(BINS, step / BIN) * cw; }
      blocks.forEach(function (b, k) { y[k] = moving ? 6 + (k % 7) * .3 : 0; wait[k] = moving ? k * 2.4 / blocks.length : 0; });
      function paint() {
        var ink = ctx.color('--c-ink', '#111111'), bg = ctx.color('--c-bg', '#ffffff');
        col.auto = new T.Color(ink).lerp(new T.Color(bg), .14); col.wrong = new T.Color(ctx.color('--c-brand', '#E30613'));
        col.confirm = new T.Color(ink).lerp(new T.Color(bg), .52); col.human = new T.Color(ink).lerp(new T.Color(bg), .8);
        gAct.userData.m.color.set(ink); gConf.userData.m.color.set(ink); tm.color.set(ink);
        blocks.forEach(function (b, k) { mesh.setColorAt(k, C.copy(col[kind(b, act, confirm)])); });
        mesh.instanceColor.needsUpdate = true;
        gConf.visible = confirm < act;
      }
      function place(k) {
        var p = pos[k], s = 1 + hot[k] * .5;
        M.makeScale(s, s, s); M.setPosition(p[0], p[1] + y[k], p[2] + hot[k] * .9); mesh.setMatrixAt(k, M);
      }
      function names() {   // the two words over the gates, as real text
        if (!labels) return;
        [[gAct, labels.children[0], true], [gConf, labels.children[1], confirm < act]].forEach(function (g) {
          if (!g[1]) return;
          g[1].hidden = !g[2]; if (!g[2]) return;
          var q = new T.Vector3(g[0].position.x, gateH + .16, 0).project(ctx.camera), w = el.clientWidth, half = g[1].offsetWidth / 2;
          g[1].style.transform = 'translate(' + Math.round(Math.max(half, Math.min(w - half, (q.x + 1) / 2 * w)) - half) + 'px,' + Math.round((1 - q.y) / 2 * el.clientHeight - g[1].offsetHeight) + 'px)';
        });
      }
      S = {
        paint: paint, wake: function () { busy = true; },
        drop: function (k) { hot[k] = 1; y[k] = moving ? 3.4 : 0; v[k] = 0; wait[k] = 0; busy = true; }
      };
      paint(); el.classList.add('nx-g-3d');
      return {
        retint: paint,
        resize: function (w, h) {   // the whole track always fits
          var cam = ctx.camera, need = (W / 2 + .5) / Math.tan(cam.fov * Math.PI / 360) / (w / h), dist = Math.max(6.6, need * 1.03);
          cam.position.set(-dist * .1, 1.5 + dist * .33, dist * .95); cam.lookAt(0, gateH * .56, 0); cam.updateMatrixWorld(); names();
        },
        frame: function (t, dt) {
          var goal = [xOf(act), xOf(confirm)], k, slide = false;
          for (k = 0; k < 2; k++) { var gap = goal[k] - at[k]; at[k] = !moving || Math.abs(gap) < .002 ? goal[k] : at[k] + gap * Math.min(1, dt * 14); if (at[k] !== goal[k]) slide = true; }
          if (gAct.position.x !== at[0] || gConf.position.x !== at[1]) { gAct.position.x = at[0]; gConf.position.x = at[1]; names(); }
          if (!busy) return;
          busy = false;
          for (k = 0; k < blocks.length; k++) {
            if (wait[k] > 0) { wait[k] -= dt; busy = true; }
            else if (y[k] > 0 || v[k]) { v[k] -= 22 * dt; y[k] += v[k] * dt; if (y[k] <= 0) { y[k] = 0; v[k] = v[k] < -2.4 ? -v[k] * .22 : 0; } busy = true; }
            else if (hot[k] > 0) { hot[k] = moving ? Math.max(0, hot[k] - dt * .45) : 1; if (moving) busy = true; }
            place(k);
          }
          mesh.instanceMatrix.needsUpdate = true;
        }
      };
    }
    svg();
    if (window.ND) stage = ND.stage(el, { build: build, fov: 30, camera: [-1.4, 5, 13], look: [0, 1.2, 0] });
    var theme = new MutationObserver(function () { if (!el.isConnected) return theme.disconnect(); if (S) S.paint(); if (stage) stage.redraw(); });
    theme.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme', 'class'] });
    function seen() { if (S) S.paint(); svg(); if (stage) stage.redraw(); }
    return {
      set: function (a, c) { act = a; confirm = Math.min(c, a); seen(); },
      drop: function (i) { if (S) { S.drop(i); if (stage) stage.redraw(); } },
      counts: function () { var n = { auto: 0, wrong: 0, confirm: 0, human: 0 }; blocks.forEach(function (b) { n[kind(b, act, confirm)]++; }); return JSON.stringify(n); },
      dispose: function () { theme.disconnect(); if (stage) stage.dispose(); }
    };
  };
})();
