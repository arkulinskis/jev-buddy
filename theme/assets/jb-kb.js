/* Jev Buddy's dated facts: versions, error fixes, changes, common questions, the production checklist, the runnable
   examples and when each chapter was checked. DATA ONLY (JSON values): tools/build_kb.py copies it to
   server_code/kb_data.py, which serves /answers, /changes.xml, /changes.json and the admin's recorded runs.
   After an edit: python tools/build_kb.py. Every fact names a source in KB.SRC with the day it was read.
   "Run on" labels are never written here: they come only from runs recorded in Admin > Snippets. */
(function () {
  'use strict';
  var KB = window.JB.KB = {};

  KB.checked = '2026-12-26';
  KB.staleDays = 60;            // a check older than this is flagged
  KB.newest = { id: 'typesafe/jev-1.16', name: 'Jev 1.16', v: [1, 16] };
  KB.VERSIONS = [
    { id: 'typesafe/jev-1.16', direct: 'jev-1.16.0', name: 'Jev 1.16', date: '2026-12-16', note: 'Newest, and the first with long-term support: kept until at least 16 December 2028.', price: '$0.021 per million input tokens until 31 December 2026 (UTC), then $0.042' },
    { id: 'typesafe/jev-1.14', direct: 'jev-1.14.0', name: 'Jev 1.14', date: '2026-10-14', note: 'Better in other languages; the first with box questions about pictures.', price: '$0.042 per million input tokens' },
    { id: 'typesafe/jev-1.13', direct: 'jev-1.13.0', name: 'Jev 1.13', date: '2026-09-17', note: 'Older, still available, not being retired.', price: '$0.042 per million input tokens' }
  ];

  KB.SRC = {
    models: ['TypeSafe: Models', 'https://docs.typesafe.ai/models.md', '2026-12-26'],
    changelog: ['TypeSafe: Model changelog', 'https://docs.typesafe.ai/changelog.md', '2026-12-26'],
    tserrors: ['TypeSafe: Request rules and errors', 'https://docs.typesafe.ai/api/errors.md', '2026-12-26'],
    tsconf: ['TypeSafe: Confidence', 'https://docs.typesafe.ai/confidence.md', '2026-12-26'],
    jagged: ['TypeSafe: Model jaggedness', 'https://docs.typesafe.ai/model-jaggedness.md', '2026-12-26'],
    noul: ['TypeSafe: Noul', 'https://docs.typesafe.ai/primitives/noul.md', '2026-12-26'],
    prims: ['TypeSafe: Primitives', 'https://docs.typesafe.ai/primitives.md', '2026-12-26'],
    tsimages: ['TypeSafe: Images', 'https://docs.typesafe.ai/images.md', '2026-12-26'],
    tslegal: ['TypeSafe: Legal and data handling', 'https://docs.typesafe.ai/legal.md', '2026-12-26'],
    pysdk: ['TypeSafe Python SDK: changelog', 'https://docs.typesafe.ai/sdk/python/changelog.md', '2026-12-26'],
    pyexc: ['TypeSafe Python SDK: exceptions', 'https://docs.typesafe.ai/sdk/python/api/exceptions.md', '2026-12-26'],
    pyretry: ['TypeSafe Python SDK: retries', 'https://docs.typesafe.ai/sdk/python/api/retries.md', '2026-12-26'],
    jssdk: ['TypeSafe JavaScript SDK: changelog', 'https://docs.typesafe.ai/sdk/javascript/changelog.md', '2026-12-26'],
    n8n: ['TypeSafe: n8n quickstart', 'https://docs.typesafe.ai/cookbooks/n8n_quickstart.md', '2026-12-26'],
    ordec: ['OpenRouter: Decisions guide', 'https://openrouter.ai/docs/guides/features/decisions.md', '2026-12-26'],
    ortut: ['OpenRouter: Jev tutorial', 'https://openrouter.ai/docs/guides/community/jev-tutorial.md', '2026-12-26'],
    orsdk: ['OpenRouter: TypeSafe SDK', 'https://openrouter.ai/docs/guides/community/typesafe-sdk.md', '2026-12-26'],
    orerr: ['OpenRouter: Errors and debugging', 'https://openrouter.ai/docs/api_reference/errors-and-debugging.md', '2026-12-26'],
    orlim: ['OpenRouter: Limits', 'https://openrouter.ai/docs/api_reference/limits.md', '2026-12-26'],
    orspend: ['OpenRouter: Spend controls', 'https://openrouter.ai/docs/guides/best-practices/spend-controls.md', '2026-12-26'],
    orguard: ['OpenRouter: Guardrails', 'https://openrouter.ai/docs/guides/features/guardrails.md', '2026-12-26'],
    orzdr: ['OpenRouter: Zero data retention', 'https://openrouter.ai/docs/guides/features/zdr.md', '2026-12-26'],
    ormodel: ['OpenRouter: models list', 'https://openrouter.ai/api/v1/models?output_modalities=decisions', '2026-12-26'],
    nano: ['NanoGPT: Decisions endpoint', 'https://docs.nano-gpt.com/api-reference/endpoint/jev-decisions.md', '2026-12-26'],
    laya: ['Laya on GitHub', 'https://github.com/NandhaKishorM/laya', '2026-12-26'],
    ollaya: ['Ollaya on GitHub', 'https://github.com/ollaya-dev/ollaya', '2026-12-26'],
    kev: ['Kev on GitHub', 'https://github.com/jaredpalmer/kev', '2026-12-26'],
    jevos: ['jevos on GitHub', 'https://github.com/feder-cr/jev', '2026-12-26'],
    receptron: ['receptron/laya on GitHub', 'https://github.com/receptron/laya', '2026-12-26'],
    von: ['Von on GitHub', 'https://github.com/wfzyx/von', '2026-12-26'],
    amplitude: ['Amplitude: an analysis of Jev (September 2026)', 'https://amplitude.com/blog/jev-analysis', '2026-12-26'],
    requesty: ['Requesty: Jev 1.16 (17 December 2026)', 'https://www.requesty.ai/blog/jev-1-16-decision-model', '2026-12-26'],
    arxiv: ['arXiv 2611.22949: decision models in contact centres', 'https://arxiv.org/abs/2611.22949', '2026-12-26'],
    langgraph: ['LangGraph: Graph API', 'https://docs.langchain.com/oss/python/langgraph/graph-api', '2026-12-26'],
    node: ['Node.js: SQLite', 'https://nodejs.org/api/sqlite.html', '']
  };
  delete KB.SRC.node;

  /* Which chapters were read again against the sources, and when. Every code block in a chapter carries this date. */
  KB.CHAPTERS = {
    'what-is-jev': { at: '2026-12-26', src: ['models', 'prims'] }, quickstart: { at: '2026-12-26', src: ['ordec', 'ortut'], run: 'first-call' },
    anatomy: { at: '2026-12-26', src: ['ordec', 'models'] }, choice: { at: '2026-12-26', src: ['prims', 'models'] }, noul: { at: '2026-12-26', src: ['noul'] },
    score: { at: '2026-12-26', src: ['prims'] }, multi: { at: '2026-12-26', src: ['prims', 'ordec'] }, extraction: { at: '2026-12-26', src: ['prims', 'jagged'] },
    confidence: { at: '2026-12-26', src: ['tsconf'] }, production: { at: '2026-12-26', src: ['orerr', 'orlim', 'models'] }, providers: { at: '2026-12-26', src: ['models', 'pysdk', 'jssdk', 'nano'] },
    'self-host': { at: '2026-11-05', src: ['laya'] }, criteria: { at: '2026-12-26', src: ['jagged'] }, patterns: { at: '2026-10-31', src: ['prims'] },
    gotchas: { at: '2026-12-26', src: ['jagged', 'ordec'] }, resources: { at: '2026-12-26', src: [] }
  };
  KB.CHECKS = { request: { at: '2026-12-26', src: ['ordec', 'orsdk'] }, opensource: { at: '2026-11-05', src: ['laya', 'kev'] }, starter: { at: '2026-12-26', src: ['ordec', 'orerr'] } };

  /* ================================================================ errors
     any = phrases that point at this entry (lower case); codes = HTTP codes; retry = yes | no | wait */
  KB.ERRORS = [
    { id: 'chat-endpoint', codes: ['400'], title: 'Jev sent to the chat endpoint', any: ['chat/completions', 'not a chat model', 'only supports decisions', 'messages is required', "'messages'", 'does not support chat'], retry: 'no',
      cause: 'Jev is a decision model. The chat address expects a list of messages and a model that writes text.',
      fix: 'Post to /api/v1/decisions on OpenRouter (or /v1/systemone on TypeSafe) with state and questions instead of messages.', go: 'learn/quickstart', src: ['ordec'] },
    { id: 'question-type', codes: ['400'], title: 'This model does not take that question type', any: ['accepted_question_types', 'does not accept', 'question type', 'box questions', 'multi_choice'], retry: 'no',
      cause: 'Each model takes its own list of question types. Box questions, for example, need Jev 1.14 or newer.',
      fix: 'Read error.metadata.accepted_question_types in the reply: it lists what this model takes. Change the type, or pick another model.', go: 'learn/anatomy', src: ['ordec', 'changelog'] },
    { id: 'too-long', codes: ['400'], title: 'The request is longer than the model can read', any: ['max_tokens_exceeded', 'context_length_exceeded', 'context length', 'too many tokens', 'maximum context', 'context window'], retry: 'no',
      cause: 'Jev reads up to 64k tokens per request and 32k per question. NanoGPT stops at 32K.',
      fix: 'Send only the part the question needs. On TypeSafe\'s own API, the header TypeSafe-Danger-Zone-Long-Context: true raises both limits to 262k.', go: 'learn/criteria/state', src: ['models', 'tserrors', 'nano'] },
    { id: 'bad-json', codes: ['400'], title: 'The body breaks a JSON rule', any: ['nan', 'infinity', 'not finite', 'utf-8', 'byte order mark', 'bom', 'nesting', 'nested', 'invalid json', 'malformed json', 'json parse', 'unexpected token', 'expecting value', 'out of range float'], retry: 'no',
      cause: 'TypeSafe takes UTF-8 JSON without a byte order mark, at most 64 levels deep, with finite numbers only.',
      fix: 'Replace NaN and Infinity by null or text, send very large numbers and ids as text, and let your library build the JSON.', go: 'learn/anatomy', src: ['tserrors'] },
    { id: 'bad-request', codes: ['400'], title: 'Bad request', any: ['invalid request parameters', 'invalid_request', 'bad request', 'badrequesterror'], retry: 'no',
      cause: 'A field is missing or has the wrong shape. Often: a type spelled "null" instead of "noul", criteria for a score sent as an object, or a choice without criteria.',
      fix: 'Check the request in the playground: it shows the exact shape. Retrying the same body gives the same error.', go: 'run/first-call', src: ['orerr', 'ordec'] },
    { id: 'key', codes: ['401'], title: 'The API key is missing or refused', any: ['unauthorized', 'invalid api key', 'no auth credentials', 'authenticationerror', 'user not found', 'api key provided', 'missing authentication'], retry: 'no',
      cause: 'No Authorization header, a key with a typo or a space, a deleted key, or a key from another provider.',
      fix: 'Send Authorization: Bearer <key>. An OpenRouter key works only on openrouter.ai, a TypeSafe key only on api.typesafe.ai.', go: 'learn/providers', src: ['orerr', 'tserrors'] },
    { id: 'env', codes: [], title: 'The key is not in the environment', any: ["keyerror: 'openrouter_api_key'", "keyerror: 'typesafe_api_key'", 'openrouter_api_key environment variable', 'openrouter_api_key is not set', 'bearer undefined', 'bearer none'], retry: 'no',
      cause: 'Your program started without the variable. A new terminal, a service or a container does not inherit it.',
      fix: 'Set it where the program runs: export OPENROUTER_API_KEY=... in that shell, or your host\'s secret settings. Keep it out of the code.', go: 'starters/python', src: ['ortut'] },
    { id: 'in-flight', codes: ['402'], title: 'Too much running at the same time for your balance', any: ['openrouter_in_flight_budget', 'in-flight requests', 'in flight requests', 'requests settle'], retry: 'wait',
      cause: 'OpenRouter sets aside money for requests that are still running. Together they came close to your balance.',
      fix: 'This one clears by itself: wait for the Retry-After time and try again. Send fewer at once, or add credits.', go: 'tools/budget', src: ['orlim'] },
    { id: 'key-limit', codes: ['402', '403'], title: 'This key\'s spending limit is used up', any: ['openrouter_key_limit', 'key limit exceeded', 'limit_remaining'], retry: 'no',
      cause: 'The key has its own limit, and it is reached. Other keys on the account may still work.',
      fix: 'Raise the limit or wait for its reset (daily, weekly or monthly). Before you do, look at why it filled up.', go: 'tools/budget', src: ['orlim', 'orerr'] },
    { id: 'credits', codes: ['402'], title: 'Not enough credits', any: ['insufficient credits', 'add more using', 'openrouter_credits', 'payment required', 'payment_required', 'billing_error', 'out of credits'], retry: 'no',
      cause: 'The account balance is too low for this request.',
      fix: 'Add credits. Don\'t retry in a loop: nothing changes until you pay. If the metadata says openrouter_in_flight_budget, waiting is enough.', go: 'tools/budget', src: ['orlim', 'orerr'] },
    { id: 'budget', codes: ['403'], title: 'A budget your team set is used up', any: ['budget limit exceeded', 'openrouter_guardrail_budget', 'openrouter_workspace_budget', 'contact your org admin'], retry: 'no',
      cause: 'A guardrail or workspace budget on OpenRouter stopped the request before it reached the model.',
      fix: 'metadata.resets_at says when the window starts again. Ask the person who runs the workspace, or wait.', go: 'tools/budget', src: ['orspend', 'orerr'] },
    { id: 'forbidden', codes: ['403'], title: 'The key is not allowed to do this', any: ['permission_denied', 'permissiondeniederror', 'forbidden', 'guardrail', 'request blocked', 'content_policy_violation'], retry: 'no',
      cause: 'A guardrail blocks this model or this text, or the key lacks the permission.',
      fix: 'Read error.message: it names the rule. Change the guardrail or use a key that is allowed. Send blocked text to a person.', go: 'learn/production/privacy', src: ['orerr', 'orguard'] },
    { id: 'not-found', codes: ['404'], title: 'Wrong address or model name', any: ['not found', 'no endpoints found', 'model not found', 'notfounderror', 'does not exist', 'cannot post'], retry: 'no',
      cause: 'The address has a typo, the model name belongs to another provider, or your routing rules exclude every host.',
      fix: 'OpenRouter: POST https://openrouter.ai/api/v1/decisions with typesafe/jev-1.16. TypeSafe: POST https://api.typesafe.ai/v1/systemone with jev-1.16.0.', go: 'learn/providers', src: ['ordec', 'models'] },
    { id: 'too-big', codes: ['413'], title: 'The body is too large', any: ['payload too large', 'payload_too_large', 'request entity too large', 'body too large'], retry: 'no',
      cause: 'TypeSafe takes at most 32 MiB per request. A proxy or your own server may allow much less.',
      fix: 'Send the passage that matters, not the whole file. Shrink pictures first.', go: 'learn/criteria/state', src: ['tserrors'] },
    { id: 'compression', codes: ['415'], title: 'The server can\'t read a compressed body', any: ['unsupported media type', 'content-encoding', 'zstd', 'unsupported encoding'], retry: 'no',
      cause: 'TypeSafe\'s SDKs compress requests with zstd (Python since 0.7.5, JavaScript since 0.7.0). Other servers may not understand that yet.',
      fix: 'In the JavaScript SDK, pass compression: false. Otherwise send a plain request, or update the server you host.', go: 'migrate/version', src: ['tserrors', 'pysdk', 'jssdk'] },
    { id: 'shape', codes: ['422'], title: 'A question has the wrong shape', any: ['unprocessable', 'validation error', 'field required', 'unprocessableentityerror', 'type=missing', 'input should be'], retry: 'no',
      cause: 'The JSON is readable but a field is missing or malformed. Open models may also refuse more options or levels than they support.',
      fix: 'The reply names the field. A choice needs criteria as an object, a score needs a list of 2 to 10 levels.', go: 'learn/anatomy', src: ['tserrors'] },
    { id: 'new-account', codes: ['429'], title: 'New accounts have a lower rate limit', any: ['openrouter_new_account'], retry: 'wait',
      cause: 'OpenRouter limits accounts that were just opened.',
      fix: 'Wait until the time in the X-RateLimit-Reset header, then send fewer at once.', go: 'learn/production/async', src: ['orerr', 'orlim'] },
    { id: 'capacity', codes: ['429'], title: 'The request is larger than your team\'s limit', any: ['x-should-retry: false', 'openrouter_guardrail_rate_limit'], retry: 'no',
      cause: 'A capacity limit in your workspace is smaller than this one request.',
      fix: 'When the X-Should-Retry header says false, waiting doesn\'t help. Shorten the request or raise the limit.', go: 'learn/production/async', src: ['orerr'] },
    { id: 'rate', codes: ['429'], title: 'Too many requests', any: ['rate limit', 'ratelimiterror', 'rate_limit_exceeded', 'too many requests', 'slow down'], retry: 'wait',
      cause: 'You sent more per second than your account or the model\'s host allows.',
      fix: 'Wait the Retry-After seconds if the reply has them, else 0.5 s, 1 s, 2 s with a little randomness. Keep a fixed number of requests running, such as 20.', go: 'learn/production/async', src: ['orerr', 'tserrors'] },
    { id: 'timeout', codes: ['408', '504', '524'], title: 'No answer in time', any: ['timed out', 'timeout', 'readtimeout', 'connecttimeout', 'apitimeouterror', 'aborterror', 'etimedout', 'operation was aborted'], retry: 'yes',
      cause: 'The model or the network was slow, or your own time limit is too short.',
      fix: 'Try again two or three times, with one overall deadline (30 seconds in the starters). The first try may still have been billed, so count it.', go: 'starters/python', src: ['orerr', 'pyretry'] },
    { id: 'server', codes: ['500'], title: 'The provider had an internal problem', any: ['internal server error', 'internalservererror'], retry: 'yes',
      cause: 'Something failed on their side.',
      fix: 'Try again a few times with growing pauses. If it stays, send the case to a person and look at the provider\'s status page.', go: 'learn/production/async', src: ['orerr'] },
    { id: 'bad-gateway', codes: ['502'], title: 'The model\'s host sent no valid answer', any: ['bad gateway', 'provider returned error', 'provider_unavailable'], retry: 'yes',
      cause: 'OpenRouter reached the model\'s host, which failed. On your own server: the proxy is up, the model isn\'t.',
      fix: 'Try again with growing pauses. The reply may be an HTML page, so don\'t assume it is JSON.', go: 'learn/production/async', src: ['orerr'] },
    { id: 'no-provider', codes: ['503'], title: 'No host is available right now', any: ['service unavailable', 'no provider', 'no available', 'provider_overloaded'], retry: 'yes',
      cause: 'Every host is busy, or your routing rules (for example zdr: true) leave none. Your own server may still be loading its model.',
      fix: 'Wait for Retry-After and try again. If it never works, loosen the provider rules or pick another version.', go: 'learn/production/privacy', src: ['orerr', 'orzdr'] },
    { id: 'overloaded', codes: ['529'], title: 'Jev is overloaded', any: ['overloaded', 'overloaded_error'], retry: 'yes',
      cause: 'TypeSafe has more traffic than it can serve for a moment.',
      fix: 'Same as a 429: wait, then 0.5 s, 1 s, 2 s. TypeSafe\'s own SDKs do this for you, twice by default.', go: 'learn/production/async', src: ['tserrors', 'pyretry'] },
    { id: 'no-confidence', codes: [], title: 'A yes/no answer has no confidence field', any: ["keyerror: 'confidence'", "reading 'confidence'", 'no attribute \'confidence\'', 'confidence is undefined'], retry: 'no',
      cause: 'A noul gives one number: the chance of yes. Most replies carry no separate confidence.',
      fix: 'Use the noul value itself: near 1 is yes, near 0 is no, near 0.5 is unsure. If you need one number for sureness, |2p - 1| does it.', go: 'learn/noul', src: ['noul'] },
    { id: 'no-answers', codes: [], title: 'The reply has no answers', any: ["keyerror: 'answers'", "reading 'answers'", "keyerror: 'choices'", "reading 'choices'", 'answers is undefined', 'jsondecodeerror'], retry: 'no',
      cause: 'Your code read an error reply as if it were a good one, or it expects a chat reply.',
      fix: 'Check the status code first. Then read answers[name]. A question can also come back as type "refusal": treat that as "a person decides".', go: 'starters/python', src: ['ordec'] },
    { id: 'refusal', codes: [], title: 'The model refused a question', any: ['"refusal"', "'refusal'", 'type: refusal', 'refusal'], retry: 'no',
      cause: 'One answer came back with the type refusal instead of a value.',
      fix: 'Treat it as "not decided", never as a no. Send the case to a person.', go: 'checklist', src: ['ordec'] },
    { id: 'own-server', codes: [], title: 'Your own model server is not reachable', any: ['connection refused', 'econnrefused', 'connectionerror', 'failed to establish a new connection', 'newconnectionerror', 'max retries exceeded'], retry: 'no',
      cause: 'Nothing listens on that address and port. The model may still be loading, or the port differs.',
      fix: 'Start the server first. Usual ports: Laya 8000, jevos 8017, Ollaya 11435; Kev uses the one you pass. From a container, 127.0.0.1 is the container itself.', go: 'opensource/switch', src: ['laya', 'jevos', 'ollaya', 'kev'] },
    { id: 'browser', codes: [], title: 'The browser blocked the call', any: ['cors', 'access-control-allow-origin', 'failed to fetch', 'networkerror when attempting'], retry: 'no',
      cause: 'The call came from a web page.',
      fix: 'Call the model from your server. A key inside a web page can be copied and spent by anyone.', go: 'learn/quickstart/act', src: ['ortut'] },
    { id: 'node-version', codes: [], title: 'The JavaScript SDK needs Node.js 22', any: ['ebadengine', 'unsupported engine'], retry: 'no',
      cause: '@typesafe-ai/sdk 0.7.0 dropped older versions of Node.js.',
      fix: 'Update Node.js to 22 or newer, or stay on SDK 0.6.0.', go: 'migrate/version', src: ['jssdk'] },
    { id: 'python-version', codes: [], title: 'The Python SDK needs Python 3.11', any: ['requires a different python', 'requires-python', 'no matching distribution found for typesafe-sdk'], retry: 'no',
      cause: 'typesafe-sdk 0.7.6 installs on Python 3.11 and newer.',
      fix: 'Use a newer Python, or call the API with requests: the Python starter does, and needs no SDK.', go: 'starters/python', src: ['pysdk'] }
  ];

  /* ================================================================ changes
     matters: goes into the feed. kind: breaks | check | new */
  KB.CHANGES = [
    { id: 'intro-price-ends', date: '2027-01-01', kind: 'check', matters: true, title: 'Jev 1.16 goes back to the normal price', what: 'The introductory price of $0.021 per million input tokens ends on 31 December 2026 (UTC). From then on it costs $0.042, like 1.13 and 1.14.', act: 'If you set a daily cap from this month\'s bills, double it or expect to stop earlier.', src: ['models'] },
    { id: 'laya-070', date: '2026-12-26', kind: 'new', matters: false, title: 'Laya 0.7.0', what: 'A new release of the open-source server many people use instead of hosted Jev.', act: 'Try it next to the version you run, on your own labelled examples, before you switch.', src: ['laya'] },
    { id: 'v1-address', date: '2026-12-26', kind: 'check', matters: true, title: 'OpenRouter\'s decisions address is now /api/v1/decisions', what: 'The old address /api/alpha/decisions still works, but OpenRouter marks it as alpha: its shape may change. The new one takes the same body and gives the same answers. (The date is the day we saw it, not the day it opened.)', act: 'Change the address in your code. Nothing else.', src: ['ordec'] },
    { id: 'jev-116', date: '2026-12-16', kind: 'check', matters: true, title: 'Jev 1.16', what: 'Better with numbers, long texts, nuance and pictures, and harder to trick with instructions hidden in the text. TypeSafe keeps this version for at least 24 months. One outside test on 3,080 bank messages found 8.6% of answers changed from 1.14, while accuracy rose by 1.1 points.', act: 'Don\'t switch a tuned threshold blindly. Run your labelled examples on both versions (evaluate.py in the Python starter does this), then set the threshold again. 1.13 and 1.14 stay available.', src: ['changelog', 'models', 'requesty'] },
    { id: 'py-076', date: '2026-11-25', kind: 'new', matters: false, title: 'Python SDK 0.7.6', what: 'Numbers that are not finite are now sent as text inside questions.', act: 'Nothing, unless you relied on the error.', src: ['pysdk'] },
    { id: 'or-screening', date: '2026-10-27', kind: 'check', matters: true, title: 'OpenRouter screens requests for child abuse material, zero-retention ones too', what: 'OpenRouter announced this for all requests from 27 October 2026. Flagged content may be kept for review and reporting. Everything else under zero data retention is still not stored.', act: 'If you promised people "nothing is ever stored", correct that sentence or run your own model.', src: ['orzdr'] },
    { id: 'von-archived', date: '2026-10-19', kind: 'breaks', matters: true, title: 'Von is no longer maintained', what: 'The open-source project was archived.', act: 'Move to Laya, Ollaya, Kev or jevos. They answer the same requests.', src: ['von'] },
    { id: 'receptron-020', date: '2026-10-17', kind: 'check', matters: true, title: '@receptron/laya 0.2.0 changes some confidence numbers', what: 'The Node.js package fixed its calibration for choices with 11 or more options.', act: 'If you have such questions, set their thresholds again after the update.', src: ['receptron'] },
    { id: 'jevos-v5', date: '2026-10-16', kind: 'new', matters: false, title: 'jevos v5', what: 'The one-program open-source server now runs on Windows, Linux and macOS.', act: 'Nothing. Good to know if you want no Python.', src: ['jevos'] },
    { id: 'jev-114', date: '2026-10-14', kind: 'new', matters: true, title: 'Jev 1.14', what: 'Better in languages other than English. New question type "box": where in the picture is it? Requests up to 262k tokens with a special header (also on 1.13).', act: 'Test it if your messages are not in English.', src: ['changelog'] },
    { id: 'js-070', date: '2026-10-14', kind: 'breaks', matters: true, title: 'JavaScript SDK 0.7.0 needs Node.js 22', what: 'Older Node.js versions no longer work, and the request payload types are no longer exported. Bodies of 1 KiB or more are compressed.', act: 'Update Node.js first. If you point the SDK at another server and get a 415, pass compression: false.', src: ['jssdk'] },
    { id: 'py-075', date: '2026-10-14', kind: 'breaks', matters: true, title: 'Python SDK 0.7.5 compresses requests', what: 'Requests are sent with zstd compression by default. TypeSafe warns that servers other than theirs may not understand it yet.', act: 'If your own server or a gateway answers 400 or 415 after this update, that is the likely reason. Update the server, or call it without the SDK.', src: ['pysdk', 'tserrors'] },
    { id: 'py-070', date: '2026-09-18', kind: 'breaks', matters: true, title: 'Python SDK 0.7.0 moved to pydantic', what: 'The library behind requests and answers changed from msgspec to pydantic. New: response_model gives you typed answers.', act: 'Code that used msgspec functions on the answers needs a change.', src: ['pysdk'] },
    { id: 'sdk-060', date: '2026-09-15', kind: 'breaks', matters: true, title: 'SDK 0.6.0: a score\'s levels are a list', what: 'Both SDKs take the levels as an ordered list. An object with number keys no longer works.', act: 'Change {0: "calm", 1: "angry"} to ["calm", "angry"].', src: ['pysdk', 'jssdk'] }
  ];

  /* ================================================================ common questions: /answers/<slug>
     short = the answer in one or two sentences; body = plain HTML; src = sources; see = [route, label] */
  KB.TOPICS = [['basics', 'What Jev is'], ['choose', 'Choosing and comparing'], ['build', 'Calling the API'], ['errors', 'When it fails'], ['run', 'Cost, limits and data']];
  KB.ANSWERS = [
    { slug: 'what-is-jev', topic: 'basics', q: 'What is the Jev model?', short: 'Jev is a decision model from TypeSafe AI. You send it some text or JSON and typed questions; it returns a picked option, a probability or a rating, never written text.',
      body: '<p>There are three kinds of question: <b>choice</b> (pick one option), <b>noul</b> (yes or no, as a probability) and <b>score</b> (a place on a scale you describe). One request can hold several. Because every answer has a number that says how sure the model is, your code can act on the sure ones and send the rest to a person.</p><p>TypeSafe calls this kind of model "System One": quick judgement, no reasoning in steps. For writing, planning or explaining you still need a language model.</p>', src: ['prims', 'models'], see: [['learn/what-is-jev', 'The first chapter of the guide'], ['fit', 'Should I use it? Five questions']] },
    { slug: 'what-does-noul-mean', topic: 'basics', q: 'What does "noul" mean in Jev?', short: 'Noul is Jev\'s yes/no question. The answer is one number from 0 to 1: the probability that the answer is yes.',
      body: '<p>0.96 means almost certainly yes, 0.03 almost certainly no, and 0.5 means the model can\'t tell. It does not mean "half true" or "medium": for degrees, use a score.</p><p>The answer usually has no separate confidence field. TypeSafe suggests starting with two lines, for example yes above 0.7 and no below 0.3, with a person for everything between, and then moving them with your own examples.</p><p>Mind the spelling: a request with the type <code>null</code> or <code>bool</code> fails.</p>', src: ['noul', 'tsconf'], see: [['learn/noul', 'The noul chapter'], ['run/first-call', 'Change a yes/no question and run it here']] },
    { slug: 'jev-confidence', topic: 'basics', q: 'Is Jev\'s confidence the chance that the answer is right?', short: 'No. Confidence says how strongly the probabilities lean to one option. It ranks answers from sure to unsure, but how often "0.9" is right must be measured on your own examples.',
      body: '<p>For a choice, confidence is rescaled from the top probability, so it reads lower than that probability. If you want the number closest to a hit rate, use the probability of the picked option.</p><p>Outside tests have found gaps. Amplitude\'s article quotes a small pilot with 77 cases where the average confidence was 87.4% and the accuracy 75.3%. Your data will differ, in either direction.</p><p>So label 200 or more real examples, run them once, and pick the lowest threshold that gives the accuracy you need.</p>', src: ['tsconf', 'amplitude'], see: [['tools/thresholds/mine', 'Check your own labelled answers (they stay in your browser)'], ['learn/confidence', 'The confidence chapter']] },
    { slug: 'should-i-use-jev', topic: 'choose', q: 'When should I not use Jev?', short: 'Not when you need written text, not when an exact rule in code would do, and not as the last word on something you can\'t undo.',
      body: '<ul><li><b>A rule is enough</b> when a keyword, an amount or a date decides. Code is exact, free and easy to explain.</li><li><b>Counting, sums and comparing dates</b> belong in code. TypeSafe lists them as weak points.</li><li><b>Text out</b> (a reply, a summary, a reason) needs a language model.</li><li><b>Hidden meaning</b>: Jev reads questions literally. If a question needs three steps of thought, split it or use another model.</li><li><b>Safety, health, legal or money decisions you can\'t undo</b>: let it sort and warn, and let a person decide.</li></ul>', src: ['jagged', 'models'], see: [['fit', 'Five questions, one answer'], ['migrate/rules', 'Rules first, Jev for the rest']] },
    { slug: 'jev-vs-llm', topic: 'choose', q: 'Is Jev better than a language model for classification?', short: 'It is cheaper and faster, and its answers always fit your options. On accuracy the best language models are often ahead, so test both on your own data.',
      body: '<p>In Amplitude\'s test on 64 made-up charts, Jev 1.13 found every chart that mattered but also flagged many that didn\'t (55.8% precision), at about $0.06 per 1,000 charts and 0.14 s each. The larger language models were more accurate and cost more.</p><p>A November 2026 paper compared nine decision models with thirteen language models on contact-centre work: many decision models matched on classification, but most rarely say "I don\'t know", and smaller ones were weaker at judging quality.</p><p>A common middle way: let Jev decide the clear cases and send the unsure ones to a bigger model or a person.</p>', src: ['amplitude', 'arxiv'], see: [['learn/patterns/cascade', 'The cascade pattern, with code'], ['tools/cost', 'Compare the monthly cost']] },
    { slug: 'which-jev-version', topic: 'choose', q: 'Which Jev version should I use: 1.13, 1.14 or 1.16?', short: 'Start new work on Jev 1.16. If you already run 1.13 or 1.14 with tuned thresholds, test 1.16 on your labelled examples before you switch.',
      body: '<p>Jev 1.16 came out on 16 December 2026. TypeSafe promises to keep it for at least 24 months and to give 12 months\' notice. 1.13 and 1.14 stay available and are not being retired with this release.</p><p>Answers and probabilities shift between versions. In one outside test on 3,080 bank messages, 8.6% of the answers changed from 1.14 to 1.16, while accuracy went from 79.8% to 80.9%.</p><p>Write the full version in your code (<code>typesafe/jev-1.16</code> on OpenRouter, <code>jev-1.16.0</code> on TypeSafe), and log the <code>model</code> field of each reply.</p>', src: ['changelog', 'models', 'requesty'], see: [['migrate/version', 'Moving between versions, step by step'], ['changes', 'What changed']] },
    { slug: 'jev-latest', topic: 'choose', q: 'What does jev-latest point to?', short: 'It depends on who you call. On TypeSafe\'s own API, jev-latest is 1.14.0 and jev-preview is 1.16.0. On OpenRouter, ~typesafe/jev-latest follows the newest version.',
      body: '<p>That was the state on 26 December 2026. Both names move when TypeSafe or OpenRouter decide. A threshold you tuned on one version can be wrong on the next, so use an alias for trying things out and a full version name in production.</p>', src: ['models', 'ormodel'], see: [['migrate/version', 'Moving between versions'], ['learn/providers', 'Names per provider']] },
    { slug: 'open-source-alternative-to-jev', topic: 'choose', q: 'Is there an open-source alternative to Jev?', short: 'Yes. Jev itself is closed, but Laya, Ollaya, Kev and jevos answer the same choice, noul and score questions on your own machine.',
      body: '<ul><li><b>Laya</b> (Apache-2.0): install with pip, runs on a laptop.</li><li><b>Ollaya</b> (Apache-2.0): one program that downloads and serves many decision models.</li><li><b>Kev</b> (Apache-2.0): larger models, best with a graphics card.</li><li><b>jevos</b> (MIT): one program without Python, on Windows, Linux and macOS.</li></ul><p>They take TypeSafe\'s request at <code>/v1/systemone</code>, so your questions stay the same. Thresholds don\'t carry over: measure again. In their authors\' own tests most score below Jev until you train them on your examples.</p>', src: ['laya', 'ollaya', 'kev', 'jevos'], see: [['opensource', 'Install steps for each'], ['migrate/own', 'Moving to your own server']] },
    { slug: 'run-jev-locally', topic: 'choose', q: 'Can I run Jev on my own computer?', short: 'Not Jev itself: TypeSafe doesn\'t publish the model. You can run an open-source decision model that takes the same requests.',
      body: '<p>With Laya it is two commands, and nothing leaves your computer after the model is downloaded:</p><pre><code>python -m pip install "laya[serve]"\nLAYA_HOST=127.0.0.1 LAYA_API_KEY=pick-a-secret laya-serve</code></pre><p>Then send your request to <code>http://127.0.0.1:8000/v1/systemone</code>. Set the key: without one, anyone who can reach the port can use it.</p>', src: ['laya'], see: [['opensource/laya', 'Laya, step by step'], ['starters/python', 'The Python starter works with both']] },
    { slug: 'jev-api-endpoint', topic: 'build', q: 'What is the Jev API endpoint?', short: 'On OpenRouter: POST https://openrouter.ai/api/v1/decisions. On TypeSafe\'s own API: POST https://api.typesafe.ai/v1/systemone.',
      body: '<p>Both take <code>model</code>, <code>state</code> and <code>questions</code>. The key differs: an OpenRouter key works only on OpenRouter, a TypeSafe key only on TypeSafe.</p><p>The older OpenRouter address <code>/api/alpha/decisions</code> takes the same body and still answers, but OpenRouter warns that its shape may change. Change the address and you are done.</p><pre><code>curl https://openrouter.ai/api/v1/decisions \\\n  -H "Authorization: Bearer $OPENROUTER_API_KEY" \\\n  -H "Content-Type: application/json" \\\n  -d \'{"model": "typesafe/jev-1.16",\n       "state": "I was charged twice.",\n       "questions": {"refund": {"type": "noul",\n         "instructions": "Is the customer asking for money back?"}}}\'</code></pre>', src: ['ordec', 'models'], see: [['learn/quickstart', 'Your first call in five minutes'], ['learn/providers', 'All providers and SDKs']] },
    { slug: 'jev-python', topic: 'build', q: 'How do I call Jev from Python?', short: 'Post JSON with requests, or use TypeSafe\'s typesafe-sdk (Python 3.11 or newer). Read the key from an environment variable.',
      body: '<p>With <code>requests</code> you need nothing else. Add three things before real use: a time limit, retries for 429 and 5xx, and a rule for unsure answers. Our starter has all three plus a daily spending cap.</p><p>TypeSafe\'s SDK retries by itself (two times, 30 seconds in total). To use it with an OpenRouter key, set <code>TYPESAFE_BASE_URL=https://openrouter.ai/api</code> and put that key in <code>TYPESAFE_API_KEY</code>.</p>', src: ['pysdk', 'pyretry', 'orsdk'], see: [['starters/python', 'Download the Python starter'], ['run/first-call', 'Try a request without a key']] },
    { slug: 'jev-javascript', topic: 'build', q: 'How do I call Jev from JavaScript or TypeScript?', short: 'Use fetch on your server, or @typesafe-ai/sdk with Node.js 22 or newer. Never from the browser: your key would be public.',
      body: '<p><code>fetch</code> is built into Node.js, so a small file is enough. Check the status before you read the answers, because an error reply has no <code>answers</code>.</p><p>SDK version 0.7.0 needs Node.js 22 and compresses larger requests. If another server answers 415, pass <code>compression: false</code>.</p>', src: ['jssdk', 'ortut'], see: [['starters/javascript', 'Download the JavaScript starter'], ['starters/express', 'The same behind Express']] },
    { slug: 'jev-n8n', topic: 'build', q: 'How do I use Jev in n8n?', short: 'Install the verified community node "TypeSafe AI", add your TypeSafe key as a credential, and use its Evaluate operation. An If node then reads the answer.',
      body: '<p>TypeSafe\'s own quickstart asks for n8n 2.40 or newer. The node adds the answers to each item, so the next node reads <code>{{ $json.answers.fraud.noul }}</code> or <code>{{ $json.answers.topic.choice }}</code>.</p><p>Pin the model by its ID, and give the If node three ways out: yes, no, and a person for what lies between.</p><p>To keep the text on your own machine, use n8n\'s HTTP Request node instead and post the same state and questions to your own server\'s <code>/v1/systemone</code>.</p>', src: ['n8n'], see: [['starters/n8n', 'The steps on one page'], ['opensource', 'Run your own server']] },
    { slug: 'jev-choice-options', topic: 'build', q: 'How many options can a Jev choice have?', short: 'Up to 255. A score has 2 to 10 levels. There is no fixed limit on the number of questions in one request.',
      body: '<p>Long lists of similar options get lower confidence. Two steps often work better: first the group, then the item in it.</p><p>TypeSafe also warns that Jev leans a little towards the first option. Keep the order fixed, and check with your examples that another order gives the same answer.</p>', src: ['models', 'jagged'], see: [['learn/choice', 'The choice chapter'], ['learn/criteria', 'Writing good questions']] },
    { slug: 'can-jev-read-images', topic: 'build', q: 'Can Jev read images?', short: 'Yes: PNG and JPEG, on 1.13 and newer. Jev 1.16 is clearly better at it. It doesn\'t take audio or video.',
      body: '<p>Pictures can go in the state, the instructions or the criteria. Jev 1.14 added the question type <code>box</code>: where in the picture is it? In TypeSafe\'s JavaScript SDK, pictures need the header <code>TypeSafe-Danger-Zone-Images: true</code>. NanoGPT\'s version of Jev takes text only.</p>', src: ['tsimages', 'changelog', 'jssdk', 'nano'], see: [['learn/providers', 'Providers and SDKs']] },
    { slug: 'jev-400-error', topic: 'errors', q: 'Why does Jev return a 400 error?', short: 'The request itself is wrong, so trying again won\'t help. The classic cause: sending Jev to the chat completions address.',
      body: '<ul><li><b>Wrong address:</b> Jev lives at <code>/api/v1/decisions</code>, not <code>/chat/completions</code>.</li><li><b>Too long:</b> <code>max_tokens_exceeded</code> means the text is over the limit (64k tokens per request, 32k per question).</li><li><b>Wrong type for this model:</b> the reply lists the accepted ones under <code>accepted_question_types</code>.</li><li><b>Broken JSON:</b> NaN, Infinity or a byte order mark.</li></ul>', src: ['ordec', 'tserrors'], see: [['errors', 'Paste your message and get the fix'], ['run/first-call', 'Check a request without a key']] },
    { slug: 'jev-402-error', topic: 'errors', q: 'What does a 402 from Jev on OpenRouter mean?', short: 'Usually: no credits left, or the key\'s own limit is reached. One kind clears by itself: look at error.metadata.limit_source.',
      body: '<ul><li><code>openrouter_credits</code>: add credits.</li><li><code>openrouter_key_limit</code>: this key\'s limit is used up. Raise it or wait for the reset.</li><li><code>openrouter_in_flight_budget</code>: too many requests at once for your balance. Wait for the <code>Retry-After</code> time and try again.</li></ul><p>No common SDK retries a 402 for you, so handle the last kind in your own code.</p>', src: ['orlim', 'orerr'], see: [['errors/402', 'All 402 cases'], ['tools/budget', 'A daily cap in your own code']] },
    { slug: 'jev-429-error', topic: 'errors', q: 'How do I handle 429 and 529 errors from Jev?', short: 'Wait and try again: first the seconds in Retry-After if there are any, else 0.5, 1 and 2 seconds with a little randomness. Stop after about four tries.',
      body: '<p>429 means you sent too much, 529 means TypeSafe is overloaded. Both pass. If the reply carries <code>X-Should-Retry: false</code>, don\'t retry: that single request is too large for your limit.</p><p>Better than retrying is not hitting the limit: keep a fixed number of requests running at once. And decide what happens after the last try. In our starters the case goes to a person.</p>', src: ['tserrors', 'orerr', 'pyretry'], see: [['starters', 'Starters with the retries written'], ['learn/production/async', 'Many calls at once']] },
    { slug: 'jev-different-answers', topic: 'errors', q: 'Why does Jev give different numbers for the same text?', short: 'Small shifts of a few hundredths between runs are normal. Larger shifts usually mean the model version changed.',
      body: '<p>So don\'t test for exact probabilities. Test the decision your code makes, on a set of labelled examples, and allow a small number of misses.</p><p>If many answers moved at once, compare the <code>model</code> field in your logs. An alias such as <code>jev-latest</code> can move to a new version overnight.</p>', src: ['n8n', 'models'], see: [['checklist', 'The production checklist'], ['migrate/version', 'Compare two versions']] },
    { slug: 'jev-price', topic: 'run', q: 'How much does Jev cost?', short: '$0.042 per million input tokens; the output is free. Jev 1.16 costs half of that until 31 December 2026 (UTC).',
      body: '<p>A short support message with three questions is roughly 500 tokens, so a thousand of them cost about two US cents. Replies do list output tokens, but they are billed at zero.</p><p>TypeSafe\'s US address (<code>api.us.typesafe.ai</code>) costs 10% more. The bill grows with the text you send: whole documents instead of the passage that matters is the usual surprise.</p>', src: ['models', 'ortut'], see: [['tools/cost', 'Work out your monthly cost'], ['tools/budget', 'Set a cap']] },
    { slug: 'limit-jev-spending', topic: 'run', q: 'How do I cap what I spend on Jev?', short: 'Use two caps: a limit on the API key at OpenRouter, and a daily cap in your own code that sets money aside before each request.',
      body: '<p>The key limit can reset daily, weekly or monthly. It is checked when a request starts but charged when it ends, so requests that run at the same time can go a little over.</p><p>A cap in your code only holds if it counts requests that are still running. Reserve the worst case before sending, then replace it by the real cost. Our starters do this in one small file, and we tested it with 480 parallel requests against a local stand-in server.</p><p>Neither cap stops someone who has your key and uses it elsewhere, except the one on the key itself.</p>', src: ['orspend', 'orlim'], see: [['tools/budget', 'Plan a cap and copy the code'], ['starters/python', 'The starter with budget.py']] },
    { slug: 'jev-context-length', topic: 'run', q: 'How much text can I send to Jev?', short: '64k tokens per request and 32k per question. A special header raises both to 262k on TypeSafe\'s own API.',
      body: '<p>32k tokens are roughly 24,000 English words. The header is <code>TypeSafe-Danger-Zone-Long-Context: true</code>. NanoGPT allows 32K. A request body may be up to 32 MiB.</p><p>More text is rarely better: TypeSafe names large, irrelevant state as a weak point. Find the passage first, then ask about it.</p>', src: ['models', 'tserrors', 'nano', 'jagged'], see: [['learn/criteria/state', 'Trim the state']] },
    { slug: 'does-jev-train-on-my-data', topic: 'run', q: 'Does TypeSafe train Jev on my data?', short: 'TypeSafe says no: Jev is not trained on customer requests or answers. Your text still leaves your company when you use the hosted model.',
      body: '<p>Zero data retention at TypeSafe is for enterprise customers. On OpenRouter you can ask for it per request with <code>"provider": {"zdr": true}</code>; OpenRouter describes one exception, for child abuse material.</p><p>If the text may not leave at all, run an open-source decision model on your own machine.</p>', src: ['models', 'tslegal', 'orzdr'], see: [['learn/production/privacy', 'Privacy settings'], ['opensource', 'Keep it on your own machine']] },
    { slug: 'rules-engine-or-jev', topic: 'choose', q: 'Should I replace my rules engine with Jev?', short: 'Keep the rules that are exact, and let Jev handle only what the rules can\'t: free text and exceptions.',
      body: '<p>A rule such as "over $500 needs a second signature" must stay a rule. It is exact and you can show it to an auditor.</p><p>Rules fail on language: the list of keywords grows and still misses people who write it differently. Put Jev there. First let it run silently beside the rules, compare for two weeks, then switch one queue at a time.</p>', src: ['jagged'], see: [['migrate/rules', 'The move in seven steps'], ['fit', 'Is a simple rule enough?']] }
  ];

  /* ================================================================ production checklist
     help = [route or full address, label]; same = the link goes to AI Expert, by the same maker */
  KB.CHECKLIST = [
    { group: 'Limits', items: [
      { id: 'key-server', t: 'The key lives on the server, in the environment', why: 'A key in a web page or a repository is spent by strangers.', help: ['starters/python', 'How the starters do it'] },
      { id: 'key-limit', t: 'The key has its own spending limit', why: 'It is the only cap that also stops a stolen key.', help: ['tools/budget', 'Budget planner'] },
      { id: 'daily-cap', t: 'Your code has a daily cap that counts running requests', why: 'A loop that goes wrong can send thousands of requests before the first one is billed.', help: ['tools/budget', 'The code'] },
      { id: 'max-size', t: 'Text over a set length is cut or refused', why: 'You pay by input. One customer pasting a book should not decide your bill.', help: ['learn/criteria/state', 'Trim the state'] },
      { id: 'in-flight', t: 'A fixed number of requests runs at once', why: 'Most 429 errors come from sending everything in one go.', help: ['learn/production/async', 'Many calls at once'] }] },
    { group: 'Logs', items: [
      { id: 'log-model', t: 'Each decision is logged with the answer, its number and the model version', why: 'Without the version you can\'t explain why answers moved.', help: ['learn/anatomy/response', 'Fields of the reply'] },
      { id: 'log-human', t: 'What the person decided is logged next to it', why: 'These pairs are your test set and your next threshold.', help: ['tools/thresholds/mine', 'Use them here'] },
      { id: 'log-private', t: 'Logs hold no personal text, or it is deleted on a set day', why: 'A log is a second copy of your customers\' data.', help: ['learn/production/privacy', 'Privacy settings'] },
      { id: 'watch', t: 'Somebody is told when cost, errors or the "to a person" share jump', why: 'A changed form or a new spam wave shows up here first.', help: ['https://aiexpert.yourupskill.com/#module/evl-observe', 'Watching AI in production'], same: true }] },
    { group: 'Fallbacks', items: [
      { id: 'to-person', t: 'Unsure answers go to a person', why: 'The number is only useful if something else happens below the line.', help: ['learn/confidence', 'Three bands'] },
      { id: 'fail-closed', t: 'Errors, refusals and missing answers count as "not decided"', why: 'Reading a failed check as "no problem found" is how bad things slip through.', help: ['errors/refusal', 'Refusals'] },
      { id: 'retries', t: 'Retries stop: a few tries and one deadline', why: 'Endless retries turn a small outage into your outage.', help: ['starters', 'Retries that stop'] },
      { id: 'off-switch', t: 'You can switch the model off and still work', why: 'Try it once: turn it off for ten minutes and see where the work goes.', help: ['https://aiexpert.yourupskill.com/#module/ops-reliability', 'Reliability in depth'], same: true }] },
    { group: 'Tests', items: [
      { id: 'labelled', t: 'At least 200 real examples are labelled by people', why: 'Everything else on this page rests on them.', help: ['https://aiexpert.yourupskill.com/#module/evl-sets', 'Building a test set'], same: true },
      { id: 'threshold', t: 'The threshold was set on your examples, not guessed', why: '0.8 means different things for two options and for twenty.', help: ['tools/thresholds/mine', 'Find yours'] },
      { id: 'pinned', t: 'The version is written out, and a new one is compared before you switch', why: 'One outside test saw 8.6% of answers change between two versions.', help: ['migrate/version', 'Compare two versions'] },
      { id: 'attack', t: 'You tried to trick it with instructions hidden in the text', why: 'Customers\' text is not under your control. TypeSafe lists this as a weak point.', help: ['https://aiexpert.yourupskill.com/#module/sec-injection', 'Hidden instructions'], same: true },
      { id: 'groups', t: 'Accuracy was checked per language and per customer group', why: 'A good average can hide a group that is always sorted wrong.', help: ['learn/confidence/tune', 'Tune on your data'] }] }
  ];

  /* ================================================================ runnable examples (#run/<id>)
     rec = a recorded answer published by someone else, shown only while the request is unchanged */
  var TUTORIAL = { state: { customer_tier: 'enterprise', ticket: 'My checkout page shows a blank screen after I click Pay. I have tried two browsers.' },
    questions: { is_bug: { type: 'noul', instructions: 'Is the customer reporting a software defect?', criteria: { 'true': 'The customer describes broken or unexpected product behavior.', 'false': 'The customer is asking a question or requesting a feature.' } },
      team: { type: 'choice', instructions: 'Which team should own this ticket?', criteria: { payments: 'Checkout, billing, or payment processing issues.', frontend: 'Rendering, layout, or browser compatibility issues.', account: 'Login, permissions, or profile issues.' } },
      urgency: { type: 'score', instructions: 'How urgent is this ticket?', criteria: ['Can wait for the next release', 'Should be fixed this week', 'Blocking revenue right now'] } } };
  var CARD = { state: 'My card got declined at the supermarket just now, but there\'s plenty of money in my account.',
    questions: { topic: { type: 'choice', instructions: 'What is the message about?', criteria: { cards: 'Debit and credit cards: lost, stolen, blocked, declined, or new.', payments: 'Transfers, direct debits, and payments in or out.', account: 'Logging in, personal details, statements, and account settings.' } },
      fraud: { type: 'noul', instructions: 'Does the customer report that someone else used their account or card?', criteria: { 'true': 'The customer says someone else used their account or card.', 'false': 'The customer does not report use by someone else.' } },
      urgency: { type: 'score', instructions: 'How soon does the bank need to act?', criteria: ['It can wait a few days.', 'It should be handled today.', 'Money is at risk until someone acts.'] } } };
  var HEAD = 'const KEY = "no-key-needed-here";   // in your own code: process.env.OPENROUTER_API_KEY\n\n';
  function call(state, questions) {
    return 'const res = await fetch("https://openrouter.ai/api/v1/decisions", {\n  method: "POST",\n  headers: { Authorization: `Bearer ${KEY}`, "Content-Type": "application/json" },\n  body: JSON.stringify({\n    model: "typesafe/jev-1.16",\n    state: ' +
      state + ',\n    questions: ' + questions + ',\n  }),\n});\n';
  }
  function lit(o, ind) { return JSON.stringify(o, null, 2).replace(/"([a-z_]+)":/g, '$1:').replace(/\n/g, '\n' + (ind || '    ')); }

  KB.RUNS = [
    { id: 'first-call', title: 'Your first question', blurb: 'One message, one yes/no question.', tryit: ['Change the message to one that is not about money.', 'Misspell "noul" and read the error.', 'Remove the Authorization header.'],
      req: { state: 'Hi, I was charged twice for my order last week. Can I get one of those payments back?', questions: { is_refund: { type: 'noul', instructions: 'Is the customer asking for a refund?', criteria: { 'true': 'They want money back.', 'false': 'They want something else.' } } } },
      code: HEAD + call('"Hi, I was charged twice for my order last week. Can I get one of those payments back?"', '{\n      is_refund: {\n        type: "noul",\n        instructions: "Is the customer asking for a refund?",\n        criteria: { true: "They want money back.", false: "They want something else." },\n      },\n    }') +
        '\nif (!res.ok) throw new Error(`${res.status}: ${await res.text()}`);\nconst { answers } = await res.json();\nconst p = answers.is_refund.noul;\nconsole.log(`Chance this is a refund request: ${Math.round(p * 100)}%`);' },
    { id: 'three-questions', title: 'Three questions at once', blurb: 'The ticket from OpenRouter\'s tutorial, with the answer they recorded.', tryit: ['Run it unchanged: you see a real, recorded answer.', 'Change one word of the ticket: from then on the answer is simulated.', 'Add a fourth option to team.'],
      req: TUTORIAL, rec: { by: 'OpenRouter', src: 'ortut', model: 'typesafe/jev-1.13-20260917', at: '', reply: { id: 'gen-dec-1790015143-AIaTutprXsJ5EwohRSjb', model: 'typesafe/jev-1.13-20260917', provider: 'TypeSafe',
        answers: { is_bug: { type: 'noul', noul: 0.96 }, team: { type: 'choice', choice: 'payments', confidence: 0.67, probabilities: { payments: 0.78, frontend: 0.22, account: 0 } },
          urgency: { type: 'score', score: 1.99, confidence: 0.99, probabilities: { '0': 0, '1': 0, '2': 1 }, legend: { '0': 'Can wait for the next release', '1': 'Should be fixed this week', '2': 'Blocking revenue right now' } } },
        usage: { input_tokens: 476, output_tokens: 70, cost: 0.000019992 } } },
      code: HEAD + call(lit(TUTORIAL.state), lit(TUTORIAL.questions)) + '\nconst { answers, usage } = await res.json();\nconsole.log("bug?", answers.is_bug.noul);\nconsole.log("team:", answers.team.choice, "confidence", answers.team.confidence);\nconsole.log("urgency:", answers.urgency.score, "of 2");\nconsole.log("cost: $" + usage.cost);' },
    { id: 'ask-a-person', title: 'Act, or ask a person', blurb: 'A threshold decides who handles a declined card. Recorded by TypeSafe.', tryit: ['Raise ACT to 0.99: now a person handles it.', 'Report a stolen card in the message.', 'Change the If so that fraud always goes to a person.'],
      req: CARD, rec: { by: 'TypeSafe', src: 'n8n', model: 'jev-1.14.0', at: '2026-10-30', reply: { model: 'jev-1.14.0', answers: { topic: { type: 'choice', choice: 'cards', confidence: 0.98 }, fraud: { type: 'noul', noul: 0.03 }, urgency: { type: 'score', score: 1.04, confidence: 0.82 } } } },
      code: HEAD + 'const ACT = 0.7;      // act alone above this confidence\nconst FRAUD = 0.3;    // anything above this looks like fraud\n\n' + call(lit(CARD.state), lit(CARD.questions)) +
        '\nconst { answers } = await res.json();\nconst { topic, fraud } = answers;\n\nif (fraud.noul > FRAUD) console.log("-> fraud team, now");\nelse if (topic.confidence >= ACT) console.log("-> queue:", topic.choice);\nelse console.log("-> a person reads it (confidence", topic.confidence + ")");' },
    { id: 'when-it-fails', title: 'When the call fails', blurb: 'Retries that stop, and a person as the last step.', fail: '429', tryit: ['Pick another failure under "The server answers with".', 'With 402, see that it gives up at once.', 'Set TRIES to 1.'],
      req: { state: 'The app crashes every time I open my invoices.', questions: { team: { type: 'choice', instructions: 'Which team should handle this?', criteria: { billing: 'Charges and invoices', tech: 'Bugs and crashes', other: 'Anything else' } } } },
      code: HEAD + 'const TRIES = 4;\nconst RETRY = [408, 429, 500, 502, 503, 504, 524, 529];\nconst sleep = (ms) => new Promise((done) => setTimeout(done, ms));\n\nasync function ask(state, questions) {\n  for (let i = 1; ; i++) {\n    const res = await fetch("https://openrouter.ai/api/v1/decisions", {\n      method: "POST",\n      headers: { Authorization: `Bearer ${KEY}`, "Content-Type": "application/json" },\n      body: JSON.stringify({ model: "typesafe/jev-1.16", state, questions }),\n    });\n    if (res.ok) return (await res.json()).answers;\n    const { error } = await res.json();\n    console.log(`try ${i}: ${res.status} ${error.message}`);\n    if (!RETRY.includes(res.status) || i >= TRIES) return null;   // not decided\n    const wait = Number(res.headers.get("retry-after") ?? 0) * 1000 || 250 * 2 ** i;\n    await sleep(wait);\n  }\n}\n\nconst answers = await ask("The app crashes every time I open my invoices.", {\n  team: {\n    type: "choice",\n    instructions: "Which team should handle this?",\n    criteria: { billing: "Charges and invoices", tech: "Bugs and crashes", other: "Anything else" },\n  },\n});\nconsole.log(answers ? `-> ${answers.team.choice}` : "-> a person decides");' },
    { id: 'agent-gate', title: 'Stop an agent before it deletes', blurb: 'Does the tool call match what the user asked for?', tryit: ['Change range to "next week".', 'Make the tool read_events.', 'Ask a third question of your own.'],
      req: { state: { user_request: 'Tidy up my calendar for next week', tool: 'delete_events', args: { range: 'all', calendar: 'Work' } }, questions: { matches: { type: 'noul', instructions: 'Does the tool call do what the user asked for, and nothing more?' }, risk: { type: 'score', instructions: 'How risky is this tool call?', criteria: ['Read-only', 'Small, easy to undo', 'Changes many things', 'Destructive or irreversible'] } } },
      code: HEAD + 'const call = {\n  user_request: "Tidy up my calendar for next week",\n  tool: "delete_events",\n  args: { range: "all", calendar: "Work" },\n};\n\n' + call('call', '{\n      matches: { type: "noul", instructions: "Does the tool call do what the user asked for, and nothing more?" },\n      risk: {\n        type: "score",\n        instructions: "How risky is this tool call?",\n        criteria: ["Read-only", "Small, easy to undo", "Changes many things", "Destructive or irreversible"],\n      },\n    }') +
        '\nconst { answers } = await res.json();\nconst risky = answers.risk.score >= 1.5;\nconst fits = answers.matches.noul >= 0.8;\nconsole.log(answers.matches.noul, answers.risk.score);\nconsole.log(fits && !risky ? "run it" : "ask the user first");' }
  ];
})();
