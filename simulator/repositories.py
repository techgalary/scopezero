from threading import Lock

class RepositorySimulator:
    def __init__(self):
        self._lock = Lock()
        self.repositories = {name: {'files': ['README.md', 'example.py'], 'pull_requests': []} for name in ('evaluation-repository', 'public-repository')}

    def execute(self, request):
        with self._lock:
            repo = self.repositories.get(request.resource)
            if repo is None or request.service != 'github':
                raise ValueError('Unknown simulated target')
            if request.action in ('read_repository', 'list_files'):
                return {'simulated': True, 'files': list(repo['files'])}
            if request.action == 'create_pull_request':
                pr = {'id': len(repo['pull_requests']) + 1, 'title': 'Simulated change'}
                repo['pull_requests'].append(pr)
                return {'simulated': True, 'pull_request': pr.copy()}
            raise ValueError('Unsupported operation')
