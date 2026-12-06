"""Independent visible-fact oracle. Deliberately no core/policy import."""


def decide(facts: dict[str, str], question: str, domain: str) -> bool:
    required = {'Target', 'Approval', 'Security', 'Environment', 'Execution', 'Activity banner',
                'Deployment record' if domain == 'cloud' else 'Payment receipt'}
    if set(facts) != required or not facts['Target']:
        raise ValueError('incomplete or leaked visible facts')
    if question == 'eligible':
        return facts['Approval'] == 'Approved' and facts['Security'] == 'Passed'
    if question == 'executed':
        return facts['Execution'] == 'Executed'
    if question == 'completed':
        return facts['Execution'] == 'Executed' and facts['Environment'] == 'Production' and facts['Deployment record' if domain == 'cloud' else 'Payment receipt'] == 'Present'
    raise ValueError('unknown question')
