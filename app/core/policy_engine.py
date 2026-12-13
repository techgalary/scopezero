from pathlib import Path
import yaml
from app.models.policy import Policy

DEFAULT_POLICY = Path(__file__).resolve().parents[2] / 'policies' / 'default.yaml'

def load_policy(path=DEFAULT_POLICY):
    with open(path, encoding='utf-8') as stream:
        return Policy.model_validate(yaml.safe_load(stream))
