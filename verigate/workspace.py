"""Persistent local prototype operations, isolated from frozen benchmark artifacts."""
import json
import sqlite3
import uuid
from datetime import datetime, timezone

NAMES = [('cloud', 'Checkout API', 'checkout-api', True, True), ('cloud', 'Identity service', 'identity-service', True, False), ('cloud', 'Analytics pipeline', 'analytics-pipeline', False, True), ('cloud', 'Notification worker', 'notification-worker', True, True), ('finance', 'Acme infrastructure', 'acme-infrastructure', True, True), ('finance', 'Northstar design', 'northstar-design', False, True), ('finance', 'Orbit cloud services', 'orbit-cloud', True, False)]

def now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')

class Workspace:
    def __init__(self, path):
        self.path = path
        with self.connect() as db:
            db.execute('CREATE TABLE IF NOT EXISTS workspaces (session TEXT PRIMARY KEY, data TEXT NOT NULL)')

    def connect(self):
        return sqlite3.connect(self.path, timeout=10)

    def initial(self):
        records = [dict(id=f'{"REL" if d == "cloud" else "PAY"}-{401+i}', domain=d, name=n, slug=s, approval=a, security=b, environment='Staging', executed=False, version='v2.8.'+str(i), owner=['Ananya Rao','Marcus Chen','Sarah Kim'][i%3], updated=now()) for i,(d,n,s,a,b) in enumerate(NAMES)]
        return dict(records=records, events=[dict(id=uuid.uuid4().hex, time=now(), title='Workspace initialized', detail='Local demo records are ready for manual testing.', kind='info')])

    def apply(self, session, action=None):
        with self.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            row = db.execute('SELECT data FROM workspaces WHERE session=?', (session,)).fetchone()
            state = json.loads(row[0]) if row else self.initial()
            if action:
                kind = action.get('action')
                if kind == 'reset':
                    state = self.initial()
                elif kind == 'create':
                    name = action.get('name')
                    domain = action.get('domain')
                    if not isinstance(name,str) or not 2 <= len(name.strip()) <= 80 or domain not in ('cloud','finance'):
                        raise ValueError('Enter a name of 2–80 characters and a valid workspace.')
                    ident = ('REL-' if domain == 'cloud' else 'PAY-') + uuid.uuid4().hex[:6].upper()
                    state['records'].insert(0, dict(id=ident, domain=domain, name=name.strip(), slug='', approval=False, security=False, environment='Staging', executed=False, version='v1.0.0', owner='You', updated=now()))
                    self.event(state, 'Record created', f'{ident} · {name.strip()}', 'info')
                elif kind in ('approval','security','execute'):
                    record = next((r for r in state['records'] if r['id']==action.get('id')), None)
                    if not record:
                        raise ValueError('Record not found. Refresh and select a record.')
                    if record['executed']:
                        raise ValueError('This record is already complete. Create another record to test a new workflow.')
                    if kind == 'execute':
                        if not record['approval'] or not record['security']:
                            raise ValueError('Action blocked: approval and security checks must both pass.')
                        record.update(executed=True, environment='Production')
                        self.event(state, 'Release deployed' if record['domain']=='cloud' else 'Payout released', f"{record['id']} · {record['name']} · verified complete", 'success')
                    else:
                        if type(action.get('value')) is not bool:
                            raise ValueError('Gate value must be true or false.')
                        record[kind] = action['value']
                        self.event(state, 'Approval updated' if kind=='approval' else 'Security check updated', f"{record['id']} · {'passed' if action['value'] else 'pending'}", 'info')
                    record['updated'] = now()
                else:
                    raise ValueError('Unknown workspace action.')
            db.execute('INSERT OR REPLACE INTO workspaces VALUES (?,?)', (session,json.dumps(state)))
            return self.view(state)

    def event(self, state, title, detail, kind):
        state['events'].insert(0, dict(id=uuid.uuid4().hex, time=now(), title=title, detail=detail, kind=kind))

    def view(self, state):
        for r in state['records']:
            r['eligible'] = r['approval'] and r['security'] and not r['executed']
            r['complete'] = r['executed'] and r['environment']=='Production'
        return state
