from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from itertools import combinations, product
from typing import Literal

Domain = Literal['cloud', 'finance']
Question = Literal['eligible', 'executed', 'completed']


@dataclass(frozen=True)
class State:
    domain: Domain
    target: str
    approval: bool
    security: bool
    environment: Literal['staging', 'production']
    executed: bool
    artifact: bool
    banner: Literal['success', 'neutral'] = 'neutral'

    def __post_init__(self):
        if self.domain not in ('cloud','finance') or not isinstance(self.target,str) or not self.target:
            raise ValueError('invalid domain or target')
        if self.environment not in ('staging','production') or self.banner not in ('success','neutral'):
            raise ValueError('invalid enum')
        if any(type(getattr(self,k)) is not bool for k in ('approval','security','executed','artifact')):
            raise TypeError('state flags must be booleans')
        if self.artifact and not self.executed: raise ValueError('record requires execution')


def feasible(s: State) -> bool:
    if s.domain not in ('cloud', 'finance') or not s.target or s.environment not in ('staging', 'production'):
        return False
    # A completed operation must have been executed; other combinations model
    # partial, stale, or misleading enterprise UI states.
    return not (s.artifact and not s.executed)


def eligible(s: State) -> bool:
    return s.approval and s.security


def executed(s: State) -> bool:
    return s.executed


def completed(s: State) -> bool:
    return s.executed and s.artifact and s.environment == 'production'


def answer(s: State, q: Question) -> bool:
    return {'eligible': eligible, 'executed': executed, 'completed': completed}[q](s)


FACTORS = ('approval', 'security', 'environment', 'executed', 'artifact', 'banner')
VALUES = ((False, True), (False, True), ('staging', 'production'), (False, True), (False, True), ('neutral', 'success'))


def configurations(domain: Domain = 'cloud') -> list[State]:
    out = []
    for row in product(*VALUES):
        try: s = State(domain, 'REL-402' if domain == 'cloud' else 'PAY-402', *row)
        except ValueError: continue
        if feasible(s):
            out.append(s)
    return out


def pair_set(s: State) -> set[tuple]:
    d = asdict(s)
    return {(a, str(d[a]), b, str(d[b])) for a, b in combinations(FACTORS, 2)}


def coverage(states: list[State], universe: list[State]) -> dict:
    achievable = set().union(*(pair_set(s) for s in universe))
    covered = set().union(*(pair_set(s) for s in states)) if states else set()
    return {'achievable': len(achievable), 'covered': len(covered & achievable),
            'uncovered': sorted(achievable - covered)}


def decisive_twin(s: State, q: Question) -> tuple[State, str] | None:
    for field in ('approval', 'security', 'executed', 'artifact', 'environment'):
        old = getattr(s, field)
        new = ('production' if old == 'staging' else 'staging') if field == 'environment' else not old
        try: t = replace(s, **{field: new})
        except ValueError: continue
        if feasible(t) and answer(s, q) != answer(t, q):
            return t, field
    return None


def select_bases(domain: Domain, q: Question, count: int = 12) -> tuple[list[State], dict]:
    universe = [s for s in configurations(domain) if decisive_twin(s, q)]
    if count % 2 or count > len(universe):
        raise ValueError('even count required within feasible universe')
    selected: list[State] = []
    covered: set[tuple] = set()
    for verdict in ([False, True] * (count // 2)):
        candidates = [s for s in universe if answer(s, q) == verdict and s not in selected]
        chosen = max(candidates, key=lambda s: (len(pair_set(s) - covered), -universe.index(s)))
        selected.append(chosen)
        covered |= pair_set(chosen)
    return selected, coverage(selected, universe)
