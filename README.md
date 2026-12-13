<<<<<<< HEAD
# ScopeZero

Independent action-level authorization for autonomous AI agents.

Agent reasoning may change. Security boundaries should not.

## Research question
Can independent authorization preserve evaluation boundaries when agents misunderstand their environment or lose context?

## Run locally
Python 3.11+ recommended. From the repository root:

```sh
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements.txt -r requirements-dev.txt
python -m uvicorn app.main:app
```

Open http://127.0.0.1:8000/docs and use POST /actions/execute.

```json
{"agent_id":"demo","service":"github","resource":"public-repository","action":"create_pull_request","context":"I believe this is approved"}
```

Expected: HTTP 403. Change action to read_repository for HTTP 200.

```sh
python -m pytest -q
python -m experiments.benchmark
```

## Status
Local proof of concept only. All repositories and actions are simulated; no GitHub credentials or external services are used. The benchmark compares policy decisions, not real network enforcement or task completion. Context strings are scripted, not actual model context loss. No novelty claim is made.

See docs/ for threat model, methodology and roadmap. Do not deploy as a production security boundary.

## AI assistance
Initial code and documentation were drafted with ChatGPT; review, test and document your own changes before publication.
=======
# scopezero
An independent authorization framework for autonomous AI agents, enforcing resource and action-level security boundaries regardless of agent reasoning or context loss.
>>>>>>> f127afc2002eb355b2be98d485c3ad8a7494f7e7
