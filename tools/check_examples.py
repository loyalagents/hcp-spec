#!/usr/bin/env python3
"""Check the connected examples in examples/<draft>/ (#28, #29).

    python3 -I tools/check_examples.py [DRAFT]        (default 2.0-draft-4)

The schemas accept both a stored entry and a disclosure in a query result, because who asked decides which is
right (5.2.1). These checks know who asked. They follow one stored entry to the disclosure a Context Client
receives (7.4) and the event the read appends (8.2), and then break the example in each way listed at the end, to
show that every break is caught. They check these examples only. Passing says nothing about a running provider.
"""
import copy, json, os, sys
from datetime import datetime, timedelta
from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_grant

DRAFT = sys.argv[1] if len(sys.argv) > 1 else '2.0-draft-4'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXAMPLES, SCHEMAS = os.path.join(ROOT, 'examples', DRAFT), os.path.join(ROOT, 'schemas', DRAFT)
if not os.path.isdir(EXAMPLES):
    print(f'No connected examples for {DRAFT}.'); sys.exit(0)

loaded = []
for folder, _, files in os.walk(SCHEMAS):
    for name in files:
        if name.endswith('.json'):
            with open(os.path.join(folder, name), encoding='utf-8') as f: loaded.append(json.load(f))
registry = Registry().with_resources((s['$id'], Resource.from_contents(s)) for s in loaded)
def shape(name, value):
    v = Draft202012Validator({'$ref': f'https://hcp.example/schemas/{DRAFT}/{name}'}, registry=registry, format_checker=FormatChecker())
    return [f'{name}: {"/".join(map(str, e.absolute_path)) or "(top)"}: {e.message[:110]}' for e in v.iter_errors(value)]
def example(name):
    with open(os.path.join(EXAMPLES, name), encoding='utf-8') as f: return json.load(f)
def when(text): return datetime.fromisoformat(text.replace('Z', '+00:00'))

DISCLOSED = {'ref', 'version', 'content', 'evidence', 'assertion', 'classification', 'standing', 'useUntil', 'onwardSharing', 'relationships'}   # 7.4

def problems(stored, read):
    """what is wrong with a read by a Context Client, given what the provider holds"""
    found = [p for e in stored for p in shape('entry.json', e)] + shape('grant.json', read['grant']) + check_grant.problems(read['grant'])
    found += shape('operations/query-request.json', read['request']) + shape('operations/query-result.json', read['response'])
    found += shape('audit-event.json#/$defs/storedEvent', read['auditEvent'])
    if found: return found
    rules = journey['storedDirectives']; held, grant, response, event = {e['id']: e for e in stored}, read['grant'], read['response'], read['auditEvent']
    covered = {c for d in grant['access'] if 'read' in d['actions'] for c in d['categories']}
    explained = {c for d in grant['access'] if 'provenance' in d['actions'] for c in d['categories']}
    if explained and 'requestingParty' in grant:   # omitted means the Context Subject (3.4)
        found.append('provenance granted to a party other than the Context Subject (7.4.1)')
    refs, expected = {}, []
    for item in response['entries']:
        entry = held.get(read['refs'].get(item.get('ref')))
        if entry is None: found.append('an item is not a disclosure of a held entry under this grant (7.4)')
        else: refs[entry['id']] = item['ref']
    for item in response['entries']:
        found += shape('disclosure.json', item)
        entry = held.get(read['refs'].get(item.get('ref')))
        if entry is None: continue
        record = entry['record']; provenance = record['provenance']; categories = set(entry['classification']['categories'])
        with_provenance = bool(categories & explained)
        for member in sorted(set(item) - DISCLOSED - ({'provenance'} if with_provenance else set())): found.append(f'{member} is withheld from a Context Client (7.4)')
        if record['status'] != 'active' or not categories & covered: found.append('the grant does not reach this entry (6.1, 4.2.4)')
        if item['version'] != record['version']: found.append('the version is not the one held (7.4)')
        for member in ('content', 'assertion', 'evidence'):
            if item.get(member) != entry[member]: found.append(f'{member} is not as stored, extensions included (7.4, A.3)')
        if set(item['classification']['categories']) != categories & covered: found.append('the categories are not those the grant covers (7.4)')
        confirmed = bool(provenance['confirmations']) and provenance['confirmations'][-1]['disposition'] == 'confirmed'
        if item['standing'] != {'assurance': provenance['assertedBy']['assurance'], 'confirmed': confirmed}: found.append('standing is not what the provider established (3.6, 3.8, 7.4)')
        wanted = [{'type': r['type'], 'target': refs[r['target']]} for r in record['relationships'] if r['target'] in refs]
        if item.get('relationships', []) != wanted: found.append('relationships are not those whose target is in this response, named by ref (7.4)')
        if with_provenance:
            client = provenance['submittedByClient']; given = item.get('provenance', {})
            if given.get('submittedBy') != {'name': client['name'], 'operator': client['operator']['name']} or any(given.get(t) != provenance[t] for t in ('assertedAt', 'recordedAt')) or set(given) != {'submittedBy', 'source', 'assertedAt', 'recordedAt'}:
                found.append('provenance is not the four members 7.4.1 lists')
        read_at = when(response['timestamp']); recorded = when(provenance['recordedAt'])
        limit = read_at + min(max((read_at - recorded) / 10, timedelta(hours=1)), timedelta(days=30))
        if abs(when(item['useUntil']) - limit) > timedelta(seconds=1): found.append('useUntil does not follow 7.6')
        expected.append({'entryId': entry['id'], 'version': item['version'], 'useUntil': item['useUntil'], 'categories': sorted(categories), **({'provenance': True} if with_provenance else {})})
    text = json.dumps(response, ensure_ascii=False)
    private = {e['id'] for e in stored} | {e['subject']['id'] for e in stored} | {e['record']['provenance'][k] for e in stored for k in ('source', 'authorizedUnder')} | {e['record']['provenance']['submittedByClient']['id'] for e in stored} | {h['directiveId'] for h in rules}
    if any(value in text for value in private): found.append('the response carries an identifier only the provider and the person may see (7.4)')
    # the event the read appends (8.2)
    data, people = event.get('data', {}), event['participants']
    if event['eventType'] != 'context.read' or event.get('disclosed') != expected: found.append('the event does not record what was disclosed: entry id, version, useUntil, categories (8.2)')
    if people.get('retrievalId') != response['retrievalId'] or event.get('grantId') != grant['grantId'] or people['initiator'] != {'role': 'context-client', 'id': grant['client']['id']} or people.get('clientOperator', {}).get('id') != grant['client']['operator']['id']:
        found.append('the event does not name the retrieval, grant, client and operator (3.9, 8.2)')
    if event.get('purpose') != read['request']['purpose'] or read['request']['purpose'] not in {p['code'] for d in grant['access'] for p in d['purposes']}: found.append('the purpose is not one the grant approves, or is not the one recorded (6.1.5.2, 8.2)')
    given = [{k: h[k] for k in ('action', 'effect', 'text', 'categories') if k in h} for h in rules if h['directiveId'] in map(str, data.get('directives', []))]
    if data.get('directives') != [h['directiveId'] for h in rules] or given != response.get('directives'): found.append('data.directives does not list the identifiers of the directives the result carried (8.2)')
    if data.get('maxEntries') != read['request']['maxEntries'] or data.get('categoriesSearched') != response['categoriesSearched']: found.append('data lacks what a query records (8.2)')
    if read['request']['query'] in json.dumps(event, ensure_ascii=False) or any(r in json.dumps(event) for r in read['refs']): found.append('the event records the query text or a client\'s reference (8.2)')
    return found

fails = 0
def check(ok, label, detail=()):
    global fails
    print(('PASS ' if ok else 'FAIL ') + label + ''.join(f'\n     {d}' for d in detail))
    fails += not ok

journey = example('one-entry-followed.json'); stored = journey['stored']
for name, read in journey['reads'].items():
    found = problems(stored, read); check(not found, f'one-entry-followed.json: the {name} read, its disclosures and its event agree (#29)', found)

def broken(label, why, change):
    """break the ordinary read in one way; the message naming that fault must be among those reported"""
    held, read = copy.deepcopy(stored), copy.deepcopy(journey['reads']['ordinary'])
    change(held, read); found = problems(held, read)
    check(any(why in p for p in found), f'caught: {label} (#29)', () if any(why in p for p in found) else [f'expected a message with {why!r}, got: {found}'])
first = lambda read: read['response']['entries'][0]
second = lambda read: read['response']['entries'][1]
def swap(held, read): read['response']['entries'][0] = held[0]
broken('a stored entry in place of a disclosure', "not a disclosure of a held entry", swap)
broken('the entry\'s own id in a disclosure', "identifier only the provider", lambda h, r: first(r).update({'journal:entry': h[0]['id']}))
broken('a private top-level extension', "journal:draftId is withheld", lambda h, r: second(r).update({'journal:draftId': 'draft-5520'}))
broken('provenance without the action that allows it', "provenance is withheld", lambda h, r: first(r).update(provenance=copy.deepcopy(journey['reads']['withProvenance']['response']['entries'][0]['provenance'])))
broken('a public extension dropped', "content is not as stored", lambda h, r: first(r)['content'].pop('journal:mood'))
broken('standing taken from what a client submitted', "standing is not what", lambda h, r: second(r).update(standing=h[1]['standing']))
broken('a relationship to an entry not in the response', "relationships are not those", lambda h, r: second(r)['relationships'].append({'type': 'derivedFrom', 'target': 'r_unknown'}))
broken('a relationship target named by its id', "relationships are not those", lambda h, r: second(r)['relationships'][0].update(target=h[0]['id']))
broken('a relationship\'s stored attribution disclosed', "relationships are not those", lambda h, r: second(r)['relationships'][0].update(assertedBy=h[1]['record']['relationships'][0]['assertedBy']))
broken('a stored relationship with no recorded asserter', "assertedBy' is a required", lambda h, r: h[1]['record']['relationships'][0].pop('assertedBy'))
broken('a directive as the provider holds it', "'directiveId'", lambda h, r: r['response'].update(directives=copy.deepcopy(journey['storedDirectives'])))
broken('whole directives in the event, not their identifiers', "data.directives does not", lambda h, r: r['auditEvent']['data'].update(directives=r['response']['directives']))
broken('directives in the wrong place in the event', "data.directives does not", lambda h, r: r['auditEvent'].update(directives=r['auditEvent']['data'].pop('directives')))
broken('no maxEntries in the event', "data lacks what", lambda h, r: r['auditEvent']['data'].pop('maxEntries'))
broken('the event naming entries by ref', "client's reference", lambda h, r: r['auditEvent']['data'].update(refs=list(r['refs'])))
broken('a version that differs between disclosure and event', "does not record what was disclosed", lambda h, r: r['auditEvent']['disclosed'][0].update(version=2))
broken('a reference that names another entry', "content is not as stored", lambda h, r: r['refs'].update({first(r)['ref']: h[2]['id']}))
broken('a copy deadline that differs between disclosure and event', "does not record what was disclosed", lambda h, r: r['auditEvent']['disclosed'][0].update(useUntil='2026-12-24T09:00:00Z'))
broken('the query text in the event', "query text", lambda h, r: r['auditEvent']['data'].update(query=r['request']['query']))

# Test data, and a statement a person approved (#28)
pair = example('test-data-and-statement.json'); test, real = pair['testData'], pair['personApproved']
def honest(test, real):
    found = shape('entry.json', test) + shape('entry.json', real)
    if found: return found
    t, r = test['record']['provenance'], real['record']['provenance']
    if t['assertedBy']['assurance'] != 'unverified' or t.get('confirmations'): found.append('test data claims an identity check or a confirmation that never happened')
    if not t['source'].startswith('test-data:') or test['subject']['id'] == real['subject']['id']: found.append('test data is not marked, or is held for a real person')
    if r['assertedBy'] != {'id': real['subject']['id'], 'assurance': 'authenticated'}: found.append('the approved statement does not record the person as its authenticated asserter (3.7)')
    if r.get('confirmations'): found.append('approving a statement as it is written is not a confirmation record (3.8)')
    if r['authorizedUnder'] == t['authorizedUnder'] or when(r['recordedAt']) < when(r['assertedAt']): found.append('the approved statement does not record its own grant and times')
    return found
found = honest(test, real); check(not found, 'test-data-and-statement.json: test data and a real statement are recorded differently (#28)', found)
for label, change in (('test data recorded as authenticated', lambda t, r: t['record']['provenance']['assertedBy'].update(assurance='authenticated')),
                      ('a confirmation invented for test data', lambda t, r: t['record']['provenance']['confirmations'].append({'disposition': 'confirmed', 'confirmedBy': {'id': t['subject']['id']}, 'confirmedAt': '2026-12-15T10:00:00Z'})),
                      ('a confirmation added because the person approved the write', lambda t, r: r['record']['provenance']['confirmations'].append({'disposition': 'confirmed', 'confirmedBy': {'id': r['subject']['id']}, 'confirmedAt': '2026-12-15T14:07:32Z'})),
                      ('the real statement recorded under the loader\'s grant', lambda t, r: r['record']['provenance'].update(authorizedUnder=t['record']['provenance']['authorizedUnder']))):
    t, r = copy.deepcopy(test), copy.deepcopy(real); change(t, r); found = honest(t, r)
    check(len(found) == 1, f'caught: {label} (#28)', found if len(found) != 1 else ())

print('ALL PASS' if not fails else f'{fails} FAIL')
sys.exit(1 if fails else 0)
