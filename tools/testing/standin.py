"""A local stand-in for a decisions server (NOT Jev). It answers by keyword, and plays each error on request, so the
starters in tools/starters can be run without a key. The first path part picks the behaviour: http://127.0.0.1:PORT/<mode>
"""
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

LOCK = threading.Lock()
SEEN: dict = {}          # mode -> number of requests
LAST: dict = {}          # mode -> (headers, body)
COST = 0.00002


def answers(body):
    text, out = json.dumps(body["state"]).lower(), {}
    for name, q in body["questions"].items():
        if q["type"] == "noul":
            out[name] = {"type": "noul", "noul": 0.97 if "charged" in text else 0.04}
        elif q["type"] == "choice":
            pick = "billing" if "charged" in text else "tech" if "crash" in text else "other"
            out[name] = {"type": "choice", "choice": pick, "confidence": 0.95, "probabilities": {k: 0.97 if k == pick else 0.015 for k in q["criteria"]}}
        else:
            out[name] = {"type": "score", "score": 1.0, "confidence": 0.9, "probabilities": {"0": 0.05, "1": 0.9, "2": 0.05}}
    return {"id": "standin", "model": "standin", "answers": out, "usage": {"input_tokens": 476, "output_tokens": 70, "cost": COST}}


class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def reply(self, status, body, headers=(), raw=False):
        data = body.encode() if raw else json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "text/html" if raw else "application/json")
        self.send_header("Content-Length", str(len(data)))
        for k, v in headers:
            self.send_header(k, v)
        self.end_headers()
        try:
            self.wfile.write(data)
        except OSError:
            pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        mode = self.path.strip("/").split("/")[0]
        with LOCK:
            SEEN[mode] = n = SEEN.get(mode, 0) + 1
            LAST[mode] = (dict(self.headers), body)
        err = lambda code, msg, **meta: {"error": {"code": code, "message": msg, "metadata": meta}}
        if mode == "e400":
            return self.reply(400, err(400, "Invalid request parameters"))
        if mode == "e402":
            return self.reply(402, err(402, "Insufficient credits. Add more using https://openrouter.ai/credits", limit_source="openrouter_credits"))
        if mode == "flight" and n == 1:
            return self.reply(402, err(402, "This request would exceed your available credits given your current in-flight requests.",
                                       limit_source="openrouter_in_flight_budget"), [("Retry-After", "1")])
        if mode == "e429" and n == 1:
            return self.reply(429, err(429, "Rate limit exceeded"), [("Retry-After", "1")])
        if mode == "toolarge":
            return self.reply(429, err(429, "Rate limit exceeded"), [("X-Should-Retry", "false")])
        if mode == "longwait":
            return self.reply(429, err(429, "Rate limit exceeded"), [("Retry-After", "3600")])
        if mode == "e500" and n <= 2:
            return self.reply(500, err(500, "Internal Server Error"))
        if mode == "e529":
            return self.reply(529, err(529, "Provider returned error"))
        if mode == "html" and n == 1:
            return self.reply(502, "<html>Bad gateway</html>", raw=True)
        if mode == "slow":
            time.sleep(4)
        if mode == "notjev":
            return self.reply(200, {"choices": []})
        out = answers(body)
        if mode == "refusal":
            out["answers"]["team"] = {"type": "refusal"}
        if mode == "missing":
            out["answers"].pop("team")
        if mode == "busy":
            time.sleep(0.05)
        self.reply(200, out)


class Server(ThreadingHTTPServer):
    def handle_error(self, request, client_address):
        pass  # clients that hang up on purpose (timeouts)


def start():
    s = Server(("127.0.0.1", 0), H)
    s.daemon_threads = True
    s.request_queue_size = 256
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s, "http://127.0.0.1:%d" % s.server_address[1]


if __name__ == "__main__":
    s, url = start()
    print(url, flush=True)
    threading.Event().wait()
