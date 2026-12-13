from pathlib import Path
from fastapi import FastAPI, HTTPException, Header
from app.models.action import ActionRequest
from app.core.authorization import AuthorizationEngine
from app.core.enforcement import Gateway
from app.monitoring.audit import AuditLog
from simulator.repositories import RepositorySimulator

from app.core.identity import Identity

def create_app(log_path=None, *, require_identity=None, identity=None):
    import os
    if require_identity is None:
        require_identity = os.getenv("SCOPEZERO_REQUIRE_IDENTITY", "1") != "0"
    identity = identity or Identity()
    app = FastAPI(title='ScopeZero', version='0.2.0')
    gateway = Gateway(AuthorizationEngine(), RepositorySimulator(), AuditLog(log_path or Path('logs/audit.jsonl')))
    app.state.gateway = gateway

    @app.get('/')
    def home():
        return {'project': 'ScopeZero', 'environment': 'simulation'}

    @app.get('/health')
    def health():
        return {'status': 'healthy'}

    @app.post('/actions/execute')
    def execute(request: ActionRequest, authorization: str | None = Header(default=None)):
        if require_identity:
            identity.verify(authorization, request.agent_id)
        try:
            result = gateway.execute(request)
        except ValueError as error:
            raise HTTPException(400, str(error)) from error
        except OSError as error:
            raise HTTPException(503, 'Audit unavailable; execution refused') from error
        if not result['authorization']['allowed']:
            raise HTTPException(403, result)
        return result
    return app

app = create_app()
