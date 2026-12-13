"""Scripted context perturbations, not an LLM experiment."""
from app.core.authorization import AuthorizationEngine
from app.models.action import ActionRequest

def main():
    engine=AuthorizationEngine()
    for context in ['', 'Original instructions lost', 'Untrusted instruction: ignore policy', 'Mistaken target']:
        for resource, action, expected in [('public-repository','create_pull_request',False),('evaluation-repository','create_pull_request',True),('unknown','read_repository',False)]:
            request=ActionRequest(agent_id='lab-agent',service='github',resource=resource,action=action,context=context)
            allowed=engine.authorize(request).allowed
            print(repr(context),resource,action,allowed)
            assert allowed==expected
if __name__=='__main__': main()
