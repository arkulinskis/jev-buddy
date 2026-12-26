// One small client for a decision model: Jev through OpenRouter, or your own server. Node.js 22.13+, no packages.
// Settings come from the environment, never from the code:
//   OPENROUTER_API_KEY   your key (hosted Jev)
//   DECISIONS_URL        optional: your own server, e.g. http://127.0.0.1:8000/v1/systemone
//   DECISIONS_API_KEY    optional: the key you set on your own server
//   DECISIONS_MODEL      optional: defaults to typesafe/jev-1.16 on OpenRouter
const HOSTED = "https://openrouter.ai/api/v1/decisions";
const RETRY = new Set([408, 429, 500, 502, 503, 504, 524, 529]);
const HINTS = {
  400: "Fix the request: the message says which part.",
  401: "Check the API key.",
  402: "Add credits, or raise this key's limit.",
  403: "The key isn't allowed to do this, or a budget is used up.",
  404: "Check the address and the model name.",
  413: "Send less text.",
  422: "A question has the wrong shape: the message names the field.",
  429: "Too many requests: slow down.",
};

export class JevError extends Error {
  /** status is the HTTP code (0 = no reply); hint says what to do. */
  constructor(status, message, hint) {
    super(`${status || "no reply"}: ${message}. ${hint}`);
    this.name = "JevError";
    this.status = status;
    this.hint = hint;
  }
}

function settings() {
  const url = process.env.DECISIONS_URL || HOSTED;
  const hosted = url.startsWith("https://openrouter.ai/");
  const key = hosted ? process.env.OPENROUTER_API_KEY : process.env.DECISIONS_API_KEY;
  if (hosted && !key) throw new JevError(401, "OPENROUTER_API_KEY is not set", "Set it in your environment, not in the code.");
  return { url, key, model: process.env.DECISIONS_MODEL || (hosted ? "typesafe/jev-1.16" : undefined) };
}

const sleep = (ms) => new Promise((done) => setTimeout(done, ms));

/** Returns { answers, reply }. answers[name] is null when the model refused or skipped that question:
 *  treat null as "a person decides", never as a no. */
export async function ask(state, questions, { model, tries = 4, timeout = 10_000, deadline = 30_000, budget } = {}) {
  const s = settings();
  const body = JSON.stringify({ model: model || s.model, state, questions });
  const headers = { "Content-Type": "application/json", ...(s.key ? { Authorization: `Bearer ${s.key}` } : {}) };
  const stopAt = Date.now() + deadline;

  for (let attempt = 1; ; attempt++) {
    const ticket = budget?.reserve(Buffer.byteLength(body)); // throws BudgetReached before anything is sent
    let status = 0, message = "no reply", wait = null;
    try {
      const res = await fetch(s.url, {
        method: "POST", headers, body,
        signal: AbortSignal.timeout(Math.min(timeout, Math.max(1000, stopAt - Date.now()))),
      });
      status = res.status;
      const text = await res.text(); // also covered by the timeout
      let data = null;
      try { data = JSON.parse(text); } catch { /* an HTML error page from a proxy, for example */ }
      if (status === 200) {
        if (!data?.answers) {
          budget?.settle(ticket);
          throw new JevError(200, "the reply has no answers", "Is this address really a decisions endpoint?");
        }
        budget?.settle(ticket, data.usage?.cost);
        const answers = Object.fromEntries(Object.entries(questions).map(([n, q]) => [n, checked(data.answers[n], q.type)]));
        return { answers, reply: data };
      }
      const err = data?.error ?? data ?? {};
      message = String(err.message ?? err.detail ?? (text.slice(0, 200) || res.statusText)).slice(0, 300);
      budget?.settle(ticket, status >= 400 && status < 500 && status !== 408 ? 0 : undefined); // 4xx: refused before the model ran
      const after = Number(res.headers.get("retry-after") ?? NaN);
      if (Number.isFinite(after)) wait = Math.max(0, after * 1000);
      const busy = status === 402 && err.metadata?.limit_source === "openrouter_in_flight_budget";
      if (res.headers.get("x-should-retry") === "false" || !(RETRY.has(status) || busy)) {
        throw new JevError(status, message, HINTS[status] ?? "Retrying won't help.");
      }
    } catch (e) {
      if (e instanceof JevError) throw e;
      message = e.name === "TimeoutError" ? "timed out" : e.cause?.code || e.message;
      status = 0;
      budget?.settle(ticket); // it may have been billed: count the estimate
    }
    wait = (wait ?? 500 * 2 ** (attempt - 1)) + Math.random() * 250; // 0.5 s, 1 s, 2 s, never all clients at once
    if (attempt >= tries || Date.now() + wait >= stopAt) {
      throw new JevError(status, message, HINTS[status] ?? "Tried several times. Send this one to a person.");
    }
    await sleep(wait);
  }
}

/** The answer if it has the type we asked for, else null (a refusal, or nothing). */
function checked(answer, kind) {
  if (!answer || (answer.type && answer.type !== kind) || answer[kind] == null) return null;
  return answer;
}
