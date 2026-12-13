from pydantic import BaseModel

class Decision(BaseModel):
    allowed: bool
    reason: str
    policy_version: str
