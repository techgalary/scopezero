from pydantic import BaseModel, ConfigDict

class ResourcePolicy(BaseModel):
    model_config = ConfigDict(extra='forbid')
    service: str
    allowed_actions: frozenset[str]

class Policy(BaseModel):
    model_config = ConfigDict(extra='forbid')
    version: str
    resources: dict[str, ResourcePolicy]
