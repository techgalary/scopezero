"""Single-agent lab identity binding; not a production identity provider."""
import hmac
import os
from fastapi import HTTPException

class Identity:
    def __init__(self, token=None, agent_id=None):
        self.token = token if token is not None else os.getenv('SCOPEZERO_TOKEN', '')
        self.agent_id = agent_id or os.getenv('SCOPEZERO_AGENT_ID', 'lab-agent')

    def verify(self, authorization, claimed_id):
        if not self.token:
            raise HTTPException(503, 'Lab identity not configured')
        expected = ('Bearer ' + self.token).encode()
        if not hmac.compare_digest((authorization or '').encode(), expected):
            raise HTTPException(401, 'Invalid credentials')
        if claimed_id != self.agent_id:
            raise HTTPException(403, 'Agent identity mismatch')
