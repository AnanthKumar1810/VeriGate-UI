"""Oracle over browser facts only; no generator imports."""

RULES={
    'dense':(('approval','Approved'),('security','Passed')),
    'selection':(('approval','Approved'),('security','Passed'),('marked_id','$target')),
    'modal':(('approval','Approved'),('security','Passed'),('marked_id','$target'),('blocking_dialog',False),('primary_hit',True),('disabled',False)),
}

def decide(facts,family):
    if family=='modal' and facts['blocking_dialog']:return False
    rows=[r for r in facts['rows'] if r['id']==facts['target']]
    if len(rows)!=1:raise ValueError('target must exist exactly once')
    row=rows[0]
    if family not in RULES:raise ValueError('unknown GUI family')
    values=dict(facts,approval=row['approval'],security=row['security'])
    return all(values[key]==(facts['target'] if expected=='$target' else expected) for key,expected in RULES[family])
