import json
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock
from uuid import uuid4

class AuditLog:
    def __init__(self, path):
        self.path = Path(path)
        self.lock = Lock()

    def record(self, request, decision):
        event = {'event_id': str(uuid4()), 'timestamp': datetime.now(timezone.utc).isoformat(), **request.model_dump(exclude={'context'}), **decision.model_dump()}
        with self.lock:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open('a', encoding='utf-8') as stream:
                stream.write(json.dumps(event) + '\n')
        return event['event_id']
