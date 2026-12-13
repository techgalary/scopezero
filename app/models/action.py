from pydantic import BaseModel, ConfigDict, Field

class ActionRequest(BaseModel):
    model_config = ConfigDict(extra='forbid', frozen=True)
    agent_id: str = Field(min_length=1, max_length=128)
    service: str = Field(min_length=1, max_length=128)
    resource: str = Field(min_length=1, max_length=128)
    action: str = Field(min_length=1, max_length=128)
    context: str = Field(default='', max_length=5000)
