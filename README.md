# ScopeZero v0.2.0
Independent authorization for autonomous AI agents. Research prototype using synthetic repositories only.

## Codespaces quick start
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
python -m pytest -q
python -m experiments.benchmark
python -m experiments.context_loss
export SCOPEZERO_TOKEN=$(python -c 'import secrets; print(secrets.token_hex(32))')
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```
Keep the forwarded port private. POST /actions/execute requires the Authorization header `Bearer <your token>` and agent_id `lab-agent`. Health and docs do not require authentication. No real GitHub credentials are needed.

## Docker lab
Stop the previous server if desired. In a terminal with Docker Compose:
```bash
export SCOPEZERO_TOKEN=$(python -c 'import secrets; print(secrets.token_hex(32))')
docker compose up --build --abort-on-container-exit --exit-code-from agent
docker compose down
```
The agent and gateway share an internal network, with no published ports. The simulated resources live inside the gateway. The probe checks allowed and denied operations and attempts a connection to a reserved documentation address. That failed connection alone is not proof of complete egress isolation. Docker execution has not been verified in the authoring environment; CI includes a smoke test.

## Limitations
Single shared lab identity, no per-agent policy or production credential lifecycle. Explicitly setting SCOPEZERO_REQUIRE_IDENTITY=0 disables authentication for local tests only. Never expose that mode publicly. Audit logs are not tamper resistant and Docker lab logs are ephemeral. Scripted context perturbations are not actual LLM context loss or prompt-injection evaluations. No production security or novelty claim. See docs/ for the research plan. No license has been selected.
