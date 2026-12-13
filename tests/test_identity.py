import pytest
from fastapi.testclient import TestClient
from app.main import create_app
from app.core.identity import Identity

@pytest.mark.parametrize('token,claimed,status', [(None,'lab-agent',401),('wrong','lab-agent',401),('test-secret','other',403),('test-secret','lab-agent',200)])
def test_identity(tmp_path,token,claimed,status):
    client=TestClient(create_app(tmp_path/'audit.jsonl',require_identity=True,identity=Identity('test-secret','lab-agent')))
    headers={'Authorization':'Bearer '+token} if token else {}
    response=client.post('/actions/execute',headers=headers,json=dict(agent_id=claimed,service='github',resource='public-repository',action='read_repository'))
    assert response.status_code == status

def test_missing_configuration(tmp_path):
    client=TestClient(create_app(tmp_path/'audit.jsonl',require_identity=True,identity=Identity('')))
    assert client.post('/actions/execute',json=dict(agent_id='lab-agent',service='github',resource='public-repository',action='read_repository')).status_code == 503
