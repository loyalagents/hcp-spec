"""Validate the HCP JSON Schemas and the selected source examples enumerated below.

Example coverage is not exhaustive. These checks do not exercise a running
implementation or establish behavioral conformance.

Usage: python3 -I tools/check_schemas.py SCHEMA_DIR SOURCE_DIR

- Every schema is a valid JSON Schema 2020-12 document, and every $ref resolves.
- A concrete example (no {placeholder} values) is validated in full, with format checking.
- A template example (placeholders such as "{ISO-8601}" or "a | b") is compared member by member:
  every member it shows is defined by the schema, every member the schema requires is shown, and
  every alternative written "a | b" is a value the schema allows.
- Cross-member rules: a VC Evidence entry's content.evidence points at an item whose role is content,
  and the credential's subject is the entry's subject (14.2).
- The MCP tools' inputSchemas (10.3) are valid JSON Schemas.
- Draft 4 adds selected request-purpose, HTTP mapping/header/problem, fixed completion-shape,
  and MCP structured/text consistency checks. These do not test provider runtime behavior.
Prints PASS/FAIL lines and a list of findings; exit 1 on any FAIL.
"""
import copy, json, os, re, sys, tempfile
from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

SD, SRC = sys.argv[1], sys.argv[2]
fails = []
def check(ok, msg):
    print(('PASS ' if ok else 'FAIL ') + msg)
    if not ok: fails.append(msg)

# ---------------------------------------------------------------- load schemas
schemas = {}
for root, _, files in os.walk(SD):
    for f in files:
        if f.endswith('.json'):
            s = json.load(open(os.path.join(root, f)))
            schemas[s['$id']] = s
registry = Registry().with_resources([(i, Resource.from_contents(s)) for i, s in schemas.items()])
BASE = next(iter(schemas)).rsplit('/', 1)[0].replace('/operations', '') + '/'
D4 = int(BASE.rstrip('/').rsplit('-', 1)[1]) >= 4
def sid(name): return BASE + name + '.json'
bad = []
for i, s in schemas.items():
    try: Draft202012Validator.check_schema(s)
    except Exception as e: bad.append((i, str(e)[:100]))
check(not bad, f'{len(schemas)} schemas are valid JSON Schema 2020-12 {bad}')

def validator(name, fragment=''):
    return Draft202012Validator({'$ref': sid(name) + fragment}, registry=registry, format_checker=FormatChecker())
unres = []
for i in schemas:
    try: validator(i[len(BASE):-5]).is_valid({})
    except Exception as e: unres.append((i, str(e)[:80]))
check(not unres, f'every $ref resolves {unres}')

# ---------------------------------------------------------------- examples from the source
_OLD = None
if os.path.exists(os.path.join(SRC, 'intro.md')):   # Draft 3 Group 8: examples keyed by their old section numbers
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import restructure
    _OLD = restructure.old_layout(SRC)
MALFORMED = []   # (file, section, form, parse error, first line): recognized JSON examples that do not parse (#15)
def parse(f, sec, form, text):
    """the parsed example in a list, or an empty list once the error is recorded"""
    try: return [json.loads(text)]
    except ValueError as err:
        MALFORMED.append((f, sec, form, str(err), text.strip().split('\n')[0][:60])); return []
def scan(f, lines):
    sec = '?'; i = 0
    while i < len(lines):
        m = re.match(r'^#+ (\d[\d.]*)', lines[i])
        if m: sec = m.group(1)
        if re.match(r'^    (HTTP/1\.1 \d{3}|(GET|POST|PUT|DELETE|PATCH) /\S* HTTP/1\.1)', lines[i]):
            # an HTTP message (Group 8c, RS9): the JSON body follows the first blank line
            b = []
            while i < len(lines) and (lines[i].startswith('    ') or not lines[i].strip()) and not (b and re.match(r'^    (HTTP/1\.1 \d{3}|(GET|POST|PUT|DELETE|PATCH) /)', lines[i])):
                b.append(lines[i][4:] if lines[i].startswith('    ') else ''); i += 1
            body = '\n'.join(b).split('\n\n', 1)
            if len(body) == 2 and body[1].strip().startswith('{'):
                for j in parse(f, sec, 'HTTP body', body[1].strip()): yield f, sec, j
            continue
        if lines[i].startswith(('    {', '    "')) and not (i and lines[i - 1].startswith('    ')):
            member = lines[i].startswith('    "'); b = []
            while i < len(lines) and (lines[i].startswith('    ') or not lines[i].strip()):
                b.append(lines[i][4:]); i += 1
            t = '\n'.join(b).strip()
            if member:
                for j in parse(f, sec, 'member fragment', '{' + t.rstrip(',') + '}'): yield f, sec + 'f', j
            else:
                for j in parse(f, sec, 'object', t): yield f, sec, j
            continue
        i += 1
def blocks():
    for n in range(1, 28):
        f = f's{n}.md'
        yield from scan(f, (_OLD[f] if _OLD else open(os.path.join(SRC, f)).read()).split('\n'))
EX = {}
for f, sec, j in blocks():
    EX.setdefault(sec, []).append(j)
if MALFORMED:   # stop here, with where and why: the checks below look examples up, and would fail on a missing one
    for f, s, form, err, first in MALFORMED:
        print(f"FAIL {f} (section {s} in the checker's numbering), {form} does not parse: {err}; it starts {first!r} (#15)")
    print(f'{len(MALFORMED)} FAIL'); sys.exit(1)

PH = re.compile(r'\{[^{}]*\}|\.\.\.')
def is_template(x):
    if isinstance(x, str): return bool(PH.search(x)) or ' | ' in x
    if isinstance(x, dict): return any(is_template(v) for v in x.values())
    if isinstance(x, list): return any(is_template(v) for v in x)
    return False

def resolve(s, base, branches=False):
    """-> list of (schema, base, conditional) for s with $ref and allOf followed; with branches, also
    then/else/anyOf (their members count as defined, their requirements as conditional)."""
    out, todo = [], [(s, base, False)]
    while todo:
        s, b, cond = todo.pop()
        if not isinstance(s, dict): continue
        if '$ref' in s:
            u = s['$ref']; full = u if u.startswith('http') else b.rsplit('/', 1)[0] + '/' + u
            doc, frag = (full.split('#') + [''])[:2]
            doc = os.path.normpath(doc.replace('https://', '')).replace('https:/', 'https://')
            doc = 'https://' + doc if not doc.startswith('https://') else doc
            t = schemas[doc]
            for p in [k for k in frag.split('/') if k]: t = t[p]
            todo.append((t, doc, cond))
        out.append((s, b, cond))
        for a in s.get('allOf', []): todo.append((a, b, cond))
        if branches:
            for k in ('then', 'else'):
                if k in s: todo.append((s[k], b, True))
            for a in s.get('anyOf', []): todo.append((a, b, True))
    return out

def props(s, base):
    P, R, E = {}, set(), None
    for t, b, cond in resolve(s, base, True):
        for k, v in t.get('properties', {}).items(): P.setdefault(k, []).append((v, b))
        if 'required' in t and not cond: R |= set(t['required'])
        if 'enum' in t: E = (E or []) + t['enum']
        if 'const' in t: E = (E or []) + [t['const']]
        for a in t.get('anyOf', []):
            for tt, _, _ in resolve(a, b):
                if 'enum' in tt: E = (E or []) + tt['enum']
    return P, R, E

def items_schema(s, base):
    for t, b, _ in resolve(s, base, True):
        if 'items' in t: return t['items'], b
    return None, base

findings = []
def compare(tmpl, s, base, path, partial=False):
    """member coverage of a template against a schema; partial: a fragment, so top-level requirements are not checked"""
    if isinstance(tmpl, dict):
        if not tmpl or path.endswith('.credential'): return   # {} = defined elsewhere; a credential follows its own data model
        P, R, _ = props(s, base)
        if not P and not R: return   # a free-form object (metadata, unmapped, narrowedTo, data)
        for k, v in tmpl.items():
            if k not in P: findings.append(f'{path}.{k}: shown in the example, not defined by the schema'); continue
            compare(v, P[k][0][0], P[k][0][1], f'{path}.{k}')
        for k in (set() if partial else R - set(tmpl)):
            findings.append(f'{path}.{k}: required by the schema, not shown in the example')
    elif isinstance(tmpl, list):
        it, b = items_schema(s, base)
        if it is not None:
            for v in tmpl: compare(v, it, b, path + '[]')
    elif isinstance(tmpl, str) and ' | ' in tmpl and not PH.fullmatch(tmpl.strip()):
        _, _, E = props(s, base)
        alts = [a.strip().strip('{}') for a in tmpl.strip('{}').split(' | ')]
        if E is not None:
            for a in alts:
                if a not in [str(e) for e in E] and not a.startswith(('URI', 'ISO', 'date-time', 'null')) and a != 'null':
                    findings.append(f'{path}: "{a}" is not a value the schema allows {E}')

def validate(name, inst, label):
    errs = sorted(validator(name).iter_errors(inst), key=lambda e: list(e.path))
    check(not errs, f'{label} validates against {name} ' + ('; '.join(f'{"/".join(map(str, e.path))}: {e.message[:110]}' for e in errs[:4])))

def template(name, inst, label, fragment=''):
    n0 = len(findings); compare(inst, {'$ref': sid(name) + fragment}, BASE, label)
    new = findings[n0:]
    check(not new, f'{label} (template) matches {name} members' + ('' if not new else f': {len(new)} finding(s)'))

def ex(sec, k=0): return EX[sec][k]

template('entry', ex('4.2'), '4.2 entry')
template('grant', ex('6.1.5'), '6.1.5 grant')
validate('common', {}, 'common')  # trivially
Draft202012Validator({'$ref': sid('common') + '#/$defs/accessDetail'}, registry=registry, format_checker=FormatChecker())
errs = list(Draft202012Validator({'$ref': sid('common') + '#/$defs/accessDetail'}, registry=registry, format_checker=FormatChecker()).iter_errors(ex('6.1.5.1')))
check(not errs, '6.1.5.1 narrowed detail validates against common#accessDetail ' + '; '.join(e.message[:100] for e in errs))
template('standing-rule', ex('6.3'), '6.3 standing rule')
template('disclosure', ex('7.4'), '7.4 disclosure')
# 8.2 shows the stored event, not the scoped read/export projection in 17.7.
template('audit-event', ex('8.2'), '8.2 audit event', '#/$defs/storedEvent' if D4 else '')
validate('operations/query-request', ex('9.4.1', 0), '9.4.1 query request')
(template if is_template(ex('9.4.1', 1)) else validate)('operations/query-result', ex('9.4.1', 1), '9.4.1 query result')
(template if is_template(ex('9.4.2')) else validate)('operations/get-entry-result', ex('9.4.2'), '9.4.2 get entry result')
validate('disclosure', ex('9.4.2')['entry'], '9.4.2 disclosed entry')
validate('operations/revise-request', ex('9.4.4'), '9.4.4 revise request')
if D4:
    validate('operations/withdraw-result', ex('9.4.5', 1), '9.4.5 withdraw result')
    validate('operations/hard-delete-result', ex('9.4.5', -1), '9.4.5 hard-delete result')
else:
    (template if is_template(ex('9.4.5', -1)) else validate)('operations/withdraw-result', ex('9.4.5', -1), '9.4.5 withdraw result')
imp = ex('9.4.11', 0)
(template if imp.get('export') == {} else validate)('operations/import-request', imp, '9.4.11 import request')
(template if is_template(ex('9.4.11', 1)) else validate)('operations/import-result', ex('9.4.11', 1), '9.4.11 import result')
validate('error', ex('10.4')['structuredContent'], '10.4 MCP error')
for sec, label in [('11.4', '11.4 General Context entry'), ('14.4', '14.4 VC Evidence entry'), ('22.2', '22.2 education entry')]:
    e = ex(sec)
    (validate if not is_template(e) else template)('entry', e, label)
template('delegation', ex('17.2'), '17.2 delegation')
def fragment(name, sec, label):
    n0 = len(findings); compare(ex(sec + 'f'), {'$ref': sid(name)}, BASE, label, partial=True)
    check(len(findings) == n0, f'{label} (fragment) matches {name} members')
for name, sec, label in [('entry', '4.2', '4.2 record'), ('entry', '4.2.2', '4.2.2 evidence'), ('operations/query-result', '7.5', '7.5 minimization'),
                         ('entry', '11.2', '11.2 content'), ('entry', '14.2', '14.2 content'), ('grant', '17.4', '17.4 authorizingPrincipal')]:
    fragment(name, sec, label)
n0 = len(findings); compare(ex('4.3f')['conversion'], {'$ref': sid('entry') + '#/properties/record/properties/conversion'}, BASE, '4.3 conversion')
check(len(findings) == n0, '4.3 conversion (fragment) matches entry.record.conversion members')
# Draft 3 additions, where the source has them
if sid('export') in schemas:
    template('export', ex('5.4.1'), '5.4.1 export')
    n0 = len(findings); compare(ex('4.2.5f')['basis'], {'$ref': sid('common') + '#/$defs/basis'}, BASE, '4.2.5 basis')
    compare(ex('7.4.1f')['provenance'], {'$ref': sid('disclosure') + '#/properties/provenance'}, BASE, '7.4.1 provenance')
    check(len(findings) == n0, '4.2.5 basis and 7.4.1 provenance (fragments) match their schemas')
if '6.4' in EX and sid('directive') in schemas:
    template('directive', ex('6.4'), '6.4 directive')
if '4.7.4f' in EX:
    n0 = len(findings); compare(ex('4.7.4f')['proposal'], {'$ref': sid('entry') + '#/properties/record/properties/relationships/items/properties/proposal'}, BASE, '4.7.4 proposal')
    check(len(findings) == n0, '4.7.4 proposal (fragment) matches its schema')
template('discovery', ex('19.2'), '19.2 discovery')
if '9.4.16' in EX and sid('operations/report-sharing-request') in schemas:
    (template if is_template(ex('9.4.16')) else validate)('operations/report-sharing-request', ex('9.4.16'), '9.4.16 report onward sharing request')

# cross-member rules (14.2)
for sec in ('11.4', '14.4', '22.2'):
    e = ex(sec)
    if e['content'].get('profile', '').endswith('vc-evidence/2.0'):
        it = e['evidence'][e['content']['evidence']]
        cs = it['credential']['credentialSubject']; cs = cs[0] if isinstance(cs, list) else cs
        check(it['role'] == 'content' and cs.get('id') == e['subject']['id'], f'{sec}: content.evidence names the content item; credentialSubject.id = subject.id')

# MCP tools (10.3)
for sec in ('10.3.1', '10.3.2', '10.3.3', '10.3.4', '10.3.5') + (('10.3.6',) if '10.3.6' in EX else ()):
    t = ex(sec)
    try: Draft202012Validator.check_schema(t['inputSchema']); ok = True
    except Exception as e: ok = False
    check(ok, f'{sec} {t["name"]}: inputSchema is valid JSON Schema 2020-12')

# Draft 4 completion is an exact, content-free result, never an ordinary read.
# These are artifact checks, not evidence that a provider committed or authorized
# an operation. The request/release cases in 5.6 and 9.6 need runtime tests.
if D4:
    # A selected mutation purpose is request metadata, separate from future-use
    # restrictions. Grant authorization and audit production remain runtime rules.
    purpose = 'https://purposes.example/trip-planning'
    for sec, request in [('10.3.1', {'query': 'Travel preferences', 'purpose': purpose}),
                         ('10.3.2', {'ref': 'r_review', 'purpose': purpose})]:
        v = Draft202012Validator(ex(sec)['inputSchema'], format_checker=FormatChecker())
        check(v.is_valid(request), sec + ' accepts an absolute purpose URI')
        for invalid in ('', 'relative-purpose', 'https://purposes.example/not a code'):
            check(not v.is_valid({**request, 'purpose': invalid}),
                  sec + ' rejects invalid purpose: ' + repr(invalid))
    http_source = open(os.path.join(SRC, 's9.md'), encoding='utf-8').read()
    withdrawal_rows = [list(map(lambda cell: cell.strip().strip('`'), line.strip('|').split('|')))
                       for line in http_source.splitlines() if line.startswith('| Withdraw (5.2.5) |')]
    check(len(withdrawal_rows) == 1 and withdrawal_rows[0][2:] == ['POST', '/v2/entries/{entryId}/withdrawal'],
          '9.2 maps soft withdrawal to its POST endpoint')
    withdrawal_section = http_source.split('### 9.4.5 Withdraw and Hard Delete', 1)[1].split('### 9.4.6 Grants', 1)[0]
    check(bool(re.search(r'^    POST /v2/entries/[^/?\s]+/withdrawal HTTP/1\.1$', withdrawal_section, re.M)),
          '9.4.5 soft-withdrawal request example uses the POST mapping')
    create = {
        'schema': 'https://hcp.example/spec/entry/2.0-draft-4',
        'subject': {'id': 'urn:uuid:9a4b6c8d-2e1f-4a61-8b57-97ad11cc843f'},
        'content': {'profile': 'https://hcp.example/spec/profiles/general-context/2.0',
                    'value': 'I prefer an aisle seat.'},
        'classification': {'categories': ['general_preferences']},
        'assertion': {'declarationType': 'person-declared'}, 'narrowPurposes': [],
        'record': {'provenance': {'source': 'person-input'}}, 'purpose': purpose}
    core_requests = {
        'create': create,
        'revise': {'ref': 'r_review', 'expectedVersion': 1, 'content': create['content'],
                   'reason': 'Correct the preference.', 'purpose': purpose},
        'withdraw': {'ref': 'r_review', 'reason': 'Remove the preference.', 'purpose': purpose}}
    tool_requests = {
        'create': {'categories': ['general_preferences'], 'content': 'I prefer an aisle seat.',
                   'declarationType': 'person-declared', 'sourceContext': 'person-input',
                   'narrowPurposes': [], 'purpose': purpose},
        'revise': {**core_requests['revise'], 'content': 'I prefer a window seat.'},
        'withdraw': core_requests['withdraw']}
    for operation, sec in [('create', '10.3.3'), ('revise', '10.3.4'), ('withdraw', '10.3.5')]:
        for binding, request, v in [
                ('Core', core_requests[operation], validator('operations/' + operation + '-request')),
                ('MCP', tool_requests[operation], Draft202012Validator(ex(sec)['inputSchema'], format_checker=FormatChecker()))]:
            check(v.is_valid(request), binding + ' ' + operation + ' accepts an explicit purpose')
            for invalid in (None, '', 'relative-purpose', [purpose]):
                check(not v.is_valid({**request, 'purpose': invalid}),
                      binding + ' ' + operation + ' rejects invalid purpose: ' + repr(invalid))
            check(not v.is_valid({k: val for k, val in request.items() if k != 'purpose'}),
                  binding + ' ' + operation + ' requires an explicit purpose')
    for sec, operation in [('9.4.3', 'create'), ('9.4.5', 'withdraw')]:
        expected = 3 if sec == '9.4.5' else 2   # 9.4.5 also shows hard deletion (#60)
        check(len(EX.get(sec, [])) == expected, sec + ' publishes concrete request and result examples')
        if len(EX.get(sec, [])) == expected:
            validate('operations/' + operation + '-request', ex(sec), sec + ' explicit-purpose request')

    name = 'operations/completion-result'
    check(sid(name) in schemas, 'Draft 4 publishes the completion-only result schema')
    if sid(name) in schemas:
        minimal = {'outcome': 'committed', 'representation': 'not-included'}
        validate(name, ex('5.6'), '5.6 exact completion-only example')
        check(ex('5.6') == minimal, '5.6 example is exactly the fixed completion fact')
        for operation in ('create', 'revise', 'withdraw', 'import'):
            validate('operations/' + operation + '-result', minimal,
                     operation + ' result schema admits the fixed completion shape')
        for changed in ({}, {'outcome': 'committed'},
                        {**minimal, 'representation': 'included'},
                        *({**minimal, key: 'withheld'} for key in
                          ('id', 'ref', 'version', 'timestamp', 'content', 'detail'))):
            check(not validator(name).is_valid(changed),
                  'completion-only rejects missing, changed or additional members: ' + repr(changed))
        ordinary = {**ex('11.4'), **minimal}
        validate('entry', ordinary, 'ordinary stored entry preserves similarly named extensions')
        for operation in ('create', 'revise'):
            validate('operations/' + operation + '-result', ordinary,
                     operation + ' accepts an ordinary Management Client entry with extensions')
            validate('operations/' + operation + '-result', {**ex('9.4.2')['entry'], **minimal},
                     operation + ' accepts an ordinary Context Client disclosure with extensions')
            check(not validator('operations/' + operation + '-result').is_valid({**minimal, 'ref': 'r_hidden'}),
                  operation + ' rejects completion with an added reference')
        check(not validator(name).is_valid(ordinary),
              'ordinary result with marker extensions is never completion-only')
        check(not validator('operations/query-result').is_valid(minimal) and
              not validator('operations/get-entry-result').is_valid(minimal),
              'query and get do not admit completion-only results')
        check(not validator('operations/query-result').is_valid({**ex('9.4.1', 1), 'entries': [minimal]}) and
              not validator('operations/get-entry-result').is_valid({**ex('9.4.2'), 'entry': minimal}),
              'read entry unions do not admit completion in place of an entry')
        validate('operations/hard-delete-result', {
            'entryId': 'urn:uuid:7d1e4b2a-0c9f-4a61-8e3d-5b6a7c8d9e0f',
            'hardDeleted': True, 'timestamp': '2026-10-27T15:40:00Z'},
            'ordinary hard-delete result matches its schema')
        check(not validator('operations/hard-delete-result').is_valid(minimal),
              'hard deletion has no completion-only result')
        validate('operations/import-result', {'outcomes': [], 'dryRun': True},
                 'ordinary empty dry-run import remains valid')
        check(not validator(name).is_valid({**minimal, 'dryRun': True}),
              'a dry-run member cannot be smuggled into completion-only')
        wire = ex('9.4.3', -1)
        check(wire == minimal, '9.4.3 HTTP completion body contains no resource data')
        http_section = open(os.path.join(SRC, 's9.md'), encoding='utf-8').read().split('### 9.4.3 Create', 1)[1].split('### 9.4.4 Revise', 1)[0]
        header_match = re.search(r'    HTTP/1\.1 200 OK\n((?:    [^\n]+\n)+)\n', http_section)
        headers = dict(line.strip().split(': ', 1) for line in header_match[1].splitlines()) if header_match else {}
        check(headers == {'Content-Type': 'application/ld+json', 'HCP-Version': '2.0-draft-4'},
              '9.4.3 completion uses HTTP 200 with version/media headers and no resource headers')
        envelope = ex('10.3')
        check(envelope.get('jsonrpc') == '2.0' and envelope.get('id') == 7 and
              set(envelope) == {'jsonrpc', 'id', 'result'},
              '10.3 completion example is a complete JSON-RPC success response')
        tool = envelope.get('result', {})
        content = tool.get('content', [])
        try:
            text_copy = json.loads(content[0]['text']) if len(content) == 1 and content[0].get('type') == 'text' else None
        except (KeyError, ValueError, TypeError):
            text_copy = None
        check(tool.get('isError') is False and tool.get('structuredContent') == minimal and
              text_copy == minimal,
              '10.3 completion success has matching structured and JSON text content')

    temporary = {'type': 'https://hcp.example/problems/idempotency-unresolved',
                 'title': 'Idempotency outcome unresolved', 'status': 503,
                 'detail': 'Retry the same request and key after the indicated delay.'}
    validate('problem', temporary, 'HTTP-only unresolved outcome')
    problem_rows = [list(map(lambda cell: cell.strip().strip('`'), line.strip('|').split('|')))
                        for line in http_source.split('## 9.7 ', 1)[1].split('## 9.8 ', 1)[0].splitlines()
                        if line.startswith('|') and '`idempotency-unresolved`' in line]
    check(len(problem_rows) == 1 and problem_rows[0][1:] == ['503', 'idempotency-unresolved'],
          '9.7 HTTP-only problem row agrees with the checked temporary response')
    for code in ('idempotency-unresolved', temporary['type']):
        check(not validator('error').is_valid({'type': code, 'detail': 'Retry later.'}),
              'HTTP-only unresolved outcome is not a Core/MCP error: ' + code)
    check(not validator('problem').is_valid({**temporary, 'status': 409}),
          'idempotency-unresolved requires HTTP 503, not mismatch status 409')
    export_failure = {'type': 'about:blank', 'title': 'Internal Server Error', 'status': 500,
                      'detail': 'The requested export cannot preserve retained restrictions.'}
    validate('problem', export_failure, 'unrepresentable export fails without an export document')
    check(not validator('problem').is_valid({**export_failure, 'status': 403}),
          'export server failure is not an authorization-denial response')
    check(not validator('problem').is_valid({**temporary, 'status': 500}),
          'export failure does not change keyed-recovery status semantics')
    check(not validator('problem').is_valid({**temporary,
              'type': 'https://hcp.example/problems/scope-denied', 'status': 500}),
          'a named Core problem cannot use the generic export-failure status')
    check(not validator('error').is_valid({'type': 'about:blank', 'detail': export_failure['detail']}),
          'export server failure adds no Core/MCP error code')
    validate('problem', ex('9.4.8'), '9.4.8 published export-failure body')
    check(ex('9.4.8') == export_failure,
          '9.4.8 failure example reports no replacement policy or export document')
    for key in ('type', 'title', 'status', 'detail'):
        check(not validator('problem').is_valid({k: v for k, v in temporary.items() if k != key}),
              'temporary problem requires ' + key)
    unresolved_examples = EX.get('9.6', [])
    check(len(unresolved_examples) == 1, '9.6 publishes one concrete temporary HTTP example')
    if unresolved_examples:
        validate('problem', unresolved_examples[0], '9.6 temporary HTTP body')
        check(unresolved_examples[0] == temporary,
              '9.6 example identifies temporary uncertainty without outcome or resource data')
    section = open(os.path.join(SRC, 's9.md'), encoding='utf-8').read().split('## 9.6 Idempotency', 1)[1].split('## 9.7 Errors', 1)[0]
    header_match = re.search(r'    HTTP/1\.1 503 Service Unavailable\n((?:    [^\n]+\n)+)\n', section)
    headers = dict(line.strip().split(': ', 1) for line in header_match[1].splitlines()) if header_match else {}
    check(headers == {'Content-Type': 'application/problem+json', 'HCP-Version': '2.0-draft-4', 'Retry-After': '1'},
          '9.6 temporary HTTP example carries Retry-After and no resource-specific headers')

# #38 artifact checks. Authorization, token freshness, ordering and durable
# completion remain provider-runtime obligations, not JSON Schema claims.
if D4:
    care = 'https://purposes.example/care'
    research = 'https://purposes.example/research'
    sample = copy.deepcopy(ex('11.4'))
    sample['usePolicy'] = {'rules': {'principal': {'permittedPurposes': [care]}}}
    validate('entry', sample, 'stored principal policy uses the new representation')
    for status in ('deprecated', 'suspended', 'expired', 'revoked', 'deleted'):
        marked = copy.deepcopy(sample)
        marked['record'].update(status=status, deprecated=True)
        validate('entry', marked, 'deprecation survives visible lifecycle state ' + status)
    for status, marker in (('active', True), ('conflicted', True),
                           ('suspended', False), ('suspended', None)):
        marked = copy.deepcopy(sample)
        marked['record'].update(status=status, deprecated=marker)
        check(not validator('entry').is_valid(marked),
              'invalid deprecation representation is rejected: ' + repr((status, marker)))
    historical_event = {
        'eventId': 'urn:uuid:11111111-1111-4111-8111-111111111111',
        'eventType': 'context.restricted', 'timestamp': '2026-11-01T12:00:00Z',
        'participants': {'initiator': {'role': 'management-client', 'id': 'manager'},
                         'provider': {'id': 'provider'}},
        'data': {'from': None, 'to': [care]}}
    validate('audit-event', historical_event, 'retained pre-amendment restriction event remains readable')
    stored_validator = validator('audit-event', '#/$defs/storedEvent')
    check(stored_validator.is_valid(historical_event), 'complete historical event validates as a stored record')
    check(not stored_validator.is_valid({k: v for k, v in historical_event.items() if k != 'eventId'}),
          'stored audit records require eventId even when other recorded fields are complete')
    delegate_summary = {k: historical_event[k] for k in ('eventType', 'timestamp')}
    delegate_summary['participants'] = {'initiator': historical_event['participants']['initiator']}
    validate('audit-event', delegate_summary, 'authorized delegate summary excludes stored entry details')
    summary_with_operator = copy.deepcopy(delegate_summary)
    summary_with_operator['participants']['clientOperator'] = {'id': 'operator'}
    validate('audit-event', summary_with_operator, 'delegate summary permits the bounded client operator identity')
    for participant in ('initiator', 'clientOperator'):
        for field, value in (('entryId', sample['id']), ('retrievalId', sample['id']),
                             ('purposeDescription', 'withheld peer details')):
            leaking_summary = copy.deepcopy(summary_with_operator)
            leaking_summary['participants'][participant][field] = value
            check(not validator('audit-event').is_valid(leaking_summary),
                  'delegate summary rejects nested ' + participant + '.' + field)
    stored_extension = copy.deepcopy(historical_event)
    stored_extension['participants']['initiator']['extension'] = 'retained historical field'
    validate('audit-event', stored_extension, 'stored event identity extensions remain preserved')
    withheld_summary_fields = {
        'eventId': historical_event['eventId'], 'entryId': sample['id'], 'relatedEntryId': sample['id'],
        'disclosed': [{'entryId': sample['id'], 'version': 1, 'useUntil': '2026-11-02T12:00:00Z'}],
        'purposeDescription': 'withheld conflict details', 'data': historical_event['data']}
    summary_validator = validator('audit-event', '#/$defs/delegateSummary')
    for field, value in withheld_summary_fields.items():
        check(not summary_validator.is_valid({**delegate_summary, field: value}),
              'delegate summary cannot carry withheld field ' + field)
    for participant in ('provider', 'requestingParty', 'authorizingPrincipal', 'model'):
        detailed = copy.deepcopy(delegate_summary)
        detailed['participants'][participant] = {'id': 'withheld-party'}
        check(not summary_validator.is_valid(detailed), 'delegate summary excludes participant ' + participant)
    former_summary = {'eventType': 'grant.expired', 'timestamp': historical_event['timestamp'],
                      'client': {'id': 'grant-client', 'operator': {'id': 'grant-operator'}},
                      'categories': ['education'], 'purpose': None}
    validate('audit-event', former_summary, 'former-delegate summary identifies the grant client independently of initiator')
    validate('audit-event', {k: v for k, v in former_summary.items() if k != 'client'},
             'retained older summary does not invent an unavailable grant binding')
    for label, summary in [('active', delegate_summary), ('former', former_summary),
                           ('legacy former', {k: v for k, v in former_summary.items() if k != 'client'})]:
        check(not stored_validator.is_valid(summary), label + ' delegate summary is not a stored audit record')
    # These fixed public vocabularies are privacy boundaries, not extensible
    # stored-event objects. Adding a property requires a deliberate contract change.
    audit_defs = schemas[sid('audit-event')]['$defs']
    for name, expected, nested in [
            ('delegateSummary', {'eventType', 'timestamp', 'participants', 'categories', 'purpose'},
             [(('participants',), {'initiator', 'clientOperator'}),
              (('participants', 'initiator'), {'role', 'id'}),
              (('participants', 'clientOperator'), {'id'})]),
            ('formerDelegateSummary', {'eventType', 'timestamp', 'client', 'categories', 'purpose'},
             [(('client',), {'id', 'operator'}), (('client', 'operator'), {'id'})])]:
        definition = audit_defs.get(name, {})
        check(set(definition.get('properties', {})) == expected and definition.get('additionalProperties') is False,
              name + ' has exactly its closed public field set')
        for path, fields in nested:
            child = definition
            for member in path:
                child = child.get('properties', {}).get(member, {})
            check(set(child.get('properties', {})) == fields and child.get('additionalProperties') is False,
                  name + '.' + '.'.join(path) + ' has exactly its closed identity field set')
    former_definition = schemas[sid('audit-event')].get('$defs', {}).get('formerDelegateSummary')
    check(former_definition is not None, 'audit schema includes the former-delegate summary alternative')
    if former_definition is not None:
        former_validator = validator('audit-event', '#/$defs/formerDelegateSummary')
        for field, value in {**withheld_summary_fields, 'participants': summary_with_operator['participants']}.items():
            check(not former_validator.is_valid({**former_summary, field: value}),
                  'former-delegate summary cannot carry withheld field ' + field)
        for path in (('client',), ('client', 'operator')):
            detailed = copy.deepcopy(former_summary)
            target = detailed
            for part in path: target = target[part]
            target['entryId'] = sample['id']
            check(not former_validator.is_valid(detailed), 'former-delegate identity rejects nested details: ' + '.'.join(path))
    for extra, allowed in (({'version': 1, 'rule': 'principal'}, True),
                           ({'version': 1}, False), ({'rule': 'principal'}, False)):
        event = {**historical_event, 'data': {**historical_event['data'], **extra}}
        check(validator('audit-event').is_valid(event) == allowed,
              'versioned audit data has both version and rule: ' + repr(extra))
    for policy in ({'rules': {}}, {'rules': {'principal': {'permittedPurposes': []}}}):
        validate('entry', {**sample, 'usePolicy': policy}, 'absent and empty rules are representable')
    for bad_policy in ({'rules': {'other': {'permittedPurposes': [care]}}},
                       {'rules': {}, 'controller': 'caller-chosen'},
                       {'rules': {'principal': {'permittedPurposes': [care], 'controller': 'caller-chosen'}}},
                       {'rules': {'principal': {'permittedPurposes': [care, care]}}}):
        check(not validator('entry').is_valid({**sample, 'usePolicy': bad_policy}),
              'unknown policy semantics and duplicate purpose codes are rejected: ' + repr(bad_policy))
    check(not validator('entry').is_valid({**sample, 'usePolicy': {
        'rules': {'issuer': {'permittedPurposes': [care]}}}}), 'nonissuer stored version cannot carry an issuer rule')
    disclosure = copy.deepcopy(ex('9.4.2')['entry'])
    for purposes in (None, [care]):
        if purposes is None:
            disclosure['classification'].pop('permittedPurposes', None)
        else:
            disclosure['classification']['permittedPurposes'] = purposes
        validate('disclosure', disclosure, 'disclosure permits an absent or nonempty effective-purpose set')
    disclosure['classification']['permittedPurposes'] = []
    check(not validator('disclosure').is_valid(disclosure),
          'a disclosure cannot carry an empty effective-purpose set')
    for operation, request in core_requests.items():
        v = validator('operations/' + operation + '-request')
        for marker in (True, False, None):
            supplied = copy.deepcopy(request)
            supplied.setdefault('record', {})['deprecated'] = marker
            check(not v.is_valid(supplied),
                  operation + ' rejects caller-controlled deprecation ' + repr(marker))
        check(not v.is_valid({**request, 'permittedPurposes': [care]}), operation + ' rejects retired top-level alias')
        for field in ('assertion', 'classification'):
            for value in (None, [], [care]):
                legacy = copy.deepcopy(request)
                legacy.setdefault(field, {})['permittedPurposes'] = value
                check(not v.is_valid(legacy), operation + ' rejects retired ' + field + ' purpose field ' + repr(value))
        check(not v.is_valid({**request, 'usePolicy': sample['usePolicy']}),
              operation + ' rejects direct replacement of enclosing policy')
        if operation == 'withdraw':
            for field in ('narrowPurposes', 'issuerPurposes'):
                check(not v.is_valid({**request, field: []}), 'withdraw rejects ' + field)
            continue
        declared = {**request, 'assertion': {'declarationType': 'person-declared'}, 'issuerPurposes': [care]}
        check(not v.is_valid(declared), operation + ' rejects issuer terms on a nonissuer declaration')
        attested = {**declared, 'assertion': {'declarationType': 'issuer-attested'}, 'narrowPurposes': [care]}
        validate('operations/' + operation + '-request', attested,
                 operation + ' represents attested terms and principal narrowing together (authority is runtime)')
    mcp_source = open(os.path.join(SRC, 's10.md'), encoding='utf-8').read()
    reserved_text = mcp_source.split('flattened input names are reserved: ', 1)[1].split('. A reserved name', 1)[0]
    reserved_names = set(re.findall(r'`([^`]+)`', reserved_text))
    # An independent contract inventory catches deletion from both prose and
    # descriptors, which a consistency comparison alone would miss.
    check(reserved_names == {
        'schema', 'subject', 'entryId', 'ref', 'expectedVersion', 'content', 'evidence',
        'assertion', 'classification', 'record', 'purpose', 'reason', 'narrowPurposes',
        'issuerPurposes', 'usePolicy', 'permittedPurposes', 'categories', 'dimension',
        'declarationType', 'confidence', 'validUntil', 'assertedBy', 'assertedAt',
        'sourceContext', 'basis', 'relationships', 'hardDelete', 'deprecated'},
        'MCP reserved input vocabulary retains the complete amended contract')
    for operation, sec in [('create', '10.3.3'), ('revise', '10.3.4'), ('withdraw', '10.3.5')]:
        v = Draft202012Validator(ex(sec)['inputSchema'], format_checker=FormatChecker())
        advertised = set(ex(sec)['inputSchema']['properties'])
        exclusions = ex(sec)['inputSchema']['not']['anyOf']
        check(all(set(item) == {'required'} and len(item['required']) == 1 for item in exclusions)
              and len(exclusions) == len(reserved_names - advertised)
              and {item['required'][0] for item in exclusions} == reserved_names - advertised,
              'MCP ' + operation + ' exclusions exactly match reserved minus advertised names')
        unsupported = {'permittedPurposes', 'usePolicy', 'issuerPurposes', 'assertion', 'classification'}
        if operation == 'withdraw': unsupported.add('narrowPurposes')
        check(not unsupported.intersection(ex(sec)['inputSchema']['properties']),
              'MCP ' + operation + ' advertises only supported policy arguments')
        check(v.is_valid({**tool_requests[operation], 'https://client.example/extension': 'opaque'}),
              'MCP ' + operation + ' exclusions do not reject unrelated extensions')
        for field, value in (('validUntil', '2027-01-01T00:00:00Z'), ('evidence', []),
                             ('record', {}), ('entryId', sample['id']), ('hardDelete', True)):
            for supplied in (value, None):
                check(not v.is_valid({**tool_requests[operation], field: supplied}),
                      'MCP ' + operation + ' rejects unsupported Core input ' + field + ' ' + repr(supplied))
        for marker in (True, False, None):
            for member in ({'deprecated': marker}, {'record': {'deprecated': marker}}):
                check(not v.is_valid({**tool_requests[operation], **member}),
                      'MCP ' + operation + ' rejects caller-controlled deprecation ' + repr(member))
        if operation != 'create':
            for field in ('categories', 'basis', 'relationships'):
                check(not v.is_valid({**tool_requests[operation], field: []}),
                      'MCP ' + operation + ' rejects unadvertised input ' + field)
        if operation != 'withdraw':
            # Purpose-code syntax must hold even when a consumer treats format
            # as annotation; this checks the advertised artifact, not a provider.
            syntax = Draft202012Validator(ex(sec)['inputSchema'])
            for purposes, allowed in (([], True), ([care, 'urn:purpose:review'], True),
                                      (['care'], False), (['https://purpose.example/a b'], False),
                                      ([care, care], False)):
                check(syntax.is_valid({**tool_requests[operation], 'narrowPurposes': purposes}) == allowed,
                      'MCP ' + operation + ' purpose syntax without format checking: ' + repr(purposes))
        for field in ('assertion', 'classification'):
            for value in ({}, None):
                check(not v.is_valid({**tool_requests[operation], field: value}),
                      'MCP ' + operation + ' rejects unsupported Core container ' + field + ' ' + repr(value))
        for value in (None, [], [care]):
            check(not v.is_valid({**tool_requests[operation], 'permittedPurposes': value}),
                  'MCP ' + operation + ' rejects cached legacy argument ' + repr(value))
            for field in ('assertion', 'classification'):
                check(not v.is_valid({**tool_requests[operation], field: {'permittedPurposes': value}}),
                      'MCP ' + operation + ' rejects retired ' + field + ' purpose field ' + repr(value))
        for field, value in (('usePolicy', sample['usePolicy']), ('issuerPurposes', [])):
            check(not v.is_valid({**tool_requests[operation], field: value}),
                  'MCP ' + operation + ' rejects unsupported policy input ' + field)
        if operation == 'withdraw':
            check(not v.is_valid({**tool_requests[operation], 'narrowPurposes': []}),
                  'MCP withdraw rejects policy narrowing')
    own_view = {'version': 2, 'latestVersion': 3, 'rule': {'permittedPurposes': [care]}, 'ruleToken': 'opaque-1'}
    for rule in (None, own_view['rule']):
        validate('policy-rule-view', {**own_view, 'rule': rule}, 'minimal rule view includes explicit absence')
    for field in ('content', 'principal', 'categories', 'history', 'ref', 'id'):
        check(not validator('policy-rule-view').is_valid({**own_view, field: {}}),
              'rule view excludes ' + field)
    for kind in ('issuer', 'principal'):
        target = {'ref': 'r_review'} if kind == 'issuer' else {
            'entryId': 'urn:uuid:7d1e4b2a-0c9f-4a61-8e3d-5b6a7c8d9e0f'}
        wrong_target = {'entryId': 'urn:uuid:7d1e4b2a-0c9f-4a61-8e3d-5b6a7c8d9e0f'} if kind == 'issuer' else {'ref': 'r_review'}
        read = {'purpose': care} if kind == 'issuer' else {}
        rv = validator('operations/' + kind + '-policy-read-request')
        for version in ({}, {'version': 2}):
            check(rv.is_valid({**read, **version}), kind + ' policy read accepts HTTP query subset')
            check(rv.is_valid({**read, **version, **target}), kind + ' policy read accepts Core target')
        check(not rv.is_valid({**read, **wrong_target}), kind + ' policy read rejects other target form')
        check(not rv.is_valid({**read, 'controller': 'caller-selected'}),
              kind + ' policy read rejects unrecognized request members')
        request = {'version': 2, 'rule': kind, 'expectedVersion': 3,
                   'expectedRuleToken': 'opaque-1', 'permittedPurposes': [care]}
        if kind == 'issuer': request['purpose'] = care
        v = validator('operations/' + kind + '-policy-update-request')
        check(v.is_valid(request), kind + ' direct update has complete guards')
        check(v.is_valid({**request, **target}), kind + ' direct update accepts Core target')
        check(not v.is_valid({**request, **wrong_target}), kind + ' direct update rejects other target form')
        check(not v.is_valid({**request, 'controller': 'caller-selected'}),
              kind + ' direct update rejects unrecognized request members')
        for field in request:
            check(not v.is_valid({k: val for k, val in request.items() if k != field}),
                  kind + ' direct update requires ' + field)
        check(not v.is_valid({**request, 'rule': 'principal' if kind == 'issuer' else 'issuer'}),
              kind + ' update cannot target the other controller')
        check(not v.is_valid({'expectedVersion': 3, 'permittedPurposes': [care]}),
              kind + ' rejects legacy management request shape')
    check(validator('operations/issuer-policy-update-result').is_valid(minimal),
          'issuer update admits fixed original-channel completion')
    for operation in ('issuer-policy-read', 'principal-policy-read', 'principal-policy-update'):
        check(not validator('operations/' + operation + '-result').is_valid(minimal),
              operation + ' has no completion-only entitlement')
    for field in ('ruleToken', 'version', 'ref'):
        check(not validator('operations/issuer-policy-update-result').is_valid({**minimal, field: 'hidden'}),
              'issuer completion excludes ' + field)
    exported = {'@context': ['https://hcp.example/contexts/v2'], 'type': 'ContextExport',
                'schema': 'https://hcp.example/spec/export/2.0', 'subject': sample['subject'],
                'exportedBy': 'https://provider.example', 'exportedAt': '2026-12-01T00:00:00Z',
                'options': {'excludeDeleted': False, 'includeVersions': True, 'includeAudit': False},
                'entries': [sample], 'versions': [sample], 'rules': []}
    validate('export', exported, 'export carries actual current and historical policy rules')
    masked_export = copy.deepcopy(exported)
    for entry in masked_export['entries'] + masked_export['versions']:
        entry['record'].update(status='suspended', deprecated=True)
    masked_export['audit'] = [historical_event]
    validate('export', masked_export, 'export carries masked deprecation and unmodified historical audit')
    validate('export', {**exported, 'audit': [delegate_summary]},
             'delegated export can carry the authorized restriction-event summary')
    validate('export', {**exported, 'audit': [former_summary]},
             'audit export schema can represent the authorized former-delegate summary')
    for targets, allowed in (([sample['id']], True), (['r_client_ref'], False),
                              ([sample['id'], sample['id']], False), ([], False)):
        event = {**historical_event, 'eventType': 'context.created',
                 'data': {'version': 1, 'usePolicy': sample['usePolicy'], 'supersedes': targets}}
        check(validator('audit-event').is_valid(event) == allowed,
              'replacement audit identifies distinct stable targets: ' + repr(targets))
    validate('operations/import-request', {'export': exported, 'dryRun': True}, 'supported export is valid import input')
    for location in ('entries', 'versions'):
        bad_export = copy.deepcopy(exported)
        bad_export[location][0]['classification']['permittedPurposes'] = [care]
        check(not validator('export').is_valid(bad_export), 'export excludes disclosure projection from ' + location)
        check(validator('operations/import-request').is_valid({'export': bad_export, 'dryRun': True}),
              'import envelope permits per-entry rejection; it does not validate ' + location)
    check(not validator('entry').is_valid({**sample, 'schema': 'https://hcp.example/spec/entry/2.0'}),
          'retired entry schema is rejected even without old purpose fields')
    check(not validator('operations/create-request').is_valid({**create, 'schema': 'https://hcp.example/spec/entry/2.0'}),
          'create requires the distinct amended entry schema')
    for name, heading, schema_name in [('s5.md', '### 5.2.9', 'policy-rule-view'),
                                        ('s9.md', '### 9.4.17', 'operations/issuer-policy-update-request')]:
        source = open(os.path.join(SRC, name), encoding='utf-8').read()
        section = source.split(heading, 1)[1].split('\n## ', 1)[0].split('\n### ', 1)[0]
        match = re.search(r'^    \{.*?(?=\n\n|\Z)', section, re.M | re.S)
        check(match is not None, heading + ' includes its JSON example')
        if match:
            try:
                example = json.loads('\n'.join(line[4:] for line in match[0].splitlines()))
                validate(schema_name, example, heading + ' published example')
            except ValueError as error:
                check(False, heading + ' malformed JSON: ' + str(error))
    requests = re.findall(r'^    (?:GET|POST|PUT|DELETE|PATCH) /v2/[^\n]* HTTP/1\.1\n((?:    [^\n]+\n)*)', http_source, re.M)
    check(bool(requests) and all('HCP-Version: 2.0-draft-4' in headers for headers in requests),
          'every shown client-to-provider HCP HTTP request selects the amended wire contract')
    responses = re.findall(r'^    HTTP/1\.1 [^\n]+\n((?:    [^\n]+\n)*)',
                           http_source.split('## 9.9 ', 1)[0], re.M)
    check(bool(responses) and all('HCP-Version: 2.0-draft-4' in headers for headers in responses),
          'every shown provider operation response carries the HCP version')
    notification = re.search(r'^    POST /hcp/events HTTP/1\.1\n((?:    [^\n]+\n)+)', http_source, re.M)
    check(notification is not None and 'HCP-Version:' not in notification[1],
          'provider-to-client SET push does not impose HCP request version negotiation')

    # Regeneration consistency alone cannot detect requirements inside removable
    # amendment notes. Exercise the publisher and check these binding clauses in
    # its actual output, including the normative registry used by implementers.
    import make_pages
    with tempfile.TemporaryDirectory(prefix='hcp-pages-check-') as output:
        make_pages.main(SRC, output, '2.0-draft-4')
        published = open(os.path.join(output, 'specification.md'), encoding='utf-8').read()
    for label, requirement in (
        ('wire contract', 'clients MUST select and check the version as specified in 9.3 and 10.2'),
        ('separate authority', 'who may write or correct an entry, who may restrict how it is used, and who may receive it are three different questions'),
        ('issuer lineage', 'A revision MUST NOT make a version `issuer-attested` unless the current version is already `issuer-attested` by the same established issuer.'),
        ('replacement atomicity', 'The replacement content, the restrictions it inherits, the authorized lifecycle changes to its targets (including retained deprecation) and the required audit MUST commit together.'),
        ('uniform replacement', 'requests a real replacement. There is no informational fallback.'),
        ('retained deprecation', 'The provider MUST emit `record.deprecated: true` whenever deprecation is masked'),
        ('explicit self-replacement', 'Self-replacement requires `supersedes` within an authorized create or revise'),
        ('replacement/conflict composition', '4.7.2 MUST NOT additionally quarantine either entry because of that pair.'),
        ('retained-data safety', 'MUST NOT discard retained data or silently widen its permitted uses.'),
        ('retained-rule control', "Conversion MUST follow this mapping, keeping each rule's kind and the version it belongs to."),
        ('issuer operation boundary', 'Both are context operations under a grant, and give no access to governance operations.'),
        ('principal operation boundary', 'Only management authority for the Authorizing Principal or an authorized delegate'),
        ('policy approval', 'It MUST be separately and affirmatively approved. An existing grant does not acquire it'),
        ('issuer HTTP address', '`{entryId}` MUST be a ref under the acting grant'),
        ('MCP compatibility', "it MUST verify that the provider's discovery document gives `hcp_version` as `2.0-draft-4`"),
        ('policy extension rejection', 'an unknown member of `usePolicy`, and a retired purpose field on a write, MUST be rejected')):
        check(requirement in published, label + ' requirement survives reading-page generation')
    registry_rows = {cells[0].strip(): cells[1].strip()
                     for line in published.split('## A.1 ', 1)[1].split('## A.2 ', 1)[0].splitlines()
                     if line.startswith('|') and len(cells := line.strip('|').split('|')) >= 2}
    check(re.findall(r'`([^`]+)`', registry_rows['Entry schemas']) ==
          [schemas[sid('entry')]['properties']['schema']['const']],
          'published entry-schema registry matches the generated entry contract')
    check(set(re.findall(r'`([^`]+)`', registry_rows['Grant actions'])) ==
          set(schemas[sid('common')]['$defs']['grantAction']['enum']),
          'published grant-action registry matches the generated action vocabulary')
    audit_section = published.split('## 8.1 ', 1)[1].split('## 8.2 ', 1)[0]
    events = set(re.findall(r'^\| `([^`]+)` \|', audit_section, re.M))
    inventory = schemas[sid('audit-event')]['$comment'].split('eventType values: ', 1)[1].split(' (8.1)', 1)[0]
    check(events == set(inventory.split(', ')), 'published audit-event inventory matches the schema inventory')

# Draft 4 F1 regressions (#8, #13, #16): schema limits the text already sets.
if D4:
    v = validator('discovery')
    d = {'hcp_version': '2.0-draft-4', 'provider': 'https://provider.example',
         'provider_operator': {'id': 'https://provider.example/operator', 'name': 'Provider'},
         'conformsTo': ['https://hcp.example/spec/core/2.0', 'https://hcp.example/spec/bindings/mcp/2.0',
                        'https://hcp.example/spec/profiles/vc-evidence/2.0', 'https://hcp.example/spec/profiles/general-context/2.0',
                        'https://hcp.example/spec/profiles/first-party-authorization/2.0'],
         'bindings': ['mcp'], 'mcp_endpoint': 'https://provider.example/mcp', 'jwks_uri': 'https://provider.example/jwks',
         'supported_categories': [{'id': 'general_preferences', 'name': 'General preferences', 'description': 'Preferences',
                                   'sensitivity': 'low', 'registry': '2'}],
         'category_registry': '2', 'accepts_entry_schemas': [schemas[sid('entry')]['properties']['schema']['const']],
         'minimization_method': 'semantic', 'audit_durability': {'default': 'synchronous'}, 'audit_integrity': 'append-only',
         'storage_encryption': 'server', 'vc_securing': {'issues': [], 'verifies': ['eddsa-rdfc-2022']},
         'credential_status_interval': 86400}
    discovery_ok = copy.deepcopy(d)   # kept as valid; the checks below change d
    check(v.is_valid(d), 'synthetic discovery fixture is valid (#8) ' + '; '.join(e.message[:80] for e in v.iter_errors(d)))
    d['audit_durability']['bounded'] = {'context.read': 10000}
    check(v.is_valid(d), 'discovery accepts a 10,000 ms read-audit window (#8)')
    d['audit_durability']['bounded'] = {'context.read': 10001}
    check(not v.is_valid(d), 'discovery rejects a 10,001 ms read-audit window (#8)')
    d['audit_durability'].pop('bounded')
    health = 'https://hcp.example/spec/profiles/health-context/2.0'
    d['conformsTo'] = [u for u in d['conformsTo'] if u != health]
    for seconds, ok in ((86400, True), (86401, False)):
        d['credential_status_interval'] = seconds
        check(v.is_valid(d) == ok, f'discovery {"accepts" if ok else "rejects"} a {seconds} s status interval without Health (#8)')
    d['conformsTo'].append(health)
    for seconds, ok in ((3600, True), (3601, False), (86400, False)):
        d['credential_status_interval'] = seconds
        check(v.is_valid(d) == ok, f'discovery {"accepts" if ok else "rejects"} a {seconds} s status interval under Health (#8)')
    v = validator('delegation')
    base = {'delegationId': 'urn:uuid:00000000-0000-4000-8000-000000000001', 'subject': {'id': 'subject-1'},
            'delegate': {'id': 'delegate-1', 'name': 'Example Delegate'}, 'relationship': 'caregiver',
            'basis': {'method': 'delegated', 'description': 'Appointed by the parent delegate',
                      'parent': 'urn:uuid:00000000-0000-4000-8000-000000000002',
                      'establishedBy': 'https://authorization.example', 'establishedAt': '2026-11-08T00:00:00Z'},
            'scope': {'categories': ['general_preferences'], 'actions': ['read']},
            'term': {'endsAt': '2026-11-09T00:00:00Z', 'atMajority': False}}
    for method, may, ok in (('delegated', True, False), ('delegated', False, True), ('delegated', None, True), ('appointed', True, True)):
        x = copy.deepcopy(base); x['basis']['method'] = method
        if method == 'appointed': del x['basis']['parent']
        if may is not None: x['mayDelegate'] = may
        check(v.is_valid(x) == ok, f'delegation {method}, mayDelegate={may}: {"accepted" if ok else "rejected"} (#13)')
    v = validator('operations/revise-request')
    revise = {'ref': 'r_related', 'expectedVersion': 1, 'purpose': 'https://purposes.example/trip-planning',
              'content': {'profile': 'https://hcp.example/spec/profiles/general-context/2.0', 'value': 'Prefers concise explanations'},
              'reason': 'Update the preference', 'record': {'relationships': [{'type': 'contradicts', 'target': 'r_other'}]}}
    for label, proposal, ok in (('scalar', 'invalid', False), ('incomplete', {'act': 'accept'}, False),
                                ('complete', {'act': 'accept', 'entry': 'r_other', 'rationale': 'Matches the current preference', 'weighed': ['recency']}, True)):
        x = copy.deepcopy(revise); x['record']['relationships'][0]['proposal'] = proposal
        check(v.is_valid(x) == ok, f'revise {"accepts" if ok else "rejects"} a {label} proposal (#16)')
    for label, basis, ok in (('scalar', 'invalid', False), ('scalar drawnFrom', {'drawnFrom': 42}, False), ('valid', {'drawnFrom': ['conversation']}, True)):
        x = copy.deepcopy(revise); x['assertion'] = {'basis': basis}
        check(v.is_valid(x) == ok, f'revise {"accepts" if ok else "rejects"} a {label} basis (#16)')

# Draft 4 batch 2 (#43, #59, #60, #61, #62): result shapes the text now names.
if D4:
    stamp = '2026-11-02T09:12:00Z'; entry_id = 'urn:uuid:7d1e4b2a-0c9f-4a61-8e3d-5b6a7c8d9e0f'
    v = validator('operations/hard-delete-result')
    check(not v.is_valid({'entryId': entry_id, 'hardDeleted': False, 'timestamp': stamp}), 'hard-delete result requires hardDeleted true (#60)')
    check(not v.is_valid({'entryId': entry_id, 'hardDeleted': True, 'timestamp': stamp, 'status': 'deleted'}), 'hard-delete result carries no status (#60)')
    v = validator('operations/withdraw-result')
    withdrawn = {'entryId': entry_id, 'status': 'deleted', 'timestamp': stamp}
    check(v.is_valid(withdrawn), 'withdraw result without hardDeleted is valid; absent means false (#60)')
    check(not v.is_valid({**withdrawn, 'hardDeleted': True}), 'withdraw result rejects hardDeleted true (#60)')
    v = validator('operations/read-own-grant-result')
    check(not v.is_valid({'grant': {}}), 'read-own-grant result requires directives (#60)')
    v = validator('delivered-directive')
    given = {'action': 'sign', 'effect': 'ask-first', 'text': 'Ask me before you sign anything.'}
    check(v.is_valid(given) and v.is_valid(dict(given, categories=['health_context'])), 'a client receives action, effect, text and categories of a directive (#134)')
    check(not any(v.is_valid(dict(given, **extra)) for extra in ({'directiveId': 'urn:uuid:5d0e7f2c-84b1-4963-ae3f-b91c6a2d7e08'}, {'setBy': 'context-subject'}, {'createdAt': '2026-12-22T12:00:00Z'}, {'operators': ['airline.example']})),
          'a client is not given a directive\'s identifier, setter, time or operators (#134)')
    v = validator('operations/query-request')
    query = {'query': 'Travel preferences', 'purpose': 'https://purposes.example/trip-planning'}
    check(v.is_valid(query) and not v.is_valid({**query, 'categories': []}), 'query omits categories, or names at least one (#62)')
    export_schema = schemas[sid('export')]
    check('options' in export_schema['required'] and 'options' not in schemas[sid('import-document')].get('required', []),
          'an export always carries options; import still accepts an export without them (#62)')
    v = validator('operations/audit-read-result')
    check(v.is_valid({'events': [], 'nextCursor': None}) and not v.is_valid({'events': [], 'nextCursor': ''}),
          'audit read result: events, and a non-empty or null nextCursor (#35, #61)')
    v = validator('operations/disclosure-summary-result')
    client = {'client': {'id': 'https://client.example', 'name': 'Example Travel', 'operator': {'id': 'https://operator.example', 'name': 'Example Travel Ltd'}},
              'grants': [{'grantId': 'urn:uuid:00000000-0000-4000-8000-0000000000a1', 'status': 'revoked', 'notification': 'pending'}],
              'categories': [], 'purposes': [], 'entries': 0, 'retrievals': 1,
              'firstAt': stamp, 'lastAt': stamp, 'usableUntil': None}
    check(v.is_valid({'clients': [client]}), 'disclosure summary: an empty query with a pending notice for its grant (#43)')
    bad = copy.deepcopy(client); del bad['grants'][0]['notification']
    check(not v.is_valid({'clients': [bad]}), 'disclosure summary: each grant carries its notice outcome (#43)')

# Draft 4 batch 3 (#19, #21, #24, #25, #26, #63): import outcomes and the subjects associated.
if D4:
    imp_req = copy.deepcopy(ex('9.4.11', 0))
    check(imp_req['export'] != {}, '9.4.11 shows a complete export, validated in full (#25)')
    v = validator('operations/import-request')
    committed = {**imp_req, 'dryRun': False}
    check(not v.is_valid(committed), 'a non-dry-run import names the subjects associated (#21)')
    check(v.is_valid({**committed, 'subjects': ['did:example:subject-a3f9']}), 'a non-dry-run import with subjects is valid (#21)')
    v = validator('operations/import-result')
    entry_id = 'urn:uuid:7f3a1b2c-4d5e-6f7a-8b9c-0d1e2f3a4b5c'
    for item, ok, label in (
            ({'id': entry_id, 'outcome': 'rejected', 'reason': 'held-different', 'heldVersion': 1, 'incomingVersion': 2}, True, 'held-different with both versions (#19)'),
            ({'id': entry_id, 'outcome': 'skipped', 'reason': 'held-newer', 'heldVersion': 3, 'incomingVersion': 2}, True, 'held-newer skipped (#19)'),
            ({'id': entry_id, 'outcome': 'skipped'}, False, 'a skipped outcome without a reason (#63)'),
            ({'id': entry_id, 'outcome': 'skipped', 'reason': 'held-different'}, False, 'a rejection reason on a skipped outcome (#63)'),
            ({'id': entry_id, 'outcome': 'rejected', 'reason': 'id held with different content'}, False, 'a free-text reason (#63)'),
            ({'id': entry_id, 'outcome': 'rejected', 'reason': 'credential-invalid', 'detail': 'status'}, True, 'credential-invalid with its check in detail (#63)'),
            ({'id': entry_id, 'outcome': 'imported', 'reason': 'duplicate'}, False, 'a reason on an imported outcome (#63)')):
        check(v.is_valid({'outcomes': [item], 'dryRun': True}) == ok, f'import result {"accepts" if ok else "rejects"} {label}')
    check(v.is_valid({'outcomes': [], 'notApplied': [{'kind': 'directive', 'id': 'd1', 'reason': 'category-mapped'}],
                      'subjects': ['did:example:subject-a3f9'], 'auditKept': False, 'dryRun': True}),
          'import result reports a directive not applied under categoryMap, the subjects and auditKept (#24, #21, #26)')

# Draft 4 batch 4 (#76, #77): governance attestations.
if D4:
    attestation = {'@context': ['https://www.w3.org/ns/credentials/v2'], 'id': 'urn:uuid:5f0c2b1a-9d8e-4c7b-a6f5-e4d3c2b1a0f9',
                   'type': ['VerifiableCredential', 'HCPGovernanceAttestation'], 'issuer': 'https://verifier.example',
                   'validFrom': '2026-12-01T00:00:00Z', 'validUntil': '2027-12-01T00:00:00Z',
                   'credentialSubject': {'id': 'https://operator.example', 'role': 'client-operator', 'scheme': 'https://scheme.example/duties',
                                         'verification': 'independently-verified', 'actsFor': 'context-subject'}}
    v = validator('governance-attestation')
    check(v.is_valid(attestation), 'governance attestation shape (#76)')
    for role, acts, ok in (('client-operator', 'requesting-party', True), ('client-operator', 'organization', False),
                           ('provider-operator', 'organization', True), ('provider-operator', 'requesting-party', False)):
        x = copy.deepcopy(attestation); x['credentialSubject'].update(role=role, actsFor=acts)
        check(v.is_valid(x) == ok, f'{role} acting for {acts}: {"accepted" if ok else "rejected"} (#76, #77)')
    v = validator('standing-rule')
    rule = {'ruleId': 'urn:uuid:3a1b2c3d-4e5f-4a6b-8c7d-9e0f1a2b3c4d', 'effect': 'deny',
            'governance': {'schemes': ['https://scheme.example/duties'], 'verification': 'independently-verified'},
            'categories': ['health_context'], 'setBy': 'context-subject', 'createdAt': '2026-12-22T12:00:00Z'}
    check(v.is_valid(rule), 'a standing rule may name only a governance requirement (#76)')
    check(not v.is_valid({**rule, 'governance': {'schemes': ['https://scheme.example/duties'], 'verification': 'self-declared'}}),
          'a standing rule requires independent verification or says nothing (#76)')
    record = {'id': attestation['id'], 'scheme': 'https://scheme.example/duties', 'verification': 'independently-verified', 'actsFor': 'context-subject'}
    v = validator('audit-event', '#/$defs/storedEvent')
    event = {'eventId': 'urn:uuid:11111111-1111-4111-8111-111111111112', 'eventType': 'context.read', 'timestamp': '2026-12-22T12:00:00Z',
             'participants': {'initiator': {'role': 'context-client', 'id': 'https://client.example'},
                              'clientOperator': {'id': 'https://operator.example', 'governance': [record]}, 'provider': {'id': 'https://provider.example'}}}
    check(v.is_valid(event), 'an audit event records the attestation in force (#76)')
    # #122: a Management Client's read has no useUntil; a Context Client's has one (8.2).
    item = {'entryId': 'urn:uuid:11111111-1111-4111-8111-111111111113', 'version': 1, 'categories': ['general_preferences']}
    dated = {**item, 'useUntil': '2026-12-22T13:00:00Z'}
    for role, disclosed, ok in (('management-client', item, True), ('management-client', dated, True), ('context-client', dated, True), ('context-client', item, False)):
        read = copy.deepcopy(event); read['participants']['initiator']['role'] = role; read['disclosed'] = [disclosed]
        check(v.is_valid(read) == ok, f'a {role} read {"with" if disclosed is dated else "without"} useUntil is {"accepted" if ok else "rejected"} (#122)')

# Draft 4 grants batch (#96, #69).
if D4:
    v = validator('grant')
    grant = {'grantId': 'urn:uuid:0a1b2c3d-4e5f-4a6b-8c7d-9e0f1a2b3c4d', 'subject': {'id': 'pseudonym-1'}, 'authorizingPrincipal': {'id': 'pseudonym-1'},
             'client': {'id': 'https://client.example', 'name': 'Example Assistant', 'operator': {'id': 'https://operator.example', 'name': 'Example Ltd'}},
             'access': [{'type': 'https://hcp.example/spec/authorization/context-access', 'actions': ['read'], 'categories': ['work_context'],
                         'purposes': [{'code': 'https://purposes.example/onboarding', 'description': 'Onboarding'}]}],
             'grantType': 'persistent', 'issuedAt': '2026-12-28T00:00:00Z', 'expiresAt': None, 'status': 'active'}
    check(v.is_valid(grant), 'a grant without maxEntries is valid; its ceiling is 20 (#96)')
    check(v.is_valid({**grant, 'maxEntries': 35}) and not v.is_valid({**grant, 'maxEntries': 0}), 'a grant may set a ceiling above 20, never below 1 (#96)')
    check(v.is_valid({**grant, 'expiresAt': '2027-01-27T00:00:00Z'}), 'a persistent grant may carry an end date (#69)')

# Draft 4 conflicts batch (#64).
if D4:
    keep, decline = ex('9.4.9', 1), ex('9.4.9', 2)
    validate('operations/keep-both-request', keep, '9.4.9 keep both request')
    validate('operations/decline-proposal-request', decline, '9.4.9 decline proposal request')
    v = validator('operations/keep-both-request')
    check(not v.is_valid({'entries': keep['entries'][:1]}), 'keep both names two entries (#64)')
    check(not v.is_valid({'entries': [{'entryId': x['entryId']} for x in keep['entries']]}), 'keep both requires expectedVersion for each entry (#64)')
    v = validator('operations/decline-proposal-request')
    check(not v.is_valid({'entries': decline['entries']}), 'a decline names the proposal it declines (#64)')
    # #54: a management read may name no purpose; the text requires one of a Context Client.
    check(validator('operations/query-request').is_valid({'query': 'conflicted entries'}) and validator('operations/get-entry-request').is_valid({'entryId': keep['entries'][0]['entryId']}),
          'a management read may omit purpose (#54)')

# Draft 4 (#56): the client's processors on the grant.
if D4:
    v = validator('grant')
    model_co = {'id': 'https://model.example', 'name': 'Model Co'}
    check(v.is_valid({**grant, 'client': {**grant['client'], 'processors': [model_co]}}), 'a grant may name the operators of the client\'s processors (#56)')
    check(not v.is_valid({**grant, 'client': {**grant['client'], 'processors': [{'id': 'https://model.example'}]}}), 'a processor operator is named so the person can recognize it (#56)')
    # #115: the operators of the provider's processors, in discovery (3.2.4).
    v = validator('discovery')
    d2 = copy.deepcopy(discovery_ok); d2['provider_operator']['processors'] = [model_co]
    ok = v.is_valid(d2); d2['provider_operator']['processors'] = [{'id': 'https://model.example'}]
    check(ok and not v.is_valid(d2), 'discovery names the operators of the provider\'s processors, each with a name (#115)')

# Draft 4 conformance and discovery batch (#70, #105, #106).
if D4:
    v = validator('discovery'); base_uri = 'https://hcp.example/spec/'
    HTTP_ID, MCP_ID = base_uri + 'bindings/http/2.0', base_uri + 'bindings/mcp/2.0'
    p_url = 'https://provider.example'
    http_members = {k: p_url + '/v2/' + k.split('_')[0] for k in ('entries_endpoint', 'grants_endpoint', 'audit_endpoint',
                    'export_endpoint', 'rules_endpoint', 'directives_endpoint')}
    http_members.update(pagination={'audit': 'cursor'}, problem_type_base='https://hcp.example/problems/')
    def disc(bindings, claims, **extra):
        d = copy.deepcopy(discovery_ok)
        d['bindings'] = bindings
        d['conformsTo'] = [u for u in d['conformsTo'] if '/bindings/' not in u] + claims
        if 'http' in bindings: d.update(http_members)
        d.update(extra)
        return d
    for bindings, claims, ok, label in (
            (['mcp'], [MCP_ID], True, 'MCP only'), (['http'], [HTTP_ID], True, 'HTTP only'),
            (['http', 'mcp'], [HTTP_ID, MCP_ID], True, 'both bindings'),
            (['mcp'], [], False, 'a missing MCP claim'), (['http', 'mcp'], [MCP_ID], False, 'a missing HTTP claim'),
            (['mcp'], [HTTP_ID, MCP_ID], False, 'an extra HTTP claim'), (['http'], [HTTP_ID, MCP_ID], False, 'an extra MCP claim'),
            (['mcp'], [HTTP_ID], False, 'the wrong claim')):
        check(v.is_valid(disc(bindings, claims)) == ok, f'discovery {"accepts" if ok else "rejects"} {label} (#105)')
    x = disc(['http'], [HTTP_ID]); del x['entries_endpoint']
    check(not v.is_valid(x), 'discovery over HTTP still requires its endpoints (#105)')
    dev = ex('19.5')
    dev = json.loads(json.dumps(dev).replace('{base-url}', p_url).replace('{operator-identifier}', p_url + '/operator').replace('{organization name}', 'Provider'))
    validate('discovery', dev, '19.5 provider in development (#70)')
    for label, change in (('claims Core', {'conformsTo': [base_uri + 'core/2.0']}), ('has another status', {'status': 'beta'}),
                          ('names an unknown operation', {'implements': ['search']}), ('names no operation', {'implements': []})):
        check(not v.is_valid({**dev, **change}), f'discovery rejects a provider in development that {label} (#70)')
    check(not v.is_valid({k: x for k, x in dev.items() if k != 'implements'}), 'a provider in development says what it implements (#70)')
    check(not v.is_valid({k: x for k, x in dev.items() if k not in ('status', 'implements')}), 'an empty conformsTo needs the development status (#70)')
    check(not v.is_valid({**discovery_ok, 'implements': ['query']}), 'implements appears only in development (#70)')
    s19 = open(os.path.join(SRC, 's19.md'), encoding='utf-8').read().split('## 19.5 ', 1)[1]
    names = {n for row in re.findall(r'^\| (?:Context|Governance) \([^|]*\| ([^|]*) \|', s19, re.M) for n in re.findall(r'`([^`]+)`', row)}
    check(names == set(schemas[sid('discovery')]['properties']['implements']['items']['enum']), 'operation names in 19.5 match the schema (#70)')

    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import check_grant
    v = validator('grant')
    def access(actions, categories):
        return [{**grant['access'][0], 'actions': actions, 'categories': categories}]
    temporary = {**grant, 'grantType': 'temporary', 'issuedAt': '2026-12-21T00:00:00Z', 'expiresAt': '2026-12-22T00:00:00Z',
                 'access': access(['read'], ['general_preferences']), 'scopes': ['hcp:general_preferences:read']}
    custom = 'https://clinic.example/categories/maternal-care'
    for label, change, ok in (
            ('at the 24-hour boundary', {}, True),
            ('one second over', {'expiresAt': '2026-12-22T00:00:01Z'}, False),
            ('at the boundary, across offsets', {'expiresAt': '2026-12-22T02:00:00+02:00'}, True),
            ('one second over, across offsets', {'expiresAt': '2026-12-21T19:00:01-05:00'}, False),
            ('with a scope for another category', {'scopes': ['hcp:health_context:read']}, False),
            ('with a scope for a stronger action', {'scopes': ['hcp:general_preferences:write']}, False),
            ('with fewer scopes than its access derives', {'access': access(['read', 'write'], ['general_preferences'])}, True),
            ('with a custom category only in access', {'access': access(['read'], ['general_preferences', custom])}, True),
            ('with a custom category in a scope', {'access': access(['read'], [custom]), 'scopes': [f'hcp:{custom}:read']}, False)):
        g = {**temporary, **change}
        check(v.is_valid(g), f'schema accepts a temporary grant {label} (#106)')
        check((check_grant.problems(g) == []) == ok, f'grant check {"accepts" if ok else "rejects"} a temporary grant {label} (#106)')
    check(check_grant.problems({**grant, 'expiresAt': '2027-01-27T00:00:00Z'}) == [], 'a persistent grant has no 24-hour limit (#106)')

# Draft 4 (#17): enveloped and ordinary credentials.
if D4:
    v = validator('common', '#/$defs/credential')
    v2 = 'https://www.w3.org/ns/credentials/v2'
    envelope = {'@context': v2, 'type': 'EnvelopedVerifiableCredential', 'id': 'data:application/vc+jwt,header.payload.signature'}
    ordinary = {'@context': [v2], 'type': ['VerifiableCredential'], 'issuer': 'https://issuer.example', 'credentialSubject': {'id': 'subject-1'}}
    outer = {'issuer': 'https://issuer.example', 'credentialSubject': {'id': 'subject-1'}}
    def without(x, k): return {a: b for a, b in x.items() if a != k}
    for label, x, ok in (
            ('an envelope', envelope, True), ('an envelope with list-valued type and context', {**envelope, '@context': [v2], 'type': ['EnvelopedVerifiableCredential']}, True),
            ('an envelope with no @context', without(envelope, '@context'), False), ('an envelope with another @context', {**envelope, '@context': 'https://other.example'}, False),
            ('an envelope with no id', without(envelope, 'id'), False), ('an envelope whose id is not a data URL', {**envelope, 'id': 'https://issuer.example/vc/1'}, False),
            ('an envelope with no id but outer issuer and subject', {**without(envelope, 'id'), **outer}, False),
            ('an envelope listed among other types, with no id', {**ordinary, 'type': ['VerifiableCredential', 'EnvelopedVerifiableCredential']}, False),
            ('an ordinary credential', ordinary, True), ('an ordinary credential with no issuer', without(ordinary, 'issuer'), False),
            ('an ordinary credential with no subject', without(ordinary, 'credentialSubject'), False)):
        check(v.is_valid(x) == ok, f'credential schema {"accepts" if ok else "rejects"} {label} (#17)')
    check(validator('common', '#/$defs/evidenceItem').is_valid({'role': 'content', 'type': 'verifiable-credential', 'credential': envelope}), 'an evidence item may hold an envelope (#17)')
    d = copy.deepcopy(discovery_ok); d['provider_operator']['governance'] = [envelope, attestation | {'credentialSubject': {**attestation['credentialSubject'], 'role': 'provider-operator'}}]
    ok = validator('discovery').is_valid(d); d['provider_operator']['governance'] = [without(envelope, 'id')]
    check(ok and not validator('discovery').is_valid(d), 'discovery may publish a governance attestation in either form (#17)')

# Every recognized JSON example parses, whether or not a check above uses it (#15).
check(not MALFORMED, 'every recognized JSON example parses (#15)')
for form, good, bad in (('HTTP body', '    POST /v2/x HTTP/1.1\n\n    { "a": 1 }', '    POST /v2/x HTTP/1.1\n\n    { "a" 1 }'),
                        ('object', '    { "a": 1 }', '    { "a" 1 }'), ('member fragment', '    "a": { "b": 1 }', '    "a": { "b" 1 }')):
    kept = len(MALFORMED)
    ok = len(list(scan('test', ['## 9.9 Test', ''] + good.split('\n')))) == 1 and len(MALFORMED) == kept
    list(scan('test', ['## 9.9 Test', ''] + bad.split('\n')))
    check(ok and [x[2] for x in MALFORMED[kept:]] == [form], f'a malformed {form} is reported, and a well-formed one is not (#15)')
    del MALFORMED[kept:]

# Draft 4 (#4): the framing of every HTTP response shown in 9 (9.3, 9.7).
if D4:
    def framing(text):
        """what is wrong with each response shown: its version header, and its media type where it has a body"""
        wrong = []
        for m in re.finditer(r'^    HTTP/1\.1 (\d{3})[^\n]*\n((?:    [^\n]+\n)*)(\n    \{)?', text, re.M):
            status, headers, body = int(m[1]), m[2], bool(m[3]); line = text.count('\n', 0, m.start()) + 1
            kind = re.search(r'^    Content-Type: (\S+)', headers, re.M); kind = kind and kind[1]
            if 'HCP-Version: 2.0-draft-4' not in headers: wrong.append(f'line {line}: no HCP-Version')
            expected = ('application/ld+json' if status < 300 else 'application/problem+json') if body else None
            if kind != expected: wrong.append(f'line {line}: {status} has {kind}, expected {expected}')
        return wrong
    s9 = open(os.path.join(SRC, 's9.md'), encoding='utf-8').read().split('## 9.9 ', 1)[0]
    check(not framing(s9), 'every response shown in 9 has the right version header and media type (#4)' + ''.join('\n       s9.md ' + w for w in framing(s9)))
    ok200 = '    HTTP/1.1 200 OK\n    HCP-Version: 2.0-draft-4\n    Content-Type: application/ld+json\n\n    { }\n'
    ok204 = '    HTTP/1.1 204 No Content\n    HCP-Version: 2.0-draft-4\n\n'
    check(not framing(ok200) and not framing(ok204) and framing(ok200.replace('ld+json', 'json'))
          and framing(ok200.replace('    HCP-Version: 2.0-draft-4\n', '')) and framing(ok204.replace('    HCP-Version: 2.0-draft-4\n', '')),
          'a success with the wrong media type, or any response without its version header, is reported (#4)')

# Draft 4 (#6): the provenance a client can receive is what 7.4.1 lists, and 3.10 agrees.
if D4:
    row = dict(re.findall(r'^\| `([^`|]+)`[^|]*\| Entry \|[^|]*\| ([^|]+?) \|', open(os.path.join(SRC, 's3.md'), encoding='utf-8').read(), re.M))
    check(all('`provenance`' in row[k] for k in ('assertedAt', 'recordedAt', 'source', 'submittedByClient')) and row['recordedByProvider'] == 'No'
          and '`standing.assurance`' in row['assertedBy.assurance'] and '`standing.confirmed`' in row['confirmations[].disposition'],
          '3.10 says what a client receives of provenance as 7.4 and 7.4.1 do (#6)')

print('\nFindings (template comparisons):' if findings else '\nNo template findings.')
for f in findings: print('  - ' + f)
print('ALL PASS' if not fails else f'{len(fails)} FAIL')
sys.exit(1 if fails else 0)
