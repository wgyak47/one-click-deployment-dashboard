# One-Click Deployment Dashboard — v1 reference draft

Reference draft prepared 2026-11-26 for the Kiroween 2026 submission
(Frankenstein category, draft ID 1310211). It is **not** the retired
deployment starter in `~/workspace/spaces/app-deployment/` — that folder
was not touched, copied, or run. This is fresh code written for this project.

**Honest note:** this draft was written by Muse as a starting point so the
flow can be tested today. The Devpost story should only claim Kiro built it
if Kiro actually generates/refines it — paste the v2 prompt from
`kiroween-project-plan.md` into a new Kiro project and let Kiro rebuild or
refine this draft, keeping the `/.kiro` spec, steering, and hook files.

## Run it

```bash
cd v1-draft
python3 app.py
# open http://127.0.0.1:8000/
```

## Try the demo flow (about 1 minute)

1. Paste `https://github.com/user/repo`, click Deploy — status goes
   queued -> building -> live, health becomes ok, and "open app" links to a
   live page whose `/healthz` returns `{"status": "ok"}`.
2. Deploy a second repo — the first becomes "superseded".
3. Click "Simulate failed deploy", then Rollback on the live one — the
   previous deployment comes back live with health ok.

## What is real vs simulated

- Real: the dashboard server, status transitions, rollback, and the health
  check (a real HTTP GET to the deployed app's `/healthz`).
- Simulated: the "deployed app" is a tiny stdlib server on localhost, not
  the repo's own code. Wiring a real deploy target is step 3 of the plan
  (Nov 25–28), after this flow is confirmed.

## Files

- `app.py` — stdlib-only backend + one-page frontend, no dependencies.
- `.kiro/specs/deployment-dashboard/` — requirements, design, tasks.
- `.kiro/steering/layout-and-health.md` — one-page layout + `/healthz` contract.
- `.kiro/hooks/health-check.json` — health check runs after every deploy.

## Still needed before submission (due 2026-12-05 06:00 Beijing)

- Public GitHub repo with this code + `/.kiro` (step 2, blocked until now
  by having no code — this draft unblocks it).
- A public demo URL (step 3).
- A YouTube demo video under 3 minutes (step 4, script in the plan).
- Project story, Built with tags, and final Submit on the Devpost draft.
