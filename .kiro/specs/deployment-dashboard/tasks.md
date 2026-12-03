# Deployment Dashboard — tasks

- [x] One-page dashboard: deploy form + deployments list + rollback button.
- [x] Deploy status: queued -> building -> live / failed.
- [x] Health check: real HTTP GET to the deployed app's `/healthz`, shows ok/fail.
- [x] Rollback: restores the previous successful deployment.
- [x] Dashboard's own `/healthz` returns `{"status": "ok"}`.
- [ ] Step 3: wire a real deploy target so a repo's own app is served, not a simulation.
- [ ] Step 4: record the ~2-minute demo video (see `kiroween-project-plan.md`).
