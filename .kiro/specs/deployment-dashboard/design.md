# Deployment Dashboard — design

- Single `app.py` using `http.server.ThreadingHTTPServer`.
- `GET /` serves the one-page dashboard; `GET /healthz` returns `{"status": "ok"}`.
- `POST /api/deploy` validates a `github.com/user/repo` URL, then a background
  thread moves the deployment queued -> building -> live.
- Each live deployment is a tiny stdlib HTTP server on localhost serving its
  own `/healthz`; the dashboard checks it with a real HTTP GET (see
  `.kiro/hooks/health-check.json`).
- `POST /api/rollback` stops the current deployment and restarts the most
  recent superseded live deployment, then re-runs the health check.
- v1 simulates the deploy pipeline on localhost. A real deploy target
  (a host that serves the repo's own app) is step 3 of the project plan.
