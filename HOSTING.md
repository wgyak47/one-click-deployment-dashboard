# Demo URL — hosting plan for the v1 draft (step 3, Nov 25–28)

Prepared 2026-11-26. The v1 draft runs locally, but as written it **cannot**
go live as-is. This note records the blocker, the tested fix, and the host
that fits Martin's constraints (no credit card).

## The blocker (checked in `app.py`)

1. The dashboard binds `127.0.0.1` (last line of `app.py`). A host like Render
   cannot reach it — it must bind `0.0.0.0` and use the `PORT` env var
   (the app already reads `PORT`, default 8000).
2. Each "deployed app" gets a URL like `http://127.0.0.1:<random-port>/`.
   On a remote host that URL points at the *viewer's* own machine, and
   Render/Koyeb only expose one public port, so those random ports are
   unreachable anyway.
3. Fix: serve each deployed app **through the dashboard itself**, on
   `/app/<id>/` and `/app/<id>/healthz`. One public port, no extra setup.
   The internal health check (a real HTTP GET to the localhost target
   server) stays unchanged.

## Tested patch (apply to `app.py`, then add an empty `requirements.txt`)

The patch below was tested on a copy in `/tmp` on 2026-11-26 (not on the
draft itself — `app.py` here is untouched). Test result: deploy
`https://github.com/octocat/Hello-World` → `live`, health `ok`,
`url: "/app/1/"`; `/app/1/` returns the app page, `/app/1/healthz`
returns `{"status": "ok"}`; a second deploy supersedes the first and
Rollback restores it live with `/healthz` ok.

```diff
 def start_target(dep):
     server = ThreadingHTTPServer(("127.0.0.1", 0), make_target_handler(dep["repo_url"]))
     dep["port"] = server.server_address[1]
-    dep["url"] = "http://127.0.0.1:%d/" % dep["port"]
+    dep["url"] = "/app/%d/" % dep["id"]
     target_servers[dep["id"]] = server
     threading.Thread(target=server.serve_forever, daemon=True).start()
```

```diff
     def do_GET(self):
+        if self.path.startswith("/app/"):
+            try:
+                dep_id = int(self.path.split("/")[2])
+            except Exception:
+                return self._json(404, {"error": "not found"})
+            with deployments_lock:
+                dep = next((d for d in deployments if d["id"] == dep_id), None)
+            if dep is None or dep["status"] != "live":
+                return self._json(404, {"error": "app not live"})
+            if self.path.endswith("/healthz"):
+                return self._json(200, {"status": "ok"})
+            body = ("<html><body><h1>Deployed app</h1>"
+                    "<p>Simulated deployment of %s</p>"
+                    "<p><a href=\"healthz\">/healthz</a></p>"
+                    "</body></html>" % dep["repo_url"]).encode()
+            self.send_response(200)
+            self.send_header("Content-Type", "text/html; charset=utf-8")
+            self.send_header("Content-Length", str(len(body)))
+            self.end_headers()
+            self.wfile.write(body)
+            return
         if self.path == "/healthz":
```

```diff
 if __name__ == "__main__":
-    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
+    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
```

Also add an empty `requirements.txt` at the repo root (stdlib only, no
dependencies) so the host detects Python. No frontend change is needed:
the page already builds links from `d.url`, and `"/app/1/" + "healthz"`
resolves correctly.

## Recommended host: Render (free, no credit card)

Checked 2026-11-26 against Render's own free-tier write-up and 2026
pricing reviews: free web services need **no credit card**, 750 free
instance-hours per workspace per month, 512 MB RAM. Two limits to plan
around: the service **sleeps after 15 minutes idle** and takes about
**1 minute to wake** on the next request; going over the included
bandwidth without a card suspends the service instead of billing.

Steps (after the GitHub repo exists):
1. Sign up at render.com with GitHub (no card).
2. New → Web Service → pick the repo.
3. Build command: `pip install -r requirements.txt` · Start command:
   `python3 app.py` (Render sets `PORT` itself).
4. Open `https://<service>.onrender.com/` and deploy a repo to confirm
   the dashboard and `/app/1/healthz` both answer.

## Backup: Koyeb (free, usually no card — verify at signup)

One free Nano service (512 MB RAM, 0.1 vCPU), scales to zero after 1 hour
idle, cold start a few seconds, `*.koyeb.app` URL with HTTPS. Sources
agree it usually needs no card after GitHub verification, but note two
caveats: some regions may still prompt for a card, and one May 2026
report said the free tier was removed for new signups while later
(Aug–Nov 2026) reports say it is still available. Try Render first;
only fall back to Koyeb if Render blocks signup.

Not recommended here: Fly.io and Railway now need a card/trial credit
for new accounts; PythonAnywhere free runs WSGI apps, not a custom
`http.server` process like this one.

## Video tip

Because Render sleeps, open the demo URL once and wait ~1 minute for it
to wake **before** starting the screen recording (step 4, Nov 29–Dec 2),
or the recording will show the Render loading page instead of the
dashboard.

## Still needs Martin

1. Confirm the v1 draft as the public GitHub repo base (asked 2026-11-26
   10:32, unanswered).
2. GitHub account — the repo must exist before either host can deploy it.
3. Then: apply the patch above (or paste the v2 prompt into Kiro and let
   Kiro make the same change), push, and deploy on Render.
