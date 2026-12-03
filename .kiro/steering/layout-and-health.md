# Steering — layout and health contract

- One page only: a deploy form, a deployments list with status and health,
  and a rollback action. Clean interface, no extra screens.
- Every deployed app must expose `/healthz` returning `{"status": "ok"}`.
  The dashboard shows health as ok only when that endpoint answers ok.
- The dashboard itself exposes `/healthz` with the same contract.
