"""Generate the HCP v2 JSON Schemas (JSON Schema 2020-12) listed in 25.2, for one draft.

Usage: python3 -I tools/make_schemas.py OUT_DIR [DRAFT]     (DRAFT default: 2.0-draft-2)

Schemas are open: members this specification does not define are allowed, because an HCP Provider
MUST preserve them (4.2, 25.3). Where the text says a member is withheld or never carried, the schema
forbids it. Cross-member rules a schema cannot state (an evidence index pointing at a `content` item,
a credential subject matching the entry subject) are checked by tools/check_schemas.py and by the
specification's own requirements. Where a schema and the text differ, the text governs (25.2).
"""
import copy, json, os, sys

OUT = sys.argv[1]
DRAFT = sys.argv[2] if len(sys.argv) > 2 else '2.0-draft-2'
D3 = int(DRAFT.rsplit('-', 1)[1]) >= 3   # Draft 3: several categories, basis, permitted purposes, provenance, export
D4 = int(DRAFT.rsplit('-', 1)[1]) >= 4   # Draft 4: post-publication #49 and #38 amendments; how an onward-sharing recipient was identified (#44)
BASE = f'https://hcp.example/schemas/{DRAFT}/'
D2020 = 'https://json-schema.org/draft/2020-12/schema'
GC = 'https://hcp.example/spec/profiles/general-context/2.0'
VC = 'https://hcp.example/spec/profiles/vc-evidence/2.0'

def ref(name, frag=''):
    return {'$ref': name + '.json' + (('#/$defs/' + frag) if frag else '')}
def c(frag):
    return ref('common', frag)
def obj(props, required=(), **kw):
    o = {'type': 'object', 'properties': props}
    if required: o['required'] = list(required)
    o.update(kw); return o
def arr(items, **kw):
    o = {'type': 'array', 'items': items}; o.update(kw); return o
def nullable(s):
    return {'anyOf': [s, {'type': 'null'}]}
S = {'type': 'string'}
DT = {'type': 'string', 'format': 'date-time'}
URI = {'type': 'string', 'format': 'uri', 'pattern': '^[A-Za-z][A-Za-z0-9+.-]*:[^\\s]+$'}

schemas = {}
def schema(name, title, desc, body, sec):
    s = {'$schema': D2020, '$id': BASE + name + '.json', 'title': title,
         'description': f'{desc} Defined in {sec} of the HCP v2 specification ({DRAFT}); where this schema and the text differ, the text governs.'}
    s.update(body); schemas[name] = s

# ------------------------------------------------------------------ common definitions
common_defs = {
    'dateTime': DT,
    'uri': URI,
    'urnUuid': {'type': 'string', 'pattern': '^urn:uuid:[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}$',
                'description': 'A urn:uuid: identifier. Any RFC 4122 version (4.2).'},
    'category': {'type': 'string', 'description': 'A registered category slug, or a custom category: an absolute URI (4.5).',
                 'anyOf': [{'pattern': '^[a-z][a-z0-9_]*$'}, {'format': 'uri', 'pattern': '^[A-Za-z][A-Za-z0-9+.-]*:[^\\s]+$' if D4 else '^[A-Za-z][A-Za-z0-9+.-]*:'}]},
    'purposeCode': {'type': 'string', 'format': 'uri', 'pattern': '^[A-Za-z][A-Za-z0-9+.-]*:[^\\s]+$', 'description': 'A purpose code: an absolute URI (6.1.5.2).'},
    'purpose': obj({'code': c('purposeCode'), 'description': {'type': 'string', 'minLength': 1}}, ['code', 'description'],
                   description='A purpose with a description the person can read (6.1.5.2).'),
    'declarationType': {'enum': ['person-declared', 'model-inferred', 'issuer-attested'], 'description': '4.4'},
    'assurance': {'enum': ['unverified', 'authenticated', 'cryptographically-verified'], 'description': '3.6'},
    'entryStatus': {'enum': ['active', 'deprecated', 'conflicted', 'expired', 'revoked', 'suspended', 'deleted'], 'description': '4.2.4'},
    'confidence': {'enum': ['high', 'medium', 'low', None], 'description': '4.2'},
    'relationshipType': {'enum': ['derivedFrom', 'supersedes', 'contradicts', 'duplicates'], 'description': '4.2.3'},
    'role': {'enum': ['management-client', 'context-client', 'authorization-service', 'hcp-provider'], 'description': '3.9'},
    'action': {'enum': ['read', 'write'], 'description': '6.1.5'},
    'named': obj({'id': S, 'name': S}, ['id', 'name']),
    'clientDescription': obj({'id': S, 'name': {'type': 'string', 'minLength': 1} if D4 else S, 'operator': c('named')}, ['id', 'name', 'operator'],
                             description='An HCP Client and its Client Operator, as recorded (3.5, 3.2.8).'),
    'legalRetention': obj({'record': S, 'obligation': S, 'period': S}, ['record', 'obligation', 'period'],
                          description='A record the client keeps under a declared legal obligation (6.2.5).'),
    'credential': obj({'@context': {'type': ['array', 'string']}, 'type': {'type': ['array', 'string']},
                       'issuer': {'type': ['string', 'object']}, 'credentialSubject': {'type': ['object', 'array']}},
                      ['@context', 'type', 'issuer', 'credentialSubject'],
                      description='A W3C Verifiable Credential, held whole as its issuer secured it (4.2.2, 14.2). Its own data model governs its contents.'),
    'verification': obj(dict({'result': {'enum': ['verified', 'failed']}, 'at': DT}, **({'by': {'enum': ['provider', 'trust-domain']}} if D3 else {})), ['result', 'at'],
                        description='The HCP Provider\'s record of its most recent verification (4.2.2). Set only by the provider.'),
    'evidenceItem': {
        'type': 'object', 'description': 'An evidence item (4.2.2). An item of a type the provider does not recognize is preserved.',
        'properties': {'role': {'enum': ['content', 'supports']}, 'type': S,
                       'credential': True, 'verification': c('verification')},
        'required': ['role', 'type'],
        'allOf': [{'if': {'properties': {'type': {'const': 'verifiable-credential'}}, 'required': ['type']},
                   'then': {'properties': {'credential': c('credential')}, 'required': ['credential']}}]},
    'evidence': arr(c('evidenceItem'), contains={'properties': {'role': {'const': 'content'}}, 'required': ['role']},
                    minContains=0, maxContains=1, description='At most one item whose role is content (4.2.2).'),
    'content': {
        'type': 'object', 'description': 'What is said about the Context Subject; its shape is named by its profile (4.2, 11, 14).',
        'properties': {'profile': URI}, 'required': ['profile'],
        'allOf': [
            {'if': {'properties': {'profile': {'const': GC}}},
             'then': {'properties': {'value': {'type': ['string', 'object']}, 'language': nullable(S)}, 'required': ['value']}},
            {'if': {'properties': {'profile': {'const': VC}}},
             'then': {'properties': {'evidence': {'type': 'integer', 'minimum': 0}}, 'required': ['evidence'], 'not': {'required': ['value']}}}]},
    'assertion': {
        'type': 'object', 'description': 'What the submitting client states about the assertion (4.2).',
        'properties': dict({'declarationType': c('declarationType'), 'confidence': c('confidence'), 'validUntil': nullable(DT)},
                           **({'basis': c('basis'), 'permittedPurposes': arr(c('purposeCode'), uniqueItems=True)} if D3 else {})),
        'required': ['declarationType'],
        'allOf': [{'if': {'properties': {'declarationType': {'const': 'model-inferred'}}},
                   'then': {'properties': {'confidence': {'enum': ['high', 'medium', 'low']}}, 'required': ['confidence']},
                   'else': {'properties': {'confidence': {'type': 'null'}}}}]},
    'classification': (obj({'categories': arr(c('category'), minItems=1, uniqueItems=True), 'dimension': nullable(S),
                            'permittedPurposes': arr(c('purposeCode'), uniqueItems=True)}, ['categories'],
                           description='HCP\'s classification of the entry (4.2, 4.2.6, 4.5).') if D3 else
                       obj({'category': c('category'), 'dimension': nullable(S)}, ['category'],
                           description='HCP\'s classification of the entry (4.2, 4.5).')),
    'accessDetail': obj({'type': {'const': 'https://hcp.example/spec/authorization/context-access'},
                         'actions': arr(c('grantAction' if D3 else 'action'), minItems=1, uniqueItems=True),
                         'categories': arr(c('category'), minItems=1, uniqueItems=True),
                         'purposes': arr(c('purpose'), minItems=1),
                         'narrowedTo': {'type': 'object', 'description': 'Implementation-defined; only narrows (6.1.5.1).'},
                         **({'onwardSharing': obj({'domains': arr(S, uniqueItems=True), 'notTo': arr(S, uniqueItems=True)},
                                                  description='Elected by the person; only in a detail with read whose categories are all Low (3.12, 6.1.4, 6.1.5).')} if D3 else {})},
                        ['type', 'actions', 'categories', 'purposes'],
                        description='An authorization detail (6.1.5); under the OAuth Interop Profile, an RFC 9396 authorization detail (13.3).'),
    'minimization': obj({'method': S}, ['method'], description='The minimization report (7.5). It MUST NOT carry any measure of what was withheld, which no schema can check by name.'),
}
if D3:
    common_defs['grantAction'] = {'enum': ['read', 'write', 'provenance'], 'description': '6.1.5'}
    common_defs['basis'] = obj({'drawnFrom': arr(S), 'task': S, 'setting': S, 'rationale': S},
                               description='What an assertion was drawn from (4.2.5). It identifies no party but the Context Subject.')
schema('common', 'HCP common definitions', 'Definitions shared by the HCP schemas.', {'$defs': common_defs}, 'the sections cited in each definition')

# ------------------------------------------------------------------ entry (4.2)
provenance = obj({
    'assertedBy': obj(dict({'id': S, 'assurance': c('assurance')},
                           **({'via': obj({'kind': {'enum': ['authorization-credential', 'arrangement']}, 'id': S}, ['kind', 'id'])} if D3 else {})),
                      ['id', 'assurance']),
    'assertedAt': DT, 'source': S,
    'submittedByClient': c('clientDescription'),
    'authorizedUnder': S, 'recordedByProvider': S, 'recordedAt': DT,
    'confirmations': arr(obj({'disposition': {'enum': ['confirmed', 'rejected']}, 'confirmedBy': obj({'id': S}, ['id']), 'confirmedAt': DT},
                             ['disposition', 'confirmedBy', 'confirmedAt']))},
    ['assertedBy', 'assertedAt', 'source', 'submittedByClient', 'authorizedUnder', 'recordedByProvider', 'recordedAt'],
    description='Who asserted, submitted, authorized, recorded and confirmed this version (3.5-3.8).')
proposal = obj({'act': {'enum': ['reject', 'accept', 'supersede']}, 'entry': S, 'rationale': {'type': 'string', 'minLength': 1},
                'weighed': arr(S, minItems=1), 'proposedBy': obj({'role': c('role'), 'id': S}, ['role', 'id']), 'proposedAt': DT,
                **({'eventId': c('urnUuid')} if D4 else {})},
               ['act', 'entry', 'rationale', 'weighed', 'proposedBy', 'proposedAt'],
               description='A proposal for resolving a conflict; it changes nothing until the Context Subject acts (4.7.4).')
relationship = obj(dict({'type': c('relationshipType'), 'target': S, 'assertedBy': obj({'role': c('role'), 'id': S}, ['role', 'id']), 'recordedAt': DT},
                        **({'proposal': proposal} if D3 else {})),
                   ['type', 'target', 'assertedBy', 'recordedAt'],
                   **({'allOf': [{'if': {'not': {'properties': {'type': {'const': 'contradicts'}}}}, 'then': {'not': {'required': ['proposal']}}}]} if D3 else {}))
record = obj({'status': c('entryStatus'), 'version': {'type': 'integer', 'minimum': 1}, 'provenance': provenance,
              'relationships': arr(relationship),
              'conversion': obj({'from': S, 'convertedAt': DT, 'convertedBy': S, 'unmapped': {'type': 'object'}}, ['from', 'convertedAt', 'convertedBy']),
              'metadata': {'type': 'object'}},
             ['status', 'version', 'provenance'])
schema('entry', 'HCP entry', 'An HCP entry, in the one form a provider emits.', {
    'type': 'object',
    'properties': {
        '@context': {'type': ['array', 'string']},
        'schema': {'const': 'https://hcp.example/spec/entry/2.0'},
        'id': c('urnUuid'),
        'type': arr(S, contains={'const': 'ContextEntry'}),
        'subject': obj({'id': S, 'relationship': {'type': 'null', 'description': 'Reserved (4.2, 11.3).'}}, ['id']),
        'content': c('content'), 'assertion': c('assertion'), 'classification': c('classification'),
        'evidence': c('evidence'), 'record': record},
    'required': ['schema', 'id', 'type', 'subject', 'content', 'assertion', 'classification', 'record']}, '4.2')

# ------------------------------------------------------------------ disclosure (7.4)
disc_evidence_item = {'allOf': [c('evidenceItem')], 'properties': {'revealed': arr({'type': 'string', 'description': 'A JSON Pointer into the stored credential (14.9).'})}}
schema('disclosure', 'HCP disclosure', 'An entry as disclosed to a Context Client: never the stored entry.', {
    'type': 'object',
    'properties': {
        'ref': {'type': 'string', 'minLength': 1, 'description': 'Grant-scoped, opaque, never the entry id.'},
        'version': {'type': 'integer', 'minimum': 1},
        'content': c('content'), 'evidence': arr(disc_evidence_item), 'assertion': c('assertion'),
        'classification': c('classification'),
        'standing': obj({'assurance': c('assurance'), 'confirmed': {'type': 'boolean'}}, ['assurance', 'confirmed']),
        'useUntil': DT,
        'relationships': arr(obj({'type': c('relationshipType'), 'target': S}, ['type', 'target'])),
        **({'onwardSharing': {'const': True, 'description': 'The client may share from this entry under 3.12 (7.4).'}} if D3 else {}),
        **({'provenance': obj({'submittedBy': obj({'name': S, 'operator': S}, ['name', 'operator']),
                               'source': {'enum': ['conversation', 'document', 'person-input', 'integration']},
                               'assertedAt': DT, 'recordedAt': DT}, ['submittedBy', 'source', 'assertedAt', 'recordedAt'],
                              description='Only under a grant with the provenance action; names, never identifiers (7.4.1).',
                              **{'not': {'anyOf': [{'required': [k]} for k in ['id', 'confirmedBy', 'authorizedUnder', 'submittedByClient']]}})} if D3 else {})},
    'required': ['ref', 'version', 'content', 'assertion', 'classification', 'standing', 'useUntil'],
    'not': {'anyOf': [{'required': [k]} for k in ['id', 'subject', 'record', 'schema']]},
    '$comment': 'Withheld members (7.4): id, subject, record (status, provenance, conversion, metadata).'}, '7.4')

# ------------------------------------------------------------------ grant (6.1.5)
schema('grant', 'HCP grant', 'The record of an authorization.', {
    'type': 'object',
    'properties': {
        'grantId': c('urnUuid'),
        'subject': obj({'id': S}, ['id']),
        'authorizingPrincipal': obj({'id': S, 'delegation': S}, ['id']),
        'client': obj(dict({'id': S, 'name': {'type': 'string', 'minLength': 1}, 'operator': c('named'), 'legalRetention': c('legalRetention')},
                           **({'claims': arr(URI, uniqueItems=True)} if D3 else {})), ['id', 'name', 'operator']),
        'requestingParty': obj({'type': {'enum': ['person', 'organization']}, 'id': S, 'name': S}, ['type', 'id']),
        'access': arr(c('accessDetail'), minItems=1),
        'scopes': arr({'type': 'string', 'pattern': '^hcp:[^:]+(:[^:]+)*:(read|write)$'}),
        **({'maxEntries': {'type': 'integer', 'minimum': 1}} if D4 else {}),
        'grantType': {'enum': ['temporary', 'persistent']},
        'issuedAt': DT, 'expiresAt': nullable(DT),
        'status': {'enum': ['active', 'revoked', 'expired']}},
    'required': ['grantId', 'subject', 'authorizingPrincipal', 'client', 'access', 'grantType', 'issuedAt', 'expiresAt', 'status'],
    'allOf': [{'if': {'properties': {'grantType': {'const': 'temporary'}}}, 'then': {'properties': {'expiresAt': DT}}},
              {'if': {'properties': {'grantType': {'const': 'persistent'}}}, 'then': {'properties': {'expiresAt': nullable(DT) if D4 else {'type': 'null'}}}}]}, '6.1.5')

# ------------------------------------------------------------------ standing rule (6.3)
schema('standing-rule', 'HCP standing rule', 'A deny rule the Context Subject sets across every grant.', {
    'type': 'object',
    'properties': dict({'ruleId': c('urnUuid'), 'effect': {'const': 'deny'},
                        'operators': arr({'type': 'string', 'minLength': 1}, minItems=1),
                        'categories': arr(c('category'), minItems=1), 'setBy': S, 'createdAt': DT},
                       **({'requires': arr(URI, minItems=1)} if D3 else {})),
    'required': ['ruleId', 'effect', 'setBy', 'createdAt'] if D3 else ['ruleId', 'effect', 'operators', 'setBy', 'createdAt'],
    **({'anyOf': [{'required': ['operators']}, {'required': ['requires']}]} if D3 else {})}, '6.3')
if D3:
    schema('directive', 'HCP directive', 'What a client may do with context it received, or on the Context Subject\'s behalf.', {
        'type': 'object',
        'properties': {'directiveId': c('urnUuid'),
                       'action': {'anyOf': [{'enum': ['share', 'sign', 'transact']}, URI]},
                       'effect': {'enum': ['deny', 'ask-first', 'permit']},
                       'text': {'type': 'string', 'minLength': 1},
                       'categories': arr(c('category'), minItems=1), 'operators': arr({'type': 'string', 'minLength': 1}, minItems=1),
                       'setBy': S, 'createdAt': DT},
        'required': ['directiveId', 'action', 'effect', 'text', 'setBy', 'createdAt']}, '6.4')
if D4:   # #134: what a Context Client receives of a directive
    schema('delivered-directive', 'HCP directive, as a Context Client receives it', 'The part of a directive (6.4) a client needs in order to follow it. The stored directive is directive.json.', {
        'type': 'object',
        'properties': {'action': {'anyOf': [{'enum': ['share', 'sign', 'transact']}, URI]},
                       'effect': {'enum': ['deny', 'ask-first', 'permit']},
                       'text': {'type': 'string', 'minLength': 1},
                       'categories': arr(c('category'), minItems=1)},
        'required': ['action', 'effect', 'text'], 'additionalProperties': False}, '6.4')

# ------------------------------------------------------------------ delegation (17.2)
schema('delegation', 'HCP delegation', 'One person\'s authority to act as Authorizing Principal for the Context Subject.', {
    'type': 'object',
    'properties': {
        'delegationId': c('urnUuid'),
        'subject': obj({'id': S}, ['id']),
        'delegate': obj({'id': S, 'name': {'type': 'string', 'minLength': 1}}, ['id', 'name']),
        'relationship': {'anyOf': [{'enum': ['parent-or-guardian', 'legal-guardian', 'attorney-in-fact', 'caregiver']}, URI]},
        'basis': obj(dict({'method': {'enum': ['appointed', 'attested', 'evidence', 'delegated', 'unspecified'] if D3 else ['appointed', 'attested', 'evidence', 'unspecified']},
                           'description': S, 'evidence': arr(c('evidenceItem')), 'covers': arr(c('category')),
                           'establishedBy': S, 'establishedAt': DT}, **({'parent': c('urnUuid')} if D3 else {})),
                     ['method', 'description', 'establishedBy', 'establishedAt'],
                     allOf=[{'if': {'properties': {'method': {'const': 'evidence'}}}, 'then': {'properties': {'evidence': {'minItems': 1}}, 'required': ['evidence']}}]
                           + ([{'if': {'properties': {'method': {'const': 'delegated'}}}, 'then': {'required': ['parent']}, 'else': {'not': {'required': ['parent']}}}] if D3 else [])),
        'scope': obj({'categories': arr(c('category'), minItems=1, **({'uniqueItems': True} if D4 else {})), 'actions': arr(c('action'), minItems=1, uniqueItems=True)}, ['categories', 'actions']),
        'term': obj({'endsAt': nullable(DT), 'atMajority': {'type': 'boolean'}}, ['endsAt', 'atMajority']),
        'ended': obj({'at': DT, 'reason': {'enum': ['majority', 'expiry', 'basis-ended', 'relinquished', 'ended-by-subject'] + (['parent-ended', 'ended-by-delegate'] if D3 else [])}}, ['at', 'reason']),
        **({'mayDelegate': {'type': 'boolean', 'default': False}} if D3 else {})},
    'required': ['delegationId', 'subject', 'delegate', 'relationship', 'basis', 'scope', 'term']}, '17.2')

# ------------------------------------------------------------------ minimization report, errors
schema('minimization-report', 'HCP minimization report', 'The minimization report carried by query and get-entry results.',
       {'allOf': [c('minimization')]}, '7.5')
CODES = ['malformed-request', 'invalid-token', 'scope-denied', 'idempotency-conflict', 'version-conflict',
         'credential-invalid', 'rate-limited', 'unsupported-version'] + (['subject-unavailable'] if D3 else [])
schema('error', 'HCP Core error', 'A Core error as a binding carries it: the MCP Binding\'s structuredContent of a tool execution error (10.4).', {
    'type': 'object', 'properties': {'type': {'enum': CODES}, 'detail': S}, 'required': ['type', 'detail']}, '5.5, 10.4')
PROBLEM_CODES = CODES + (['idempotency-unresolved'] if D4 else [])
schema('problem', 'HCP problem details',
       ('An HTTP Binding problem, including mapped Core errors, idempotency-unresolved and the generic export server failure: RFC 9457 problem details (9.4.8, 9.7).'
        if D4 else 'A Core error as the HTTP Binding carries it: RFC 9457 problem details (9.7).'), {
    'type': 'object',
    'properties': {'type': {'enum': ['https://hcp.example/problems/' + k for k in PROBLEM_CODES] + (['about:blank'] if D4 else [])}, 'title': S,
                   'status': {'enum': [400, 401, 403, 409, 422, 429] + ([500, 503] if D4 else [503] if D3 else [])}, 'detail': S},
    'required': ['type', 'title', 'status', 'detail'],
    **({'allOf': [{'if': {'properties': {'type': {'const': 'https://hcp.example/problems/idempotency-unresolved'}}},
                  'then': {'properties': {'status': {'const': 503}}}},
                 {'if': {'properties': {'type': {'const': 'about:blank'}}},
                  'then': {'properties': {'status': {'const': 500}}},
                  'else': {'properties': {'status': {'not': {'const': 500}}}}}]} if D4 else {})}, '9.7')

# ------------------------------------------------------------------ operations (5.2, 5.4.3, 8.6, 9.4.13)
def op(name, title, sec, body):
    schema('operations/' + name, title, f'{title}.', body, sec)
def r(name):  # ref from operations/ to a top-level schema
    return {'$ref': '../' + name + '.json'}
def rc(frag):
    return {'$ref': '../common.json#/$defs/' + frag}
entry_or_disclosure = {'anyOf': [r('disclosure'), r('entry')],
                       'description': 'A disclosure where the requester is a Context Client (7.4); otherwise the entry.'}
if D4:
    schema('operations/completion-result', 'Completion-only result',
       'Exactly the successful completion fact. Only permitted by the operation contract or authorized HTTP retry rules after known successful commit and required durable audit; no resource representation or extra members.',
       obj({'outcome': {'const': 'committed'}, 'representation': {'const': 'not-included'}},
           ['outcome', 'representation'], additionalProperties=False), '5.6, 9.6')
def write_result(ordinary):
    # Keep the read union unchanged, and keep published drafts byte-for-byte stable.
    return ({'anyOf': [ordinary, {'$ref': 'completion-result.json'}],
             '$comment': '5.6 and 9.6 govern when completion is permitted. Schema validity alone does not establish commit or authority; dry-run import and hard deletion do not gain this alternative.'}
            if D4 else ordinary)
TS = DT
MANAGEMENT_READ = "A Context Client must name a purpose. The schema cannot tell the caller's capacity, so it leaves purpose optional for a Management Client's management read; the text governs (5.2.1)."
op('query-request', 'Query request', '5.2.1', {'type': 'object', 'properties': {
    'query': {'type': 'string', 'minLength': 1}, 'categories': arr(rc('category')), 'purpose': rc('purposeCode'),
    'purposeDescription': S, 'maxEntries': {'type': 'integer', 'minimum': 1, 'default': 5}}, 'required': ['query'] + ([] if D4 else ['purpose']),
    **({'$comment': MANAGEMENT_READ} if D4 else {})})
op('query-result', 'Query result', '5.2.1', {'type': 'object', 'properties': {
    'entries': arr(entry_or_disclosure, **({} if D4 else {'maxItems': 20})), 'retrievalId': rc('urnUuid'), 'minimization': rc('minimization'),
    'categoriesSearched': arr(rc('category')), 'timestamp': TS, **({'directives': arr(r('delivered-directive' if D4 else 'directive'))} if D3 else {})},
    'required': ['entries', 'retrievalId', 'minimization', 'categoriesSearched', 'timestamp']})
named_entry = {'ref': {'type': 'string'}, 'entryId': rc('urnUuid')}
op('get-entry-request', 'Get entry request', '5.2.2', {'type': 'object', 'properties': dict(named_entry, **{
    'purpose': rc('purposeCode'), 'purposeDescription': S, 'version': {'type': 'integer', 'minimum': 1}}),
    **({} if D4 else {'required': ['purpose']}),
    '$comment': 'The HTTP Binding carries ref or entryId in the path (9.4.2); the MCP tool carries ref (10.3.2).' + (' ' + MANAGEMENT_READ if D4 else '')})
op('get-entry-result', 'Get entry result', '5.2.2', {'type': 'object', 'properties': {
    'entry': entry_or_disclosure, 'retrievalId': rc('urnUuid'), 'minimization': rc('minimization'), 'timestamp': TS,
    **({'directives': arr(r('delivered-directive' if D4 else 'directive'))} if D3 else {})},
    'required': ['entry', 'retrievalId', 'minimization', 'timestamp']})
op('create-request', 'Create request', '5.2.3, 9.4.3', {'type': 'object', 'properties': {
    **({'purpose': rc('purposeCode')} if D4 else {}),
    'schema': {'const': 'https://hcp.example/spec/entry/2.0'},
    'subject': obj({'id': S}, ['id']), 'content': rc('content'), 'evidence': rc('evidence'),
    'classification': rc('classification'), 'assertion': rc('assertion'),
    'record': obj({'provenance': obj({'assertedBy': obj({'id': S}, ['id']), 'assertedAt': DT, 'source': S}, ['source']),
                   'relationships': arr(obj(dict({'type': rc('relationshipType'), 'target': S},
                                                 **({'proposal': obj({'act': {'enum': ['reject', 'accept', 'supersede']}, 'entry': S, 'rationale': S, 'weighed': arr(S, minItems=1)},
                                                                     ['act', 'entry', 'rationale', 'weighed'])} if D3 else {})), ['type', 'target']))}, ['provenance'])},
    'required': ['schema', 'subject', 'content', 'classification', 'assertion', 'record'] + (['purpose'] if D4 else []),
    '$comment': ('purpose is request metadata, not a stored entry member (6.1.5.2). ' if D4 else '') + 'An entry in the form of 4.2 carrying the fields of 5.2.3 and omitting those the provider assigns (9.4.3). assertedBy.id is required except for person-declared entries and credential content (5.2.3); that rule depends on content and is checked by the provider.'})
op('create-result', 'Create result', '5.2.3, 5.6' if D4 else '5.2.3', write_result(entry_or_disclosure))
op('revise-request', 'Revise request', '5.2.4, 9.4.4', {'type': 'object', 'properties': dict(named_entry, **{
    **({'purpose': rc('purposeCode')} if D4 else {}),
    'expectedVersion': {'type': 'integer', 'minimum': 1}, 'content': rc('content'), 'evidence': rc('evidence'),
    'reason': {'type': 'string', 'minLength': 1},
    'assertion': obj({'declarationType': rc('declarationType'), 'confidence': rc('confidence'), 'validUntil': nullable(DT)}),
    'record': obj({'provenance': obj({'assertedBy': obj({'id': S}, ['id']), 'assertedAt': DT, 'source': S}),
                   'relationships': arr(obj({'type': rc('relationshipType'), 'target': S}, ['type', 'target']))})}),
    'required': ['expectedVersion', 'content', 'reason'] + (['purpose'] if D4 else []),
    'not': {'anyOf': [{'required': ['subject']}, {'required': ['classification']}]},
    '$comment': 'A revision does not change subject or classification (5.2.4). The HTTP Binding names the entry in the path (9.4.4).'})
op('revise-result', 'Revise result', '5.2.4, 5.6' if D4 else '5.2.4', write_result(entry_or_disclosure))
op('withdraw-request', 'Withdraw request', '5.2.5', {'type': 'object', 'properties': dict(named_entry, reason={'type': 'string', 'minLength': 1}, **({'purpose': rc('purposeCode')} if D4 else {})), 'required': ['reason'] + (['purpose'] if D4 else [])})
if D4:
    op('keep-both-request', 'Keep both request', '4.7.3, 5.4, 9.4.9', {'type': 'object', 'properties': {
        'entries': arr(obj({'entryId': rc('urnUuid'), 'expectedVersion': {'type': 'integer', 'minimum': 1}}, ['entryId', 'expectedVersion']),
                       minItems=2, maxItems=2)},
        'required': ['entries']})
    op('decline-proposal-request', 'Decline proposal request', '4.7.4, 5.4, 9.4.9', {'type': 'object', 'properties': {
        'entries': arr(rc('urnUuid'), minItems=2, maxItems=2), 'proposalEventId': rc('urnUuid')},
        'required': ['entries', 'proposalEventId']})
op('withdraw-result', 'Withdraw result', '5.2.5, 5.6, 9.4.5' if D4 else '5.2.5, 9.4.5', write_result({'type': 'object', 'properties': dict(named_entry, **{
    'status': {'const': 'deleted'}, 'hardDeleted': {'type': 'boolean'}, 'timestamp': TS}), 'required': ['status', 'timestamp'],
    ('oneOf' if D3 else 'anyOf'): [{'required': ['ref']}, {'required': ['entryId']}]}))
op('read-own-grant-result', 'Read own grant result', '5.2.6', r('grant'))
if D3:
    op('report-sharing-request', 'Report onward sharing request', '5.2.8, 9.4.16', {'type': 'object', 'properties': {
        'recipient': (obj({'domain': {'type': 'string', 'minLength': 1}, 'name': {'type': 'string', 'minLength': 1},
                           'identifiedBy': {'enum': ['statement', 'endpoint'], 'description': 'How the organization was identified (3.12).'},
                           'statement': dict(URI, description='Where identifiedBy is statement: the URL of the statement relied on (3.12).')},
                          ['domain', 'name', 'identifiedBy'],
                          **{'if': {'properties': {'identifiedBy': {'const': 'endpoint'}}}, 'then': {'not': {'required': ['statement']}}})
                      if D4 else obj({'domain': {'type': 'string', 'minLength': 1}, 'name': {'type': 'string', 'minLength': 1}}, ['domain', 'name'])),
        'refs': arr({'type': 'string'}, minItems=1), 'purpose': rc('purposeCode'), 'sharedAt': DT},
        'required': ['recipient', 'refs', 'purpose', 'sharedAt'], '$comment': 'Result: none (204 over HTTP).'})
op('import-request', 'Import request', '5.4.3, 9.4.11', {'type': 'object', 'properties': {
    'export': r('export') if D3 else {'type': 'object'}, 'dryRun': {'type': 'boolean'},
    'categoryMap': {'type': 'object', 'additionalProperties': rc('category')}}, 'required': ['export']})
op('import-result', 'Import result', '5.4.3, 5.6, 9.4.11' if D4 else '5.4.3, 9.4.11', write_result({'type': 'object', 'properties': {
    'outcomes': arr(obj({'id': S, 'outcome': {'enum': ['imported', 'converted', 'skipped', 'rejected']}, 'reason': S}, ['id', 'outcome'],
                        allOf=[{'if': {'properties': {'outcome': {'const': 'rejected'}}}, 'then': {'required': ['reason']}}])),
    **({'notApplied': arr(obj({'kind': {'enum': ['standing-rule', 'directive']}, 'id': S, 'reason': S}, ['kind', 'reason']),
                          description="A delegate's import: each standing rule or directive in the export that was not applied (5.4.3, 17.4).")} if D4 else {}),
    'dryRun': {'type': 'boolean'}}, 'required': ['outcomes']}))
summary_client = obj({
    'client': rc('clientDescription'),
    'grants': arr(obj({'grantId': rc('urnUuid'), 'status': {'enum': ['active', 'revoked', 'expired']}}, ['grantId', 'status'])),
    'categories': arr(rc('category')), 'purposes': arr(rc('purposeCode')),
    'entries': {'type': 'integer', 'minimum': 0}, 'retrievals': {'type': 'integer', 'minimum': 0},
    'firstAt': DT, 'lastAt': DT, 'usableUntil': nullable(DT),
    'notification': {'enum': ['delivered', 'abandoned', 'none']}, 'legalRetention': rc('legalRetention')},
    ['client', 'grants', 'categories', 'purposes', 'entries', 'retrievals', 'firstAt', 'lastAt', 'usableUntil', 'notification'])
op('disclosure-summary-result', 'Disclosure summary result', '8.6, 9.4.12', {'type': 'object', 'properties': {'clients': arr(summary_client)}, 'required': ['clients'],
   '$comment': 'Member shapes are inferred from the descriptions in 8.6, which fix content but not structure.'})
op('delegations-result', 'Delegations list result', '9.4.13', {'type': 'object', 'properties': {'delegations': arr(r('delegation'))}, 'required': ['delegations']})

if D3:
    schema('export', 'HCP export', 'The Context Subject\'s export, which import takes.', {
        'type': 'object',
        'properties': {'@context': {'type': ['array', 'string']}, 'type': {'const': 'ContextExport'},
                       'schema': {'const': 'https://hcp.example/spec/export/2.0'}, 'subject': obj({'id': S}, ['id']),
                       'exportedBy': S, 'exportedAt': DT,
                       'options': obj({'excludeDeleted': {'type': 'boolean'}, 'includeVersions': {'type': 'boolean'}, 'includeAudit': {'type': 'boolean'}}),
                       'entries': arr({'type': 'object'}, description='Entries in any schema the importing provider accepts (4.3); each validated against that schema.'),
                       'versions': arr({'type': 'object'}), 'rules': arr(ref('standing-rule')), 'directives': arr(ref('directive')), 'delegations': arr(ref('delegation')), 'audit': arr(ref('audit-event'))},
        'required': ['@context', 'type', 'schema', 'subject', 'exportedBy', 'exportedAt', 'entries', 'rules']}, '5.4.1')

# ------------------------------------------------------------------ additional: audit event (8.2), discovery (19)
EVENTS = ['context.created', 'context.read', 'context.revised', 'context.recategorized', 'context.withdrawn', 'context.hardDeleted',
          'context.confirmed', 'context.exported', 'context.imported', 'context.expired', 'context.credentialStatus',
          'grant.issued', 'grant.revoked', 'grant.expired', *(['grant.narrowed'] if D4 else []), 'delegation.established', 'delegation.ended', 'rule.set', 'rule.removed',
          'conflict.detected', 'conflict.resolved'] + (['context.restricted', 'conflict.proposed', 'directive.set', 'directive.removed', 'context.shared'] if D3 else []) + (['context.policyRead', 'revocation.notified', 'conflict.proposalDeclined'] if D4 else [])
schema('audit-event', 'HCP audit event', 'One event in the Context Subject\'s audit log. Not listed in 25.2; offered for the conformance suite.', {
    'type': 'object',
    'properties': {
        'eventId': c('urnUuid'), 'eventType': S, 'timestamp': DT,
        'participants': obj({'initiator': obj({'role': c('role'), 'id': S}, ['role', 'id']), 'clientOperator': obj({'id': S}, ['id']),
                             'requestingParty': obj({'id': S}, ['id']), 'authorizingPrincipal': obj({'id': S}, ['id']),
                             'provider': obj({'id': S}, ['id']), 'retrievalId': c('urnUuid'), 'model': obj({'id': S}, ['id'])},
                            ['initiator', 'provider']),
        'entryId': nullable(c('urnUuid')), 'relatedEntryId': nullable(c('urnUuid')),
        **({'categories': arr(c('category'))} if D3 else {'category': nullable(c('category'))}),
        'purpose': nullable(c('purposeCode')), 'purposeDescription': nullable(S), 'grantId': nullable(c('urnUuid')),
        'disclosed': arr(obj({'entryId': c('urnUuid'), 'version': {'type': 'integer', 'minimum': 1}, 'useUntil': DT, **({'provenance': {'type': 'boolean'}} if D3 else {}),
                              'revealed': arr(obj({'evidence': {'type': 'integer', 'minimum': 0}, 'claims': arr(S)}, ['evidence', 'claims']))},
                             ['entryId', 'version', 'useUntil'])),
        'data': {'type': 'object'}},
    'required': ['eventId', 'eventType', 'timestamp', 'participants'],
    '$comment': 'eventType values: ' + ', '.join(EVENTS) + ' (8.1). Left open here so that the event types of a later draft do not fail validation.'}, '8.2')
schema('discovery', 'HCP discovery document', 'The discovery document every conforming implementation publishes. Not listed in 25.2.', {
    'type': 'object',
    'properties': {
        'hcp_version': S, 'provider': URI, 'provider_operator': c('named'),
        'conformsTo': arr(URI, minItems=1), 'bindings': arr({'enum': ['http', 'mcp']}, minItems=1, uniqueItems=True),
        'protected_resource_metadata': URI, 'jwks_uri': URI,
        'entries_endpoint': URI, 'grants_endpoint': URI, 'audit_endpoint': URI, 'export_endpoint': URI,
        'delegations_endpoint': URI, 'rules_endpoint': URI, 'mcp_endpoint': URI, **({'directives_endpoint': URI, 'shares_endpoint': URI} if D3 else {}),
        'supported_categories': (arr({'type': 'object', 'properties': {'id': c('category'), 'name': S, 'description': S,
                                       'sensitivity': {'enum': ['low', 'medium', 'high']}, 'registry': S, 'definer': URI},
                                      'required': ['id', 'name', 'description', 'sensitivity'],
                                      'oneOf': [{'required': ['registry']},
                                                {'required': ['definer'], 'properties': {'sensitivity': {'enum': ['medium', 'high']}}}]}, minItems=1)
                                 if D3 else arr(c('category'), minItems=1)), 'category_registry': S,
        'accepts_entry_schemas': arr(URI, minItems=1), 'minimization_method': {'type': 'string', 'not': {'const': 'none'}},
        'conflict_detection': S,
        'audit_durability': obj({'default': {'const': 'synchronous'}, 'bounded': obj({'context.read': {'type': 'integer', 'minimum': 0}}, additionalProperties=False)}, ['default']),
        'audit_integrity': {'enum': ['append-only', 'hash-chained', 'signed-checkpoints', 'anchored']},
        'pagination': obj({'audit': {'const': 'cursor'}}), 'problem_type_base': URI, 'rate_limits': obj({'documentation_url': URI}),
        'vc_securing': obj({'issues': arr({'enum': ['eddsa-rdfc-2022', 'ecdsa-sd-2023', 'vc-jose-cose']}),
                            'verifies': arr({'enum': ['eddsa-rdfc-2022', 'ecdsa-sd-2023', 'vc-jose-cose']}, contains={'const': 'eddsa-rdfc-2022'})},
                           ['issues', 'verifies']),
        'credential_status_interval': {'type': 'integer', 'minimum': 1, 'maximum': 86400},
        **({'storage_encryption': {'enum': ['server', 'e2e']}} if D3 else {})},
    'required': ['hcp_version', 'provider', 'provider_operator', 'conformsTo', 'bindings', 'jwks_uri', 'supported_categories',
                 'category_registry', 'accepts_entry_schemas', 'minimization_method', 'audit_durability', 'audit_integrity'] + (['storage_encryption'] if D3 else []),
    'allOf': [{'if': {'properties': {'bindings': {'contains': {'const': 'http'}}}},
               'then': {'required': ['entries_endpoint', 'grants_endpoint', 'audit_endpoint', 'export_endpoint', 'rules_endpoint', 'pagination', 'problem_type_base'] + (['directives_endpoint'] if D3 else [])}},
              {'if': {'properties': {'conformsTo': {'contains': {'const': 'https://hcp.example/spec/profiles/vc-evidence/2.0'}}}},
               'then': {'required': ['vc_securing', 'credential_status_interval']}},
              {'if': {'properties': {'conformsTo': {'contains': {'const': 'https://hcp.example/spec/profiles/memory-manager/2.0'}}}},
               'then': {'required': ['conflict_detection']}},
              {'if': {'properties': {'conformsTo': {'contains': {'const': 'https://hcp.example/spec/profiles/oauth-interop/2.0'}}}},
               'then': {'required': ['protected_resource_metadata']}}]}, '19')

# Draft 4 amendment #38. Published Draft 2 and Draft 3 generation is unchanged.
if D4:
    contract_version = '2.0-draft-4'
    entry_schema = 'https://hcp.example/spec/entry/' + contract_version
    purpose_list = arr(c('purposeCode'), uniqueItems=True)
    common_defs['purposeRule'] = obj({'permittedPurposes': purpose_list},
                                     ['permittedPurposes'], additionalProperties=False)
    common_defs['usePolicy'] = obj({'rules': obj({
        'principal': c('purposeRule'), 'issuer': c('purposeRule')}, additionalProperties=False)},
        ['rules'], additionalProperties=False)
    common_defs['ruleToken'] = {'type': 'string', 'minLength': 1,
        'description': 'Opaque change token for one version and rule, including absence (5.2.9). Not a hash of current values; it must not reveal activity outside this rule.'}
    common_defs['assertion']['properties']['permittedPurposes'] = False
    common_defs['classification']['properties']['permittedPurposes'] = False
    common_defs['grantAction']['enum'].append('policy')
    schemas['grant']['properties']['scopes']['items']['pattern'] = '^hcp:[^:]+(:[^:]+)*:(read|write|provenance|policy)$'
    ep = schemas['entry']['properties']
    ep['schema'] = {'const': entry_schema}
    ep['record']['properties']['deprecated'] = {
        'const': True,
        'description': 'Provider-maintained retained deprecation, including when a higher-priority lifecycle status masks it (4.2.4).'}
    ep['record'].setdefault('allOf', []).append({
        'if': {'required': ['deprecated']},
        'then': {'properties': {'status': {'enum': ['deprecated', 'expired', 'revoked', 'suspended', 'deleted']}}}})
    ep['usePolicy'] = c('usePolicy')
    schemas['entry']['required'].append('usePolicy')
    schemas['entry'].setdefault('allOf', []).append({
        'if': {'required': ['usePolicy'], 'properties': {'usePolicy': {
            'required': ['rules'], 'properties': {'rules': {'required': ['issuer']}}}}},
        'then': {'properties': {'assertion': {'properties': {'declarationType': {'const': 'issuer-attested'}}}}}})
    # Disclosure computes a version-specific effective set; storage must not carry it.
    dp = schemas['disclosure']['properties']
    dp['classification'] = copy.deepcopy(common_defs['classification'])
    dp['classification']['properties']['permittedPurposes'] = dict(purpose_list, minItems=1)
    for field in ('usePolicy', 'ruleToken', 'policyHistory'):
        dp[field] = False
    for operation in ('create', 'revise'):
        req = schemas['operations/' + operation + '-request']
        props = req['properties']
        props.update({'narrowPurposes': arr(rc('purposeCode'), uniqueItems=True),
                      'issuerPurposes': nullable(arr(rc('purposeCode'), uniqueItems=True)),
                      'usePolicy': False, 'permittedPurposes': False})
        props['record']['properties']['deprecated'] = False
        if operation == 'create':
            props['schema'] = {'const': entry_schema}
        else:
            props['assertion']['properties'].update({'permittedPurposes': False, 'basis': rc('basis')})
        declaration = {'properties': {'declarationType': {'const': 'issuer-attested'}}}
        if operation == 'create':
            declaration['required'] = ['declarationType']
        req.setdefault('allOf', []).append({
            'if': {'required': ['issuerPurposes']},
            'then': {'properties': {'assertion': declaration}}})
        req['$comment'] += ' Policy inputs follow 4.2.6; omitted revision declaration type and all current authority are checked by the provider.'
    withdrawal = schemas['operations/withdraw-request']['properties']
    withdrawal['record'] = obj({'deprecated': False})
    for field in ('permittedPurposes', 'usePolicy', 'narrowPurposes', 'issuerPurposes'):
        withdrawal[field] = False
    for field in ('assertion', 'classification'):
        withdrawal[field] = obj({'permittedPurposes': False})
    schema('policy-rule-view', 'HCP policy rule view',
        'The complete authorized view of one rule. No content or other-controller state.',
        obj({'version': {'type': 'integer', 'minimum': 1},
             'latestVersion': {'type': 'integer', 'minimum': 1},
             'rule': nullable(c('purposeRule')), 'ruleToken': c('ruleToken')},
            ['version', 'latestVersion', 'rule', 'ruleToken'], additionalProperties=False), '5.2.9, 5.4.4')
    for kind in ('issuer', 'principal'):
        sec = '5.2.9' if kind == 'issuer' else '5.4.4'
        # Accept full Core requests and HTTP body/query subsets, where the required
        # target is supplied in the path, as for existing entry operation schemas.
        target = {'ref': S} if kind == 'issuer' else {'entryId': rc('urnUuid')}
        fields = dict(target, version={'type': 'integer', 'minimum': 1})
        needed = []
        if kind == 'issuer':
            fields['purpose'] = rc('purposeCode'); needed.append('purpose')
        op(kind + '-policy-read-request', kind.title() + ' policy read request', sec,
           obj(fields, needed, additionalProperties=False))
        op(kind + '-policy-read-result', kind.title() + ' policy read result', sec, r('policy-rule-view'))
        fields = dict(fields, rule={'const': kind},
            expectedVersion={'type': 'integer', 'minimum': 1}, expectedRuleToken=rc('ruleToken'),
            permittedPurposes=(arr(rc('purposeCode'), uniqueItems=True) if kind == 'issuer'
                               else nullable(arr(rc('purposeCode'), uniqueItems=True))))
        op(kind + '-policy-update-request', kind.title() + ' policy update request', sec,
           obj(fields, needed + ['version', 'rule', 'expectedVersion', 'expectedRuleToken', 'permittedPurposes'],
               additionalProperties=False))
        result = r('policy-rule-view')
        op(kind + '-policy-update-result', kind.title() + ' policy update result', sec,
           write_result(result) if kind == 'issuer' else result)
    # Import accepts an envelope for per-entry processing, including rejected/converted
    # entries. The emitted export schema continues to validate complete current entries.
    schemas['export']['properties']['entries'] = arr(ref('entry'))
    schemas['export']['properties']['versions'] = arr(ref('entry'))
    import_document = copy.deepcopy(schemas['export'])
    for field in ('$schema', '$id', 'title', 'description'):
        import_document.pop(field, None)
    import_document['properties']['entries'] = arr({'type': 'object'})
    import_document['properties']['versions'] = arr({'type': 'object'})
    schema('import-document', 'HCP import document',
        'Incoming export envelope; entry schemas and restrictions are checked per entry, never silently dropped.',
        import_document, '5.4.3')
    schemas['operations/import-request']['properties']['export'] = r('import-document')
    schemas['discovery']['properties']['hcp_version'] = {'const': contract_version}
    schemas['audit-event'].setdefault('allOf', []).append({
        'if': {'properties': {'eventType': {'const': 'context.restricted'}}, 'required': ['eventType']},
        'then': {'required': ['data'], 'properties': {'data': obj({
            'version': {'type': 'integer', 'minimum': 1}, 'rule': {'enum': ['principal', 'issuer']},
            'from': nullable(purpose_list), 'to': nullable(purpose_list)}, ['from', 'to'],
            allOf=[{'if': {'anyOf': [{'required': ['version']}, {'required': ['rule']}]},
                    'then': {'required': ['version', 'rule']}}],
            **{'$comment': 'The from/to-only shape is retained pre-amendment history. New amended events MUST contain both version and rule (8.2); this read/export schema does not authorize new legacy-shaped events.'})}}})
    schemas['audit-event']['allOf'].append({
        'if': {'properties': {'eventType': {'enum': ['context.created', 'context.revised']}}, 'required': ['eventType']},
        'then': {'properties': {'data': obj({'supersedes': arr(c('urnUuid'), minItems=1, uniqueItems=True)})}}})
    # The stored event and the authorized delegate summary share the read/export
    # artifact. A summary is never an allowed substitute for a new audit append.
    audit = schemas['audit-event']
    metadata = {k: v for k, v in audit.items() if k.startswith('$') or k in ('title', 'description')}
    stored_event = {k: v for k, v in audit.items() if k not in metadata}
    delegate_summary = obj({
        'eventType': S, 'timestamp': DT,
        'participants': obj({'initiator': obj({'role': c('role'), 'id': S}, ['role', 'id'], additionalProperties=False),
                             'clientOperator': obj({'id': S}, ['id'], additionalProperties=False)},
                            ['initiator'], additionalProperties=False),
        'categories': arr(c('category')), 'purpose': nullable(c('purposeCode'))},
        ['eventType', 'timestamp', 'participants'], additionalProperties=False,
        description='Authorized active-delegate disclosure summary only (17.7); never a newly recorded audit event.')
    former_summary = obj({
        'eventType': S, 'timestamp': DT,
        'client': obj({'id': S, 'operator': obj({'id': S}, ['id'], additionalProperties=False)},
                      ['id', 'operator'], additionalProperties=False),
        'categories': arr(c('category')), 'purpose': nullable(c('purposeCode'))},
        ['eventType', 'timestamp'], additionalProperties=False,
        description='Authorized former-delegate read/export summary (17.7), using the event-time grant client, not the initiator. Client omission is only for retained older history whose binding cannot be established; new events must retain the binding. Never a newly recorded event.')
    audit.clear()
    audit.update(metadata)
    audit['$defs'] = {'storedEvent': stored_event, 'delegateSummary': delegate_summary,
                      'formerDelegateSummary': former_summary}
    audit['anyOf'] = [{'$ref': '#/$defs/' + name} for name in audit['$defs']]

# Draft 4 F1 schema fixes. Each states in the schema a limit the text already sets.
if D4:
    # #8: the read-audit window (8.4) and the Health Context Profile's status interval (16.2).
    discovery = schemas['discovery']
    discovery['properties']['audit_durability']['properties']['bounded']['properties']['context.read']['maximum'] = 10000
    discovery['allOf'].append({'if': {'properties': {'conformsTo': {'contains': {'const': 'https://hcp.example/spec/profiles/health-context/2.0'}}}},
                               'then': {'properties': {'credential_status_interval': {'maximum': 3600}}}})
    # #13: a sub-delegate cannot delegate further (17.10); an absent mayDelegate means false (17.2).
    schemas['delegation'].setdefault('allOf', []).append({
        'if': {'properties': {'basis': {'properties': {'method': {'const': 'delegated'}}, 'required': ['method']}}, 'required': ['basis']},
        'then': {'properties': {'mayDelegate': {'const': False}}}})
    # #16: a proposal carried on revise has the shape it has on create (4.7.4). basis is already defined above.
    create_rel = schemas['operations/create-request']['properties']['record']['properties']['relationships']['items']['properties']
    revise_rel = schemas['operations/revise-request']['properties']['record']['properties']['relationships']['items']['properties']
    revise_rel['proposal'] = copy.deepcopy(create_rel['proposal'])

# Draft 4 batch 2: audit log, disclosure summary and result shapes (#35, #43, #59, #60, #61, #62).
if D4:
    nullable_cursor = nullable({'type': 'string', 'minLength': 1})
    # #61: the request a grant answered (6.1.5).
    schemas['grant']['properties']['requestId'] = {'type': 'string', 'minLength': 1,
        'description': 'The identifier of the request the grant answered, where that request carried one (6.1.5).'}
    # #60: read own grant carries its directives; hard deletion has its own result; withdrawal's hardDeleted is false.
    op('read-own-grant-result', 'Read own grant result', '5.2.6, 9.4.6',
       obj({'grant': r('grant'), 'directives': arr(r('delivered-directive'))}, ['grant', 'directives']))
    schemas['operations/withdraw-result']['anyOf'][0]['properties']['hardDeleted'] = {
        'const': False, 'description': 'On a withdrawal, false; absent means false (5.2.5).'}
    op('hard-delete-result', 'Hard delete result', '5.4.2, 9.4.5',
       obj({'entryId': rc('urnUuid'), 'hardDeleted': {'const': True}, 'timestamp': TS, 'status': False},
           ['entryId', 'hardDeleted', 'timestamp']))
    # #43: the notice outcome for each grant; no client-level outcome.
    summary = schemas['operations/disclosure-summary-result']['properties']['clients']['items']
    grant_item = summary['properties']['grants']['items']
    grant_item['properties']['notification'] = {'enum': ['pending', 'delivered', 'abandoned', 'none']}
    grant_item['required'].append('notification')
    del summary['properties']['notification']
    summary['required'].remove('notification')
    # #43: each disclosed item records the categories at disclosure (8.2). Optional, for history recorded earlier.
    stored = schemas['audit-event']['$defs']['storedEvent']
    stored['properties']['disclosed']['items']['properties']['categories'] = arr(c('category'), minItems=1)
    # #61, #35: list results.
    op('audit-read-result', 'Audit log read result', '8.3, 9.4.7, 9.5',
       obj({'events': arr(r('audit-event')), 'nextCursor': nullable_cursor}, ['events']))
    op('grants-list-result', 'Grant list result', '6.1.5, 9.4.6, 9.5',
       obj({'grants': arr(r('grant')), 'nextCursor': nullable_cursor}, ['grants']))
    schemas['operations/disclosure-summary-result']['properties']['nextCursor'] = nullable_cursor
    # #62: an empty categories list in a query is invalid; export options are always written.
    schemas['operations/query-request']['properties']['categories']['minItems'] = 1
    ex_opts = schemas['export']['properties']['options']
    ex_opts['required'] = ['excludeDeleted', 'includeVersions', 'includeAudit']
    schemas['export']['required'].append('options')

# Draft 4 batch 3: import and export (#19, #21, #24, #26, #63).
if D4:
    IMPORT_REASONS = {
        'skipped': ['duplicate', 'held-newer', 'deleted-not-carried'],
        'rejected': ['held-different', 'history-not-held', 'policy-different', 'status-different', 'schema-not-accepted',
                     'restriction-not-supported', 'invalid-entry', 'credential-invalid', 'category-unmapped',
                     'subject-not-associated', 'out-of-scope']}
    version_number = {'type': 'integer', 'minimum': 1}
    req = schemas['operations/import-request']
    req['properties']['subjects'] = arr({'type': 'string', 'minLength': 1}, minItems=1, uniqueItems=True,
        description='The subject identifiers the Context Subject associated with themselves (5.4.3). Required for a non-dry-run import.')
    req.setdefault('allOf', []).append({'if': {'not': {'properties': {'dryRun': {'const': True}}, 'required': ['dryRun']}},
                                        'then': {'required': ['subjects']}})
    result = schemas['operations/import-result']['anyOf'][0]
    outcome = result['properties']['outcomes']['items']
    outcome['properties'].update({
        'reason': {'enum': IMPORT_REASONS['skipped'] + IMPORT_REASONS['rejected']},
        'detail': {'type': 'string'}, 'heldVersion': version_number, 'incomingVersion': version_number})
    outcome['allOf'] = [{'if': {'properties': {'outcome': {'const': kind}}, 'required': ['outcome']},
                         'then': {'required': ['reason'], 'properties': {'reason': {'enum': reasons}}}}
                        for kind, reasons in IMPORT_REASONS.items()] + [
                        {'if': {'properties': {'outcome': {'enum': ['imported', 'converted']}}, 'required': ['outcome']},
                         'then': {'not': {'required': ['reason']}}}]
    not_applied = result['properties']['notApplied']
    not_applied['items']['properties']['reason'] = {'enum': ['out-of-scope', 'category-mapped']}
    not_applied['description'] = 'Each standing rule or directive in the export that was not applied (5.4.3, 17.4).'
    result['properties']['subjects'] = arr({'type': 'string', 'minLength': 1}, uniqueItems=True)
    result['properties']['auditKept'] = {'type': 'boolean'}
    schemas['discovery']['properties']['max_document_bytes'] = {'type': 'integer', 'minimum': 1}

# Draft 4 batch 4: governance attestations (#76, #77, #78).
if D4:
    schemas['common']['$defs']['governanceRecord'] = obj({
        'id': {'type': 'string', 'minLength': 1}, 'scheme': URI,
        'verification': {'enum': ['self-declared', 'independently-verified']},
        'actsFor': {'enum': ['context-subject', 'requesting-party', 'organization']}},
        ['id', 'scheme', 'verification', 'actsFor'],
        description='A governance attestation in force, as recorded on a grant or an audit event (6.5.5).')
    schema('governance-attestation', 'HCP governance attestation',
           'A Verifiable Credential stating that a Client Operator or Provider Operator is bound under a governance scheme.', {
        'type': 'object',
        'properties': {
            '@context': arr(S, minItems=1), 'id': {'type': 'string', 'minLength': 1},
            'type': arr(S, allOf=[{'contains': {'const': 'VerifiableCredential'}}, {'contains': {'const': 'HCPGovernanceAttestation'}}]),
            'issuer': {'anyOf': [{'type': 'string', 'minLength': 1}, obj({'id': {'type': 'string', 'minLength': 1}}, ['id'])]},
            'validFrom': DT, 'validUntil': DT,
            'credentialSubject': obj({
                'id': {'type': 'string', 'minLength': 1}, 'role': {'enum': ['client-operator', 'provider-operator']}, 'scheme': URI,
                'verification': {'enum': ['self-declared', 'independently-verified']},
                'actsFor': {'enum': ['context-subject', 'requesting-party', 'organization']}},
                ['id', 'role', 'scheme', 'verification', 'actsFor'],
                allOf=[{'if': {'properties': {'role': {'const': 'client-operator'}}, 'required': ['role']},
                        'then': {'properties': {'actsFor': {'enum': ['context-subject', 'requesting-party']}}}},
                       {'if': {'properties': {'role': {'const': 'provider-operator'}}, 'required': ['role']},
                        'then': {'properties': {'actsFor': {'enum': ['context-subject', 'organization']}}}}]),
            'credentialStatus': {'type': 'object'}, 'proof': {}},
        'required': ['@context', 'type', 'issuer', 'credentialSubject'],
        '$comment': 'Shape only. Whether an attestation is in force (securing, status, operator, recognized scheme, validity) is established as 6.5.3 sets out.'}, '6.5.1')
    gov_list = arr(c('governanceRecord'))
    schemas['grant']['properties']['client']['properties']['governance'] = gov_list
    # #56: the operators of the client's processors (3.12), shown at approval.
    schemas['grant']['properties']['client']['properties']['processors'] = arr(c('named'), minItems=1,
        description='The operators of the processors the client may use under this grant (3.12, 6.1.5).')
    rule = schemas['standing-rule']
    rule['properties']['governance'] = obj({'schemes': arr(URI, minItems=1, uniqueItems=True), 'verification': {'const': 'independently-verified'}},
                                           ['schemes'], additionalProperties=False)
    rule['anyOf'] = [{'required': ['operators']}, {'required': ['requires']}, {'required': ['governance']}]
    stored = schemas['audit-event']['$defs']['storedEvent']
    stored['properties']['participants']['properties']['clientOperator']['properties']['governance'] = gov_list
    disc = schemas['discovery']['properties']
    disc['governance_attestations'] = obj({'schemes': arr(obj({'id': URI, 'name': {'type': 'string', 'minLength': 1}}, ['id', 'name']), minItems=1)},
                                          ['schemes'])
    disc['provider_operator'] = obj({'id': S, 'name': S, 'governance': arr(ref('governance-attestation')),
                                     # #115: the operators of the provider's processors (3.2.4).
                                     'processors': arr(c('named'), minItems=1)}, ['id', 'name'])
    schemas['operations/import-result']['anyOf'][0]['properties']['notApplied']['items']['properties']['reason']['enum'].append('not-evaluable')

# Draft 4, Turn.io's review (#122): a Management Client receives the entry, not a disclosure, and has no useUntil (8.2).
if D4:
    stored = schemas['audit-event']['$defs']['storedEvent']
    stored['properties']['disclosed']['items']['required'].remove('useUntil')
    stored.setdefault('allOf', []).append({
        'if': {'not': {'properties': {'participants': {'properties': {'initiator': {'properties': {'role': {'const': 'management-client'}}}}}}}},
        'then': {'properties': {'disclosed': {'items': {'required': ['useUntil']}}}},
        '$comment': 'A new Management Client event omits useUntil (8.2). It is not forbidden, because history recorded under an earlier draft may carry it.'})

# Draft 4 (#17): the EnvelopedVerifiableCredential form (14.2, 14.5). What it secures is inside the data URL, out of a schema's reach.
if D4:
    common = schemas['common']['$defs']
    ENVELOPED = 'EnvelopedVerifiableCredential'
    is_enveloped = {'properties': {'type': {'anyOf': [{'const': ENVELOPED}, {'type': 'array', 'contains': {'const': ENVELOPED}}]}}, 'required': ['type']}
    vc_context = 'https://www.w3.org/ns/credentials/v2'
    common['envelopedCredential'] = obj({
        '@context': {'anyOf': [{'const': vc_context}, {'type': 'array', 'contains': {'const': vc_context}}]},
        'type': {'anyOf': [{'const': ENVELOPED}, {'type': 'array', 'contains': {'const': ENVELOPED}}]},
        'id': {'type': 'string', 'pattern': '^data:[^,]+,.+$'}}, ['@context', 'type', 'id'],
        description='An enveloped credential (14.2): `id` is a data URL containing the secured credential. The schema checks the wrapper only. The proof, issuer, subject and dates inside are verified as 14.6 sets out.')
    plain = common['credential']
    common['credential'] = {'description': plain.pop('description'), 'if': is_enveloped, 'then': c('envelopedCredential'), 'else': plain}
    # A governance attestation is secured the same way (6.5.3), so discovery may publish one enveloped.
    disc_gov = schemas['discovery']['properties']['provider_operator']['properties']['governance']
    disc_gov['items'] = {'if': is_enveloped, 'then': c('envelopedCredential'), 'else': disc_gov['items']}

# Draft 4 conformance and discovery batch (#70, #105).
IMPLEMENTS = ['query', 'get-entry', 'create', 'revise', 'withdraw', 'read-own-grant', 'relinquish-own-grant', 'report-sharing', 'issuer-policy',
              'list-grants', 'revoke-grant', 'read-audit-log', 'read-disclosure-summary', 'export', 'import', 'hard-delete', 'confirm-entry',
              'keep-both', 'decline-proposal', 'change-categories', 'principal-policy', 'standing-rules', 'directives', 'delegations']
if D4:
    discovery = schemas['discovery']
    discovery['properties']['status'] = {'const': 'development'}
    discovery['properties']['implements'] = arr({'enum': IMPLEMENTS}, minItems=1, uniqueItems=True)
    discovery['properties']['conformsTo'].pop('minItems')
    # #105: each binding listed is claimed, and each binding claimed is listed (19.3).
    agree = []
    for binding in ('http', 'mcp'):
        claimed = {'contains': {'const': f'https://hcp.example/spec/bindings/{binding}/2.0'}}
        agree.append({'if': {'properties': {'bindings': {'contains': {'const': binding}}}},
                      'then': {'properties': {'conformsTo': claimed}},
                      'else': {'properties': {'conformsTo': {'not': claimed}}}})
    # #70: a provider in development claims nothing, and gives only the members that apply (19.5).
    claiming = {'required': discovery['required'], 'properties': {'implements': False, 'conformsTo': {'minItems': 1}},
                'allOf': discovery['allOf'] + agree}
    discovery['required'] = ['hcp_version', 'provider', 'provider_operator', 'conformsTo', 'bindings']
    discovery['allOf'] = [{'if': {'required': ['status']},
                           'then': {'required': ['implements'], 'properties': {'conformsTo': {'maxItems': 0}}},
                           'else': claiming}]

# Draft 4 grants batch (#96): the provider's maximum on a grant's entry ceiling.
if D4:
    schemas['discovery']['properties']['max_grant_entries'] = {'type': 'integer', 'minimum': 1}

for name, s in schemas.items():
    p = os.path.join(OUT, name + '.json'); os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(s, open(p, 'w'), indent=2, ensure_ascii=False); open(p, 'a').write('\n')
print(f'wrote {len(schemas)} schemas to {OUT}')
