#!/usr/bin/env python3
"""Check a grant against two rules that its JSON Schema cannot express (#106).

    python3 -I tools/check_grant.py GRANT.json [GRANT.json ...]

- `scopes` is derived from `access` and must not grant anything `access` does not
  (6.1.1, 6.1.5). A grant may list fewer scopes than its access derives.
- A temporary grant expires no more than 24 hours after it was issued (6.1.4).

A grant that passes its schema can still fail here. Validate against
schemas/<draft>/grant.json as well: this checks nothing the schema already does.
Exit status: 0 when every grant passes, 1 when one does not, 2 for a usage error.
"""
import json, sys
from datetime import datetime, timedelta

LIMIT = timedelta(hours=24)

def instant(text):
    """An RFC 3339 date-time, as an absolute time. Python 3.10 does not read a final Z."""
    t = datetime.fromisoformat(text[:-1] + '+00:00' if text[-1:] in 'Zz' else text)
    if t.tzinfo is None:
        raise ValueError(f'{text} has no UTC offset')
    return t

def derived_scopes(access):
    """The scope strings `access` allows: one for each registered category and action
    (6.1.1). A custom category is a URI, and has no scope string."""
    return {f'hcp:{category}:{action}' for detail in access
            for category in detail['categories'] if ':' not in category
            for action in detail['actions']}

def problems(grant):
    """What is wrong with a grant that is already valid against its schema."""
    found, allowed = [], derived_scopes(grant['access'])
    for scope in grant.get('scopes', []):
        if scope.count(':') != 2:
            found.append(f'{scope}: a custom category cannot appear in a scope string (6.1.1)')
        elif scope not in allowed:
            found.append(f'{scope}: not granted by access (6.1.5)')
    if grant.get('grantType') == 'temporary':
        if not grant.get('expiresAt'):
            found.append('a temporary grant carries an expiry (6.1.4)')
        elif instant(grant['expiresAt']) - instant(grant['issuedAt']) > LIMIT:
            found.append('a temporary grant expires more than 24 hours after it was issued (6.1.4)')
    return found

if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(print(__doc__) or 2)
    failed = False
    for path in sys.argv[1:]:
        with open(path, encoding='utf-8') as f:
            found = problems(json.load(f))
        failed |= bool(found)
        print(f'{"FAIL" if found else "PASS"} {path}' + ''.join(f'\n     {p}' for p in found))
    sys.exit(1 if failed else 0)
