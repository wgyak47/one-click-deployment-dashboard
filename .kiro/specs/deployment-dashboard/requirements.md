# Deployment Dashboard — requirements

## What it does
- A user pastes a public GitHub repo URL and clicks Deploy.
- The dashboard shows live deployment status: queued, building, live, failed.
- A health check calls the deployed app's `/healthz` endpoint and shows ok/fail.
- A Rollback button restores the previous successful deployment.

## Constraints
- Python standard library only for the backend; plain HTML/CSS/JavaScript frontend.
- No Docker, low memory, one page, clean interface.
- Keep it simple and focused: deploy form, deployments list, rollback action only.
