"""One-Click Deployment Dashboard — v1 reference draft (Python stdlib only).

Run:  python3 app.py            (listens on 0.0.0.0:$PORT, default 8000; Render sets PORT)
Open: http://127.0.0.1:8000/

What it does (matches the Kiroween v2 prompt):
- Paste a public GitHub repo URL, click Deploy.
- Status moves queued -> building -> live (or failed for the demo-failure button).
- Each live deployment is a real tiny HTTP server on localhost serving
  /healthz -> {"status": "ok"}; the dashboard health-checks it with a real
  HTTP GET after every deploy (the /.kiro/hooks/health-check.json hook).
- Rollback stops the current deployment and restores the previous live one.

This is a local reference draft so the flow can be tested end to end.
A real deploy target (a host that can serve the repo's own app) is step 3
of the project plan; v1 simulates the pipeline with a stdlib target app.
"""
import json
import os
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

PORT = int(os.environ.get("PORT", "8000"))

deployments = []          # newest first
deployments_lock = threading.Lock()
next_id = [1]
target_servers = {}       # deployment id -> ThreadingHTTPServer


def make_target_handler(repo_url):
    class TargetHandler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == "/healthz":
                body = json.dumps({"status": "ok"}).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
            else:
                body = ("<html><body><h1>Deployed app</h1>"
                        "<p>Simulated deployment of %s</p>"
                        "<p><a href=\"/healthz\">/healthz</a></p>"
                        "</body></html>" % repo_url).encode()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    return TargetHandler


def start_target(dep):
    server = ThreadingHTTPServer(("127.0.0.1", 0), make_target_handler(dep["repo_url"]))
    dep["port"] = server.server_address[1]
    dep["url"] = "/app/%d/" % dep["id"]
    target_servers[dep["id"]] = server
    threading.Thread(target=server.serve_forever, daemon=True).start()


def stop_target(dep_id):
    server = target_servers.pop(dep_id, None)
    if server is not None:
        server.shutdown()
        server.server_close()


def health_check(dep):
    """Hook: runs after every deploy. Real HTTP GET to the deployed /healthz."""
    if not dep.get("port"):
        dep["health"] = "unknown"
        return dep["health"]
    try:
        with urllib.request.urlopen(
                "http://127.0.0.1:%d/healthz" % dep["port"], timeout=2) as resp:
            data = json.loads(resp.read().decode())
            dep["health"] = "ok" if data.get("status") == "ok" else "fail"
    except Exception:
        dep["health"] = "fail"
    return dep["health"]


def run_deploy(dep, simulate_fail):
    time.sleep(1)
    with deployments_lock:
        dep["status"] = "building"
    time.sleep(2)
    with deployments_lock:
        if simulate_fail:
            dep["status"] = "failed"
            dep["health"] = "fail"
            return
        start_target(dep)
        dep["status"] = "live"
        # Only the newest deployment is current; supersede older live ones.
        for other in deployments:
            if other is not dep and other["status"] == "live":
                other["status"] = "superseded"
                other["health"] = "unknown"
                other["url"] = None
                stop_target(other["id"])
    health_check(dep)  # hook runs here, after the deploy


def public(dep):
    return {k: dep[k] for k in
            ("id", "repo_url", "status", "health", "url", "created_at")}


PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>One-Click Deployment Dashboard</title>
<style>
body{font-family:system-ui,sans-serif;max-width:720px;margin:40px auto;padding:0 16px}
input{width:70%;padding:8px}button{padding:8px 14px;margin-left:6px}
.card{border:1px solid #ccc;border-radius:8px;padding:12px;margin:12px 0}
.live{color:green}.failed{color:red}.building,.queued{color:#a60}
</style></head><body>
<h1>One-Click Deployment Dashboard</h1>
<p>Paste a public GitHub repo URL, click Deploy.</p>
<form id="f"><input id="repo" placeholder="https://github.com/user/repo" required>
<button type="submit">Deploy</button>
<button type="button" id="fail">Simulate failed deploy</button></form>
<p><a href="/healthz">Dashboard /healthz</a></p>
<div id="list"></div>
<script>
async function refresh(){
  const r = await fetch('/api/deployments'); const items = await r.json();
  document.getElementById('list').innerHTML = items.map(d =>
    `<div class="card"><b>${d.repo_url}</b><br>Status: <span class="${d.status}">${d.status}</span>` +
    ` &middot; Health: ${d.health}` +
    (d.url ? ` &middot; <a href="${d.url}" target="_blank">open app</a> <a href="${d.url}healthz" target="_blank">/healthz</a>` : '') +
    (d.status === 'live' ? ` <button onclick="rollback(${d.id})">Rollback to previous</button>` : '') +
    `</div>`).join('') || '<p>No deployments yet.</p>';
}
async function rollback(id){
  await fetch('/api/rollback', {method:'POST',
    headers:{'Content-Type':'application/json'}, body: JSON.stringify({id})});
  refresh();
}
document.getElementById('f').onsubmit = async e => {
  e.preventDefault();
  await fetch('/api/deploy', {method:'POST',
    headers:{'Content-Type':'application/json'},
    body: JSON.stringify({repo_url: document.getElementById('repo').value})});
  refresh();
};
document.getElementById('fail').onclick = async () => {
  const repo = document.getElementById('repo').value || 'https://github.com/user/repo';
  await fetch('/api/deploy', {method:'POST',
    headers:{'Content-Type':'application/json'},
    body: JSON.stringify({repo_url: repo, simulate_fail: true})});
  refresh();
};
refresh(); setInterval(refresh, 2000);
</script></body></html>"""


class Handler(BaseHTTPRequestHandler):
    def _json(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self):
        length = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(length).decode() or "{}")

    def do_GET(self):
        if self.path.startswith("/app/"):
            try:
                dep_id = int(self.path.split("/")[2])
            except Exception:
                return self._json(404, {"error": "not found"})
            with deployments_lock:
                dep = next((d for d in deployments if d["id"] == dep_id), None)
            if dep is None or dep["status"] != "live":
                return self._json(404, {"error": "app not live"})
            if self.path.endswith("/healthz"):
                return self._json(200, {"status": "ok"})
            body = ("<html><body><h1>Deployed app</h1>"
                    "<p>Simulated deployment of %s</p>"
                    "<p><a href=\"healthz\">/healthz</a></p>"
                    "</body></html>" % dep["repo_url"]).encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if self.path == "/healthz":
            self._json(200, {"status": "ok"})
        elif self.path == "/api/deployments":
            with deployments_lock:
                self._json(200, [public(d) for d in deployments])
        elif self.path == "/":
            body = PAGE.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self._json(404, {"error": "not found"})

    def do_POST(self):
        if self.path == "/api/deploy":
            try:
                data = self._read_json()
            except Exception:
                return self._json(400, {"error": "invalid JSON"})
            repo = (data.get("repo_url") or "").strip()
            parsed = urlparse(repo)
            if parsed.netloc != "github.com" or len(parsed.path.strip("/").split("/")) < 2:
                return self._json(400, {"error": "enter a public GitHub repo URL, e.g. https://github.com/user/repo"})
            with deployments_lock:
                dep = {"id": next_id[0], "repo_url": repo, "status": "queued",
                       "health": "unknown", "url": None, "port": None,
                       "created_at": time.strftime("%Y-%m-%dT%H:%M:%S")}
                next_id[0] += 1
                deployments.insert(0, dep)
            threading.Thread(target=run_deploy,
                             args=(dep, bool(data.get("simulate_fail"))),
                             daemon=True).start()
            self._json(200, public(dep))
        elif self.path == "/api/rollback":
            try:
                data = self._read_json()
            except Exception:
                return self._json(400, {"error": "invalid JSON"})
            with deployments_lock:
                current = next((d for d in deployments if d["id"] == data.get("id")), None)
                previous = next((d for d in deployments
                                 if d["status"] == "superseded"), None)
                if current is None or previous is None:
                    return self._json(400, {"error": "no previous live deployment to roll back to"})
                stop_target(current["id"])
                current["status"] = "rolled back"
                current["health"] = "unknown"
                current["url"] = None
                # Previous deployment was stopped when superseded; restart it.
                if previous["id"] not in target_servers:
                    start_target(previous)
                previous["status"] = "live"
            health_check(previous)
            self._json(200, public(previous))
        else:
            self._json(404, {"error": "not found"})

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
