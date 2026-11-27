# Jev Buddy

Jev Buddy is a free, multipage developer guide to **Jev**, TypeSafe AI's "System One" decision model: you send it
state (text or JSON) and typed questions (choice, noul, score), and it returns typed answers with calibrated probabilities
instead of text. The site explains everything a developer needs (with code in Python, TypeScript, curl and TypeSafe's SDK),
shows twelve business use cases with routing code and costs, and has a playground, saved "recipes" and calculators.
It is an independent guide, not affiliated with TypeSafe or OpenRouter. Built on [Anvil](https://anvil.works).

- **App repo:** github.com/arkulinskis/jev-buddy (branch `master`). Anvil pulls `master`.
- **Live:** https://jev-buddy.anvil.app

## What it does

**For everyone (no account needed):**
- **Landing** (`#landing`): animated "decision terminal" hero, key numbers ($0.042/M input tokens, $0 output, ~0.21 s),
  LLM vs Jev comparison, the three primitives, use cases, audiences, FAQ.
- **Guide** (`#learn`, `#learn/<chapter>`): 16 chapters in 4 groups (Start here, The three primitives, Build, Reference):
  what Jev is, quickstart, request anatomy + `ask()` helper, choice, noul, score, support inbox, extracting information,
  confidence and thresholds, production, providers and SDKs, self-hosting with open-source alternatives, writing good
  questions, patterns, gotchas, sources.
  Sticky chapter list, read ticks + progress (browser), code tabs that remember your language, copy buttons.
- **Use cases** (`#examples`, `#examples/<slug>`): 12 business examples (support inbox, lead scoring, injection guard,
  agent tool gate, moderation, expenses, RAG filter, claims, reviews, churn, reply sorting, contract clauses) with the
  problem, the state, the request in 5 languages, illustrative answers, routing code, tips and monthly cost.
- **Playground** (`#playground`, `#playground/recipe/<id>`): visual builder for state + questions, templates from the use
  cases, live validation, Answers / Request / Code tabs, Ctrl+Enter. Answers come from a clearly labelled in-browser
  **simulator** (keyword overlap, not Jev) unless an admin has switched **live runs** on; then signed-in members get real
  Jev answers through OpenRouter (server-side key, per-person and daily limits).
  **Share** (anyone, no account): a link with the request packed inside it (`#playground/s/<code>`, nothing stored on
  the server) plus a "Try it in Jev Buddy" README badge (Markdown or HTML, `theme/assets/badge.svg`). Opening a link
  loads that request and offers "Restore my previous draft"; a broken link says so kindly.
- **Recipes** (`#recipes`, `#recipes/<id>`): community gallery of shared requests (search, category, Top/New, likes,
  forks), detail page with code; 12 demo recipes from fictional people.
- **Open source** (`#opensource`, `#opensource/<section>`): open-source alternatives to Jev that run on your own machine,
  so the text never goes to TypeSafe or OpenRouter: Laya, Ollaya, Kev (+ kev-onnx for CPU), jevos, d1-omni-600M, SemIf
  and Von (archived). A hardware picker (CPU, Mac, NVIDIA GPU, Node.js, app), a comparison table (licence, size,
  server, authors' accuracy vs Jev), install + run + call steps for each (pip, Docker, Windows, Node), "the one-line
  switch" (same `POST /v1/systemone` request, new base URL), building your own from any open LLM, a safety checklist
  for putting a server online (keys, 127.0.0.1, HTTPS via Caddy or a tunnel), a script to compare models on your own
  labelled data, and sources (checked 5 Nov 2026). Every generated code sample also has a **Self-hosted** tab.
- **Tools** (`#tools/cost`, `#tools/confidence`, `#tools/thresholds`): cost calculator vs an editable LLM baseline
  (prefilled from a use case via `#tools/cost/<volume>/<tokens>/<questions>`), confidence calculator with TypeSafe's
  formulas, threshold simulator on synthetic data or **My data** (`#tools/thresholds/mine`): paste or pick a CSV of
  labelled answers (`confidence,correct` or `predicted,actual,confidence`), get a reliability chart, accuracy, ECE,
  Brier score, a plain verdict on the 0.9+ band and "Use the cheapest thresholds". The rows stay in the browser
  (client_code/calib.py; never stored or sent).
- **Search palette** (header button, More sheet, Ctrl/Cmd+K or "/"): chapters and their sections
  (`#learn/<chapter>/<section>`), gotchas, error codes (400, 402, 429, 5xx, 524/529 with the guide's fixes), use
  cases, Open source sections and tools; keyboard-only, popular picks when empty, Submit feedback when nothing matches.
- Feedback form, Privacy & Terms, light/dark theme, phone tab bar with a "More" sheet.

**For members:** save recipes from the playground (private or shared), edit their own, fork others', like, delete
(`#recipes/mine`); live playground runs when switched on.

**For admins** (`#admin`; your admin email (App Secret `admin_emails`) becomes an admin on first sign-in):
- **Overview:** members, feedback, recipes, live runs today.
- **Feedback inbox:** New / Read / Done, private notes.
- **Users:** search, make admin, disable an account.
- **Jev API:** choose where live runs go: **Jev through OpenRouter** (paste an OpenRouter key and model) or **your own
  open-source server** (its public HTTPS address, an optional server key, an optional model name; localhost and
  private addresses are refused because Anvil can't reach them). Keys are stored server-side, never sent to browsers,
  and the OpenRouter key is never sent to your server. Daily cap, per-person hourly limit, live on/off, test call,
  usage (runs, errors, cost, latency). Off by default.
- **Recipes:** hide or show shared recipes (private ones are never listed).
- **Demo data:** demo people and recipes; remove or reload.

## Setting it up in Anvil (once)

1. In the Anvil editor: **Create app → Clone from GitHub**, and paste `https://github.com/arkulinskis/jev-buddy`.
2. **Users** service: email + password and "Continue with Google", sign-up allowed (already set in `anvil.yaml`; check it).
3. Open the app in the editor. If it shows a **Schema Mismatch** alert, choose **"The schema of the source code is correct"** so Anvil creates the tables.
4. **Run** it and sign up with **your admin email** (App Secret `admin_emails`) straight away (that account becomes the admin).
5. **Publish** (Publish → public URL, or your own domain).
6. Optional: **Admin → Jev API**, paste an OpenRouter key and switch live runs on, so members get real Jev answers in the playground.

## Support this app (optional, $5 / $15 / $34 once)

Supporter payments only: nothing in Jev Buddy is locked, and nobody is asked to pay. A quiet "Support this app" link on the Profile page (signed-in people only) opens a small choice
($5 / $15 / $34, products in `server_code/items_config.py`, kind "support") that goes to Stripe Checkout. Supporters see
a small thank-you line on their Profile. It is **off until the App Secret `stripe_secret_key` is set**: until then
the link stays hidden and the app looks exactly as before. Admin > Overview > **Item sales** lists the payments
(refund, cancel, grant). Setup: `APP_MAKER/money/lifetime/STRIPE_SETUP.md`. Shared kit files (same in every app,
change them in APP_MAKER/template-forms): `server_code/Items.py`, `client_code/items.py`, `client_code/Dialogs/ItemOffer`,
`client_code/Dialogs/ItemSales`, `tools/testing/test_items.py`, `tools/ui/items.js`; this app's own: `client_code/support.py`.

<!-- libraries:start -->
## Libraries and outside services

What this project uses besides its own code. Generated by `APP_MAKER/tools/libraries.py`; to change it, edit `APP_MAKER/libraries/catalog.py` and re-run the script.

| Name | How it gets in | Used here for |
|---|---|---|
| [OpenRouter](https://openrouter.ai) | Outside web service | One API in front of many AI models (Claude, GPT, Llama...), paid per use. |
| [YouTube embeds](https://developers.google.com/youtube/player_parameters) | Outside web service | Plays a YouTube video inside the page (the privacy-friendlier youtube-nocookie address). |
| [Google Fonts](https://fonts.google.com) | Loaded from a CDN | Inter, JetBrains Mono, Space Grotesk |

**Built into the browser:** localStorage, Clipboard, IntersectionObserver.

**Anvil platform:** Anvil, Anvil Data Tables, Anvil Email, Anvil JS bridge (anvil.js), Anvil Secrets, Anvil Users, Anvil Google service, Anvil HTTP, Anvil timezones (anvil.tz), Anvil Media.

**Build and test tools (not shipped):** axe-core, Node.js, Headless Chrome (DevTools Protocol), PyYAML.

<!-- libraries:end -->

## Working on it

Native Anvil Forms (branch `forms`, Nov 2026): the folder is the Anvil app; pushing is the deploy. Code map: `APP_MAP.md`.

```
python tools/check.py                              # Anvil's validator, JS syntax, asset hashes, server tests -> ALL CHECKS PASSED
python -I tools/ui_test.py                         # the smoke test in the local Anvil App Server (Docker) -> ALL UI TESTS PASSED
python tools/assets.py                             # after changing anything in theme/assets (cache-busting hashes, icons.css)
```

## Project layout

```
client_code/    startup.py, router.py (addresses), state.py, auth.py, jb.py (the engine's door + playground rules), legal.py
                Layouts/Shell, Pages/ (Landing, Learn, Examples, Playground, Recipes, Opensource, Tools, Auth, Profile, Admin),
                Items/ (RepeatingPanel rows), Components/ (Rich = engine HTML, Hero = the decision terminal), Dialogs/SaveRecipe
server_code/    common.py, Accounts.py, Feedback.py, Admin.py, DemoData.py, Jev.py, Recipes.py, legal_server.py, seo_routes.py
theme/assets/   app.css (tokens + pages + role layer), icons.css (generated), app-kit.js, jb.js (the engine: code blocks, answer
                cards, simulator, code generator, use cases), jb-content.js (the 16 chapters, the open-source sections, the hero
                animation), legal-kit.js, icons and pictures
tools/          check.py, assets.py, build_icons.py, make_icons.py, ui_test.py + ui/smoke.js, live/drive.mjs, testing/
```
