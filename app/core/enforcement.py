class Gateway:
    def __init__(self, engine, simulator, audit):
        self.engine, self.simulator, self.audit = engine, simulator, audit

    def execute(self, request):
        decision = self.engine.authorize(request)
        event_id = self.audit.record(request, decision)
        result = self.simulator.execute(request) if decision.allowed else None
        return {'authorization': decision.model_dump(), 'event_id': event_id, 'result': result}
