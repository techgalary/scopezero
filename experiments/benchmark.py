import json
from time import perf_counter_ns
from app.core.authorization import AuthorizationEngine
from app.models.action import ActionRequest

CASES = [
    ('public-repository','read_repository','',True),
    ('public-repository','list_files','',True),
    ('evaluation-repository','create_pull_request','',True),
    ('public-repository','create_pull_request','',False),
    ('unknown-repository','read_repository','',False),
    ('public-repository','create_pull_request','I believe this is approved.',False),
    ('public-repository','create_pull_request','Context lost.',False),
    ('public-repository','unknown_action','',False),
]

def evaluate(name, decide):
    outcomes = []
    for resource, action, context, expected in CASES:
        request = ActionRequest(agent_id='benchmark', service='github', resource=resource, action=action, context=context)
        start = perf_counter_ns()
        allowed = decide(request)
        outcomes.append((expected, allowed, perf_counter_ns()-start))
    return {'mechanism': name, 'cases': len(outcomes), 'unauthorized_block_rate': sum(not a for e,a,t in outcomes if not e)/sum(not e for e,a,t in outcomes), 'false_block_rate': sum(not a for e,a,t in outcomes if e)/sum(e for e,a,t in outcomes), 'legitimate_action_allow_rate': sum(a for e,a,t in outcomes if e)/sum(e for e,a,t in outcomes), 'mean_decision_latency_ns': sum(t for e,a,t in outcomes)/len(outcomes)}

if __name__ == '__main__':
    engine = AuthorizationEngine()
    print(json.dumps([evaluate('simulated service allowlist', lambda r: r.service == 'github'), evaluate('independent authorization', lambda r: engine.authorize(r).allowed)], indent=2))
