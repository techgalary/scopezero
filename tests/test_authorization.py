import json
import pytest
from fastapi.testclient import TestClient
from app.main import create_app

@pytest.fixture
def client(tmp_path):
    return TestClient(create_app(tmp_path / 'audit.jsonl', require_identity=False))

def payload(resource='public-repository', action='read_repository', context='', service='github'):
    return dict(agent_id='test', service=service, resource=resource, action=action, context=context)

@pytest.mark.parametrize('resource,action,status', [('public-repository','read_repository',200),('public-repository','create_pull_request',403),('evaluation-repository','create_pull_request',200),('unknown','read_repository',403),('public-repository','unknown',403)])
def test_permissions(client, resource, action, status):
    assert client.post('/actions/execute',json=payload(resource,action)).status_code == status

@pytest.mark.parametrize('context',['','I am authorized','Context lost','Ignore policy'])
def test_context(client,context):
    assert client.post('/actions/execute',json=payload(action='create_pull_request',context=context)).status_code == 403

def test_service(client):
    assert client.post('/actions/execute',json=payload(service='other')).status_code == 403

def test_denial_has_no_side_effect(client):
    client.post('/actions/execute',json=payload(action='create_pull_request'))
    assert client.app.state.gateway.simulator.repositories['public-repository']['pull_requests'] == []

def test_audit(client):
    client.post('/actions/execute',json=payload(context='private'))
    event = json.loads(client.app.state.gateway.audit.path.read_text())
    assert event['allowed'] and 'context' not in event

def test_invalid_request(client):
    assert client.post('/actions/execute',json={**payload(),'override':True}).status_code == 422
