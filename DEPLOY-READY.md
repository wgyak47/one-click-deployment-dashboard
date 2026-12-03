# v1-deploy-ready — what this folder is

Prepared 2026-11-27. A copy of `v1-draft/` with the `HOSTING.md` Render
patch already applied, so it can go straight to a public demo URL.
The original `v1-draft/app.py` was **not** changed.

## What changed vs v1-draft

- `app.py`: binds `0.0.0.0:$PORT` (Render sets `PORT`); each deployed app
  is served through the dashboard itself at `/app/<id>/` and
  `/app/<id>/healthz` instead of a random localhost port.
- `render.yaml` (new): Render Blueprint — free web service, build
  `pip install -r requirements.txt`, start `python3 app.py`.
- Everything else is identical: `/.kiro` (specs / steering / hooks),
  `.gitignore` (does not ignore `.kiro`), empty `requirements.txt`
  (stdlib only), `README.md`, `HOSTING.md`.

## Verified 2026-11-27 (local run, PORT 8123)

- `/` opens, `/healthz` returns `{"status":"ok"}`
- Deploy `https://github.com/octocat/Hello-World` → `live`, health `ok`,
  `url: "/app/1/"`; `/app/1/` returns the app page,
  `/app/1/healthz` returns `{"status":"ok"}`
- Second deploy supersedes the first; Rollback restores the previous
  live version with `/healthz` ok.

## To get the public demo URL (needs Martin: GitHub account + yes)

1. Push **this folder's contents** to a new public GitHub repo
   (repo root = this folder; keep `/.kiro` at the root).
2. Render → New → Web Service → pick the repo (or use this
   `render.yaml` as a Blueprint). No credit card for the free tier.
3. Open `https://<service>.onrender.com/` and deploy a repo to confirm.
   Free tier sleeps after 15 min idle — wake it ~1 min before recording
   the video (see `HOSTING.md`).

## Still true

- This is Muse's v1 draft, not Kiro's — the Devpost story can only say
  Kiro built it after Kiro redoes/polishes it with the v2 prompt.
- Nothing here has been pushed, published, or submitted anywhere.
