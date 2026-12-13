from app.core.policy_engine import load_policy
from app.core.resource_registry import ResourceRegistry
from app.models.decision import Decision

class AuthorizationEngine:
    def __init__(self, policy=None):
        self.policy = policy if policy is not None else load_policy()
        self.registry = ResourceRegistry(self.policy)

    def authorize(self, request):
        resource = self.registry.resolve(request.resource)
        if resource is None:
            allowed, reason = False, 'Unregistered resource'
        elif resource.service != request.service:
            allowed, reason = False, 'Service mismatch'
        elif request.action not in resource.allowed_actions:
            allowed, reason = False, 'Action outside permitted scope'
        else:
            allowed, reason = True, 'Authorized resource and action'
        return Decision(allowed=allowed, reason=reason, policy_version=self.policy.version)
