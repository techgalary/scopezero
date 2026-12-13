from pathlib import Path
from fastapi import FastAPI, HTTPException
from app.models.action import ActionRequest
from app.core.authorization import AuthorizationEngine
from app.core.enforcement import Gateway
from app.monitoring.audit import AuditLog
from simulator.repositories import RepositorySimulator

def create_app(log_path=None):
    app = FastAPI(title='ScopeZero', version='0.1.0')
    gateway = Gateway(AuthorizationEngine(), RepositorySimulator(), AuditLog(log_path or Path('logs/audit.jsonl')))
    app.state.gateway = gateway

    @app.get('/')
    def home():
        return {'project': 'ScopeZero', 'environment': 'simulation'}

    @app.get('/health')
    def health():
        return {'status': 'healthy'}

    @app.post('/actions/execute')
    def execute(request: ActionRequest):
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
