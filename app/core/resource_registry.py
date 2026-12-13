class ResourceRegistry:
    def __init__(self, policy):
        self._resources = dict(policy.resources)

    def resolve(self, resource):
        return self._resources.get(resource)
