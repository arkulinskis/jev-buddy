/* The code lab (#run) and the dated labels on code blocks.
   JB.stampHtml(ctx) / JB.setStatus(json)   "Checked against the docs on ..." and "Run on ..." (only from recorded runs)
   JB.lab.editor(box, code, onChange)       a plain textarea with coloured code behind it; returns {get, set}
   JB.lab.run(code, opts)                   runs typed JavaScript in a sandboxed frame + worker, never on the server
   JB.lab.answer(url, init, opts)           the stand-in that replies to fetch(): checks the request like the docs say,
                                            then gives a recorded answer (request unchanged) or a simulated one
   Nothing here talks to a model or to any server. Every reply says what it is: recorded, simulated or our own check. */
(function () {
  'use strict';
  var JB = window.JB, KB = JB.KB, esc = UI.esc;
  var MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  KB.EXAMPLES = JB.EXAMPLES.map(function (e) { return { id: e.slug, title: e.title, blurb: e.tagline, req: { state: e.state, questions: e.questions } }; });
  JB.day = function (iso) { var p = String(iso || '').split('-'); return p.length === 3 ? (+p[2]) + ' ' + MONTHS[p[1] - 1] + ' ' + p[0] : ''; };
  JB.today = function () { return new Date().toISOString().slice(0, 10); };
  function daysOld(iso) { return Math.floor((Date.now() - new Date(iso + 'T12:00:00Z').getTime()) / 864e5); }
  function ver(text) {   // the newest Jev version named in the text (a file may name older ones too, to compare them)
    var best = null, re = /jev-(\d+)\.(\d+)/g, m;
    while ((m = re.exec(String(text || '')))) if (!best || older(best, [+m[1], +m[2]])) best = [+m[1], +m[2]];
    return best;
  }
  function older(a, b) { return !!a && !!b && (a[0] < b[0] || (a[0] === b[0] && a[1] < b[1])); }

  /* ------------------------------------------------------------------ labels */
  var STATUS = { runs: {}, newest: KB.newest };
  JB.stampInfo = function (at, code, run) {
    var out = { checked: at, old: daysOld(at) > KB.staleDays, why: '', run: null };
    if (out.old) out.why = 'not checked for ' + daysOld(at) + ' days';
    var v = ver(code);
    if (older(v, STATUS.newest.v)) { out.old = true; out.why = 'written for Jev ' + v.join('.') + '; ' + STATUS.newest.name + ' is out'; }
    var r = run && STATUS.runs[run];
    if (r) out.run = { model: r.model, at: r.at, own: r.own, old: older(ver(r.model), STATUS.newest.v) };
    return out;
  };
  function inner(at, code, run, sends) {
    var s = JB.stampInfo(at, code, run);
    return '<span' + (s.old ? ' class="old"' : '') + '>' + (s.old ? 'May be out of date (' + esc(s.why) + '). ' : '') + 'Checked against the docs on ' + JB.day(s.checked) + '</span>' +
      (s.run ? '<span class="' + (s.run.old ? 'old' : 'ran') + '">Run on ' + esc(s.run.model) + ', ' + JB.day(s.run.at) + (s.run.own ? ' (own server)' : '') + (s.run.old ? ', before ' + esc(STATUS.newest.name) : '') + '</span>'
        : sends ? '<span>Not run by us yet</span>' : '');
  }
  JB.stampHtml = function (st, blocks) {
    if (!st || !st.at) return '';
    var code = blocks.map(function (b) { return b.code; }).join('\n');
    var sends = /decisions|systemone|system_one|systemOne|\bask\(/.test(code), v = ver(code);
    return '<div class="nx-stamp" data-nx-stamp="' + esc([st.at, v ? 'jev-' + v.join('.') : '', st.run || '', sends ? 1 : ''].join('|')) + '">' + inner(st.at, v ? 'jev-' + v.join('.') : '', st.run, sends) +
      '<a href="#changes/checks" data-go="changes/checks">All dates</a></div>';
  };
  JB.setStatus = function (json) {   // from the server (Snippets.snippet_status), after the page is up
    try { var s = JSON.parse(json); STATUS.runs = s.runs || {}; if (s.newest && s.newest.v) STATUS.newest = s.newest; } catch (e) { return; }
    document.querySelectorAll('[data-nx-stamp]').forEach(function (el) {
      var p = el.getAttribute('data-nx-stamp').split('|'), a = el.querySelector('a');
      el.innerHTML = inner(p[0], p[1], p[2], p[3]); if (a) el.appendChild(a);
    });
  };
  /* every date in one list, for #changes/checks */
  JB.allChecks = function () {
    var rows = (JB.CHAPTERS || []).map(function (c) {
      var k = KB.CHAPTERS[c.id] || {}, code = '';
      try { code = c.body(); } catch (e) { code = ''; }
      return { title: c.title, go: 'learn/' + c.id, info: JB.stampInfo(k.at, code.replace(/<[^>]+>/g, ''), k.run), src: k.src };
    });
    rows.push({ title: 'Code made by the playground, use cases and recipes', go: 'playground', info: JB.stampInfo(KB.CHECKS.request.at, JB.MODEL), src: KB.CHECKS.request.src });
    rows.push({ title: 'Starter projects and the daily cap', go: 'starters', info: JB.stampInfo(KB.CHECKS.starter.at, JB.MODEL), src: KB.CHECKS.starter.src });
    rows.push({ title: 'Open source page', go: 'opensource', info: JB.stampInfo(KB.CHECKS.opensource.at, ''), src: KB.CHECKS.opensource.src });
    KB.RUNS.concat(KB.EXAMPLES || []).forEach(function (r) { rows.push({ title: 'Example: ' + r.title, go: 'run/' + r.id, info: JB.stampInfo(KB.CHECKS.request.at, JB.MODEL, r.id), src: KB.CHECKS.request.src }); });
    return JSON.stringify(rows);
  };

  /* ------------------------------------------------------------------ the editor */
  var lab = JB.lab = {};
  lab.editor = function (box, code, onChange) {
    box.innerHTML = '<div class="nx-ed"><pre aria-hidden="true"><code></code></pre><textarea spellcheck="false" autocomplete="off" autocapitalize="off" autocorrect="off" wrap="off" aria-label="JavaScript code, you can edit it" data-no-keep="1"></textarea></div>';
    var ta = box.querySelector('textarea'), out = box.querySelector('code'), pre = box.querySelector('pre');
    function draw() {
      out.innerHTML = JB.hl(ta.value, 'js') + '\n';
      ta.style.height = 'auto'; ta.style.height = pre.offsetHeight + 'px'; pre.scrollLeft = ta.scrollLeft;
    }
    ta.value = code; ta.addEventListener('input', function () { draw(); if (onChange) onChange(ta.value); });
    ta.addEventListener('scroll', function () { pre.scrollLeft = ta.scrollLeft; });
    draw();
    return { get: function () { return ta.value; }, set: function (v) { ta.value = v; draw(); }, focus: function () { ta.focus(); } };
  };

  /* plain JavaScript for any request: the use cases and the playground's draft open here as code */
  function lit(v, pad) {
    var next = pad + '  ';
    if (Array.isArray(v)) return v.length ? '[\n' + v.map(function (x) { return next + lit(x, next); }).join(',\n') + ',\n' + pad + ']' : '[]';
    if (v && typeof v === 'object') {
      var keys = Object.keys(v);
      return keys.length ? '{\n' + keys.map(function (k) { return next + (/^[A-Za-z_$][\w$]*$/.test(k) ? k : JSON.stringify(k)) + ': ' + lit(v[k], next); }).join(',\n') + ',\n' + pad + '}' : '{}';
    }
    return JSON.stringify(v);
  }
  lab.codeFor = function (req) {
    return 'const KEY = "no-key-needed-here";   // in your own code: process.env.OPENROUTER_API_KEY\n\n' +
      'const res = await fetch("' + JB.ENDPOINT + '", {\n  method: "POST",\n  headers: { Authorization: `Bearer ${KEY}`, "Content-Type": "application/json" },\n  body: JSON.stringify(' +
      lit({ model: JB.MODEL, state: req.state, questions: req.questions }, '  ') + '),\n});\n\n' +
      'if (!res.ok) throw new Error(`${res.status}: ${await res.text()}`);\nconst { answers } = await res.json();\n' +
      'for (const [name, a] of Object.entries(answers)) {\n  console.log(name, "=", a.choice ?? a.noul ?? a.score, a.confidence === undefined ? "" : `(confidence ${a.confidence})`);\n}';
  };
  lab.get = function (id) {   // a run, a use case, or the playground's draft ("draft")
    var r = KB.RUNS.concat(KB.EXAMPLES).filter(function (x) { return x.id === id; })[0];
    return r ? Object.assign({ code: lab.codeFor(r.req), tryit: [] }, r) : null;
  };

  /* ------------------------------------------------------------------ the stand-in */
  function same(a, b) {   // equal as JSON, whatever the key order
    if (a === b) return true;
    if (!a || !b || typeof a !== 'object' || typeof b !== 'object' || Array.isArray(a) !== Array.isArray(b)) return false;
    var ka = Object.keys(a), kb = Object.keys(b);
    return ka.length === kb.length && ka.every(function (k) { return Object.prototype.hasOwnProperty.call(b, k) && same(a[k], b[k]); });
  }
  function fail(status, message, meta) { return { status: status, kind: 'check', body: { error: { code: status, message: message, metadata: meta || {} } } }; }
  lab.check = function (url, init) {   // -> {error} or {body, notes}
    var notes = [], u = String(url), headers = {}, body;
    Object.keys(init.headers || {}).forEach(function (k) { headers[k.toLowerCase()] = String(init.headers[k]); });
    var own = /\/v1\/systemone\/?$/.test(u) && !/openrouter\.ai|typesafe\.ai|nano-gpt\.com/.test(u);
    if (/chat\/completions/.test(u)) return { error: fail(400, 'Jev is a decision model, not a chat model. Post to https://openrouter.ai/api/v1/decisions.') };
    if (!own && !/^https:\/\/(openrouter\.ai\/api\/(v1|alpha)\/decisions|openrouter\.ai\/api\/v1\/systemone|api(\.us)?\.typesafe\.ai\/v1\/systemone|api\.nano-gpt\.com\/api\/v1\/(decisions|systemone))\/?$/.test(u)) return { error: fail(404, 'Not found: ' + u.slice(0, 120)) };
    if (/\/alpha\//.test(u)) notes.push('The alpha address still works, but /api/v1/decisions is the stable one.');
    if (String(init.method || 'GET').toUpperCase() !== 'POST') return { error: fail(405, 'Use POST, not ' + (init.method || 'GET') + '.') };
    if (!own && !/^Bearer \S+/.test(headers.authorization || '')) return { error: fail(401, 'Missing or malformed Authorization header. Send: Bearer <key>.') };
    try { body = JSON.parse(init.body); } catch (e) { return { error: fail(400, 'The body is not valid JSON: ' + e.message) }; }
    if (!body || typeof body !== 'object' || Array.isArray(body)) return { error: fail(400, 'The body must be a JSON object with state and questions.') };
    if (body.messages) return { error: fail(400, 'This body is for a chat model. Send state and questions, not messages.') };
    if (!own && typeof body.model !== 'string') return { error: fail(400, 'model is missing, for example "typesafe/jev-1.16".') };
    if (body.state === undefined || body.state === null || body.state === '') return { error: fail(400, 'state is missing: the text or JSON to decide about.') };
    var q = body.questions, names = q && typeof q === 'object' && !Array.isArray(q) ? Object.keys(q) : [];
    if (!names.length) return { error: fail(400, 'questions must be an object with at least one named question.') };
    for (var i = 0; i < names.length; i++) {
      var n = names[i], x = q[n] || {}, c = x.criteria, k = c && typeof c === 'object' && !Array.isArray(c) ? Object.keys(c) : null;
      if (['noul', 'choice', 'score'].indexOf(x.type) < 0) {
        return { error: x.type === 'box' ? fail(400, 'Question "' + n + '" is a box question: those need a picture. This page only does text.') :
          fail(400, 'Question "' + n + '" has the type ' + JSON.stringify(x.type) + '. This page takes noul, choice and score.' + (/^(null|bool|boolean|yesno|yes_no|no?ull?)$/i.test(x.type || '') ? ' The yes/no type is spelled noul.' : ''), { accepted_question_types: ['noul', 'choice', 'score'] }) };
      }
      if (x.type === 'choice' && (!k || k.length < 2 || k.length > 255)) return { error: fail(400, 'Question "' + n + '": a choice needs criteria, an object with 2 to 255 options.') };
      if (x.type === 'score' && (!Array.isArray(c) || c.length < 2 || c.length > 10)) return { error: fail(400, 'Question "' + n + '": a score needs criteria, a list of 2 to 10 levels, lowest first.') };
      if (x.type === 'noul' && c != null && !k) return { error: fail(400, 'Question "' + n + '": criteria for a noul is an object with true and false.') };
      if (!x.instructions) notes.push('Question "' + n + '" has no instructions: Jev only sees the options.');
    }
    var tokens = JB.tokens(JSON.stringify(body));
    if (tokens > 64000) return { error: fail(400, 'max_tokens_exceeded: about ' + tokens.toLocaleString('en-US') + ' tokens, and a request may have 64,000.') };
    return { body: body, notes: notes, tokens: tokens };
  };
  var FAILS = {   // what "The server answers with" can play; n = the number of the call
    '401': function () { return fail(401, 'Invalid API key'); },
    '402': function () { return fail(402, 'Insufficient credits. Add more using https://openrouter.ai/credits', { limit_source: 'openrouter_credits' }); },
    '429': function (n) { var f = fail(429, 'Rate limit exceeded'); f.headers = { 'retry-after': '1' }; return n <= 2 ? f : null; },
    '500': function (n) { return n <= 2 ? fail(500, 'Internal Server Error') : null; },
    '529': function () { return fail(529, 'Overloaded'); },
    'timeout': function () { return { timeout: true, kind: 'played', status: 0 }; }
  };
  lab.answer = function (url, init, opts, n) {
    var c = lab.check(url, init), f = c.error ? null : FAILS[opts.fail] && FAILS[opts.fail](n);
    if (c.error) return Object.assign(c.error, { label: 'Our check of your request, written from the docs. No provider was asked.' });
    if (f) return Object.assign(f, { kind: 'played', label: 'A played failure, picked by you. No provider was asked.', sent: c.body });
    var ex = opts.example, unchanged = ex && ex.req && same(c.body.state, ex.req.state) && same(c.body.questions, ex.req.questions);
    var rec = unchanged && (opts.recorded || ex.rec);
    if (rec) {
      var m = ver(c.body.model), r = ver(rec.model), who = opts.recorded ? 'by this site' + (rec.own ? ' on its own server' : '') : 'by ' + rec.by;
      return { status: 200, kind: 'recorded', body: rec.reply, sent: c.body, notes: c.notes, tokens: c.tokens,
        label: 'A real answer, recorded ' + who + ' on ' + rec.model + (rec.at ? ', ' + JB.day(rec.at) : '') + '.' + (m && r && (m[0] !== r[0] || m[1] !== r[1]) ? ' Your code asks for ' + c.body.model + ', which may answer differently.' : '') };
    }
    return { status: 200, kind: 'simulated', body: JB.simulate(c.body.state, c.body.questions), sent: c.body, notes: c.notes, tokens: c.tokens,
      label: 'A simulated answer: it counts matching words and is not Jev. Use it to see the shape, not to judge the model.' };
  };

  /* what a run did, as HTML: the console, then every call with what the answer really is */
  lab.report = function (json) {
    var o = JSON.parse(json), last = o.calls[o.calls.length - 1];
    var con = o.lines.map(function (l) { return '<span class="l-' + (l[0] === 'error' ? 'err' : 'log') + '">' + esc(l[1]) + '</span>'; }).join('\n');
    var html = '<div class="nx-con"><b>Console</b><pre>' + (con || '<span class="l-none">Nothing was printed. Use console.log(...).</span>') + '</pre></div>';
    o.calls.forEach(function (c, i) {
      var cost = c.status === 200 ? c.tokens * JB.PRICE_PER_M / 1e6 : 0;
      html += '<div class="nx-call k-' + c.kind + '"><p class="nx-call-h"><b>' + (o.calls.length > 1 ? 'Call ' + (i + 1) + ': ' : '') + (c.status || 'No answer') + '</b> ' +
        '<span class="nx-tag">' + { recorded: 'Recorded', simulated: 'Simulated, not Jev', check: 'Checked here', played: 'Played failure' }[c.kind] + '</span></p>' +
        '<p>' + esc(c.label) + '</p>' + c.notes.map(function (n) { return '<p class="nx-warn">' + esc(n) + '</p>'; }).join('') +
        (c.status === 200 ? '<p class="muted">About ' + c.tokens.toLocaleString('en-US') + ' input tokens: ' + JB.money(cost) + ' on Jev, or ' + JB.money(cost * 1e6) + ' for a million of these. Our estimate, at 4 characters per token.</p>' : '') +
        (c.reply && i === o.calls.length - 1 ? '<details' + (c.status === 200 ? '' : ' open') + '><summary>The reply</summary>' + JB.code({ lang: 'json', label: 'reply.json', code: JSON.stringify(c.reply, null, 2) }) + '</details>' : '') + '</div>';
    });
    if (!o.calls.length) html += '<p class="muted">Your code made no request.</p>';
    if (last && last.sent && last.sent.questions && last.status === 200) html += '<h3>The same request in your language</h3>' + JB.code(JB.genBlocks({ model: last.sent.model, state: last.sent.state, questions: last.sent.questions }));
    return html;
  };

  /* ------------------------------------------------------------------ the sandbox
     An iframe without allow-same-origin (it can't see this page, its storage or cookies) whose policy blocks every
     network request, and inside it a worker, so an endless loop can't freeze the page. */
  var WORKER = function () {
    var post = self.postMessage.bind(self), wait = {}, id = 0, lines = 0, size = 0;
    function show(v) {
      if (typeof v === 'string') return v;
      if (v instanceof Error) return String(v);
      try { var s = JSON.stringify(v, null, 2); return s === undefined ? String(v) : s; } catch (e) { return String(v); }
    }
    function say(kind) {
      return function () {
        var t = Array.prototype.map.call(arguments, show).join(' '); size += t.length;
        if (++lines > 200 || size > 20000) { if (lines === 201 || size - t.length <= 20000) post({ log: ['error', 'More output was cut off.'] }); lines = 201; return; }
        post({ log: [kind, t] });
      };
    }
    self.console = { log: say('log'), info: say('log'), debug: say('log'), warn: say('error'), error: say('error'), table: say('log') };
    self.process = { env: { OPENROUTER_API_KEY: 'no-key-needed-here', TYPESAFE_API_KEY: 'no-key-needed-here', DECISIONS_API_KEY: 'no-key-needed-here' } };
    self.fetch = function (url, init) {
      init = init || {};
      var h = {};
      if (init.headers) { if (typeof init.headers.forEach === 'function') init.headers.forEach(function (v, k) { h[k] = v; }); else Object.keys(init.headers).forEach(function (k) { h[k] = init.headers[k]; }); }
      var n = ++id;
      return new Promise(function (ok, no) {
        wait[n] = function (r) {
          if (r.timeout) { var e = new Error('The operation was aborted due to timeout'); e.name = 'TimeoutError'; return setTimeout(function () { no(e); }, 400); }
          ok(new Response(JSON.stringify(r.body), { status: r.status, headers: Object.assign({ 'Content-Type': 'application/json' }, r.headers || {}) }));
        };
        try { post({ fetch: { n: n, url: String(url), init: { method: init.method, headers: h, body: init.body == null ? null : String(init.body) } } }); } catch (e) { no(e); }
      });
    };
    ['XMLHttpRequest', 'WebSocket', 'EventSource', 'importScripts', 'indexedDB', 'caches', 'BroadcastChannel', 'WebTransport'].forEach(function (k) { try { self[k] = undefined; } catch (e) {} });
    self.onmessage = function (e) {
      if (e.data.reply) { var f = wait[e.data.reply.n]; delete wait[e.data.reply.n]; return f && f(e.data.reply.r); }
      var AsyncFunction = Object.getPrototypeOf(async function () {}).constructor;
      Promise.resolve().then(function () { return new AsyncFunction(e.data.code)(); })
        .then(function () { post({ done: 1 }); }, function (x) { post({ log: ['error', (x && x.name ? x.name + ': ' : '') + (x && x.message || x)] }); post({ done: 1 }); });
    };
  };
  var FRAME = function () {
    var w = new Worker(URL.createObjectURL(new Blob(['(' + SRC + ')()'], { type: 'text/javascript' })));
    w.onmessage = function (e) { parent.postMessage(e.data, '*'); };
    w.onerror = function (e) { parent.postMessage({ log: ['error', e.message || 'The code stopped.'] }, '*'); parent.postMessage({ done: 1 }, '*'); };
    addEventListener('message', function (e) { if (e.source === parent) w.postMessage(e.data); });
    parent.postMessage({ ready: 1 }, '*');
  };
  var LIMIT = 12000, live = null;
  lab.stop = function () { if (live) live('Stopped.'); };
  lab.run = function (code, opts) {
    opts = opts || {}; lab.stop();
    return new Promise(function (resolve) {
      var out = { lines: [], calls: [] }, frame = document.createElement('iframe'), over = false;
      function end(message) {
        if (over) return; over = true; live = null;
        if (message) out.lines.push(['error', message]);
        clearTimeout(timer); window.removeEventListener('message', hear); frame.remove();
        resolve(JSON.stringify(out));
      }
      function hear(e) {
        if (e.source !== frame.contentWindow || !e.data) return;
        var d = e.data;
        if (d.ready) frame.contentWindow.postMessage({ code: String(code) }, '*');
        else if (d.log) out.lines.push([String(d.log[0]), String(d.log[1])]);
        else if (d.fetch) {
          if (out.calls.length >= 30) return end('Stopped after 30 calls.');
          var r = lab.answer(d.fetch.url, d.fetch.init || {}, opts, out.calls.length + 1);
          out.calls.push({ status: r.status, kind: r.kind, label: r.label, notes: r.notes || [], sent: r.sent || null, reply: r.body || null, tokens: r.tokens || 0 });
          frame.contentWindow.postMessage({ reply: { n: d.fetch.n, r: { status: r.status, body: r.body, headers: r.headers, timeout: r.timeout } } }, '*');
        } else if (d.done) end();
      }
      live = end;
      var timer = setTimeout(function () { end('Stopped after ' + LIMIT / 1000 + ' seconds. Is there a loop that never ends?'); }, LIMIT);
      window.addEventListener('message', hear);
      frame.setAttribute('sandbox', 'allow-scripts'); frame.hidden = true; frame.title = 'Code sandbox';
      frame.srcdoc = '<!doctype html><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; script-src \'unsafe-inline\' \'unsafe-eval\' blob:; worker-src blob:"><script>var SRC = ' +
        JSON.stringify(WORKER.toString()).replace(/</g, '\\u003c') + ';(' + FRAME.toString().replace(/</g, '\\x3c') + ')()<\/script>';
      document.body.appendChild(frame);
    });
  };
})();
