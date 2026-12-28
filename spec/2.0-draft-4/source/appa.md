
# Appendix A. Registries and Published Artifacts

This appendix records the registries and published artifacts this specification depends on. Only the registries are normative (1.1).

## A.1 Registries

Δ CHANGED (v2-draft-4) --- HTTP-only problem types, amended entry identifiers and the policy action (#49, #38). Category registry version 2, and the `grant.narrowed` audit event type (#46). The `conflict.proposalDeclined` audit event type (#64).

Each registry lists the values defined in this draft. The meaning of each value is defined in the section cited, and that definition governs. Until registries are published separately, this table is the registry.

| Registry | Values | Defined in | Open to new values |
|------------------------------|------------------------------------------------------------------|--------------|------------------------------|
| Conformance identifiers | One per Part, as listed | 1.7 | By later versions of this specification |
| Categories | Version 2: `general_preferences`, `goals_and_constraints`, `health_context`, `education_learner_profile`, `work_context`, `shopping_preferences`, `purchase_history`, `values_and_ethics`, `location_context`, `coordination_context`. Version 1 had `purchase_history_preferences` in place of `shopping_preferences` and `purchase_history`; version 2 maps it to `purchase_history` | 4.5 | By a new version of the category registry, versioned separately (4.5). Custom categories are URIs and are not portable |
| Declaration types | `person-declared`, `model-inferred`, `issuer-attested` | 4.4 | No |
| Entry status | `active`, `deprecated`, `conflicted`, `expired`, `revoked`, `suspended`, `deleted` | 4.2, 4.2.4 | No |
| Entry schemas | `https://hcp.example/spec/entry/2.0-draft-4` | 4.2, 4.3 | By later versions of this specification |
| Export schemas | `https://hcp.example/spec/export/2.0` | 5.4.1 | By later versions of this specification |
| Content profiles | The General Context Profile (11) and VC Evidence Profile (14) identifiers | 4.2 | Yes, as URIs |
| Evidence roles | `content`, `supports` | 4.2.2 | No |
| Evidence types | `verifiable-credential` | 4.2.2 | Yes |
| Verification results | `verified`, `failed` | 4.2.2 | No |
| Credential status mechanisms | `BitstringStatusListEntry` | 14.7 | By later versions of this specification |
| Relationship types | `derivedFrom`, `supersedes`, `contradicts`, `duplicates` | 4.2.3 | No |
| Directive actions | `share`, `sign`, `transact` | 6.4 | Yes, as URIs |
| Directive effects | `deny`, `ask-first`, `permit` | 6.4 | No |
| Client conformance claims | `https://hcp.example/spec/clients/directives/2.0` | 1.7, 18.1 | By later versions of this specification |
| Proposal acts | `reject`, `accept`, `supersede` | 4.7.4 | No |
| Proposal considerations | `basis`, `declarationType`, `standing`, `permittedPurposes`, `recency`, `confidence` | 4.7.4 | Yes |
| Basis kinds | `conversation`, `document`, `observation`, `assessment`, `entries` | 4.2.5 | Yes |
| Grant actions | `read`, `write`, `provenance`, `policy` | 6.1.5 | By later versions of this specification |
| Asserter assurance | `unverified`, `authenticated`, `cryptographically-verified` | 3.6 | No |
| Confirmation dispositions | `confirmed`, `rejected` | 3.8 | No |
| Relevance methods | `lexical`, `semantic`, `llm`, `none` | 7.3 | Yes |
| Audit event types | The event types in 8.1 | 8.1 | No |
| Audit integrity levels | `append-only`, `hash-chained`, `signed-checkpoints`, `anchored` | 8.7 | No |
| Security event types | `https://hcp.example/spec/events/grant-revoked` | 9.9 | By later versions of this specification |
| Initiator roles | `management-client`, `context-client`, `authorization-service`, `hcp-provider` | 3.9 | No |
| Core error codes | `malformed-request`, `invalid-token`, `scope-denied`, `idempotency-conflict`, `version-conflict`, `credential-invalid`, `subject-unavailable`, `rate-limited`, `unsupported-version` | 5.5 | No |
| HTTP-only problem types | `idempotency-unresolved` | 9.6, 9.7 | By later versions of this specification |
| VC securing mechanisms | `eddsa-rdfc-2022`, `ecdsa-sd-2023`, `vc-jose-cose` | 14.5, 19 | By later versions of this specification |
| Conflict detection methods | No values registered; providers declare their own | 15.2, 19 | Yes |
| Authorization detail types | `https://hcp.example/spec/authorization/context-access` | 6.1.5, 13.3 | By later versions of this specification |
| Standing rule effects | `deny` | 6.3 | By later versions of this specification |
| Delegation relationships | `parent-or-guardian`, `legal-guardian`, `attorney-in-fact`, `caregiver` | 17.2 | Yes, as URIs |
| Delegation basis methods | `appointed`, `attested`, `evidence`, `delegated`, `unspecified` | 17.3 | No |
| Storage postures | `server`, `e2e` | 4.8, 19 | No |
| Attestation authorization kinds | `authorization-credential`, `arrangement` | 3.7, 14.10 | No |
| Delegation end reasons | `majority`, `expiry`, `basis-ended`, `relinquished`, `ended-by-subject`, `parent-ended`, `ended-by-delegate` | 17.6 | No |
| Purpose codes | None registered; any absolute URI, including codes defined by other specifications | 6.1.5.2 | Yes |
| Bindings | `http`, `mcp` | 1.5, 19 | By later versions of this specification |
| MCP extension identifier | `example.hcp/hcp` | 10.2 | Changes with the permanent namespace |

No vocabulary is registered for `classification.dimension` (4.2), `record.metadata` (4.2), the keys of a narrowed grant's `narrowedTo` (6.1.5.1), or `subject.relationship` (11.3). Each is a candidate for a later registry (P1).

## A.2 Published Artifacts

Δ CHANGED (v2-draft-4) --- Draft 4 schema identifiers and completion-only results; policy operations, import envelopes and the distinct stored-event validation target (#49, #38). Results of hard deletion, reading the audit log and listing grants (#60, #61). The governance attestation schema (#76). Requests for keeping both entries and declining a proposal (#64). Refers to independent conformance suites (#65).

Identifiers use the placeholder namespace (1.7). Dates are given in each draft's memo, not here.

| Artifact | Identifier | Needed for | Notes |
|----------------------------|-------------------------------------------|----------------------------------------------|---------------------------------------------------|
| Entry JSON Schema | https://hcp.example/schemas/2.0-draft-4/entry.json | Validating entries (4.1.1, 11.1) | Supports schema validation in a conformance suite (20.1) |
| Core schemas | https://hcp.example/schemas/2.0-draft-4/ | The MCP tools' `inputSchema` and `outputSchema` (10.3) | Schemas for applicable requests and results (5) |
| Audit event, discovery and governance attestation schemas | https://hcp.example/schemas/2.0-draft-4/audit-event.json, .../discovery.json, .../governance-attestation.json | Testing stored audit events and authorized summary views (8.2, 17.7), and the discovery document (19) | Schema alternatives do not establish disclosure authority; available to conformance suites (20.1) |
| Problem-type namespace | https://hcp.example/problems/ | HTTP error responses (9.7) | The type names are normative here and testable without the namespace resolving |
| JSON-LD context | https://hcp.example/contexts/v2 | The `@context` of every entry (4.2) | Not a processing requirement (4.1.1) |
| Conformance identifiers | https://hcp.example/spec/... | Conformance claims (18.1) | Compared as exact strings; need not resolve (1.7) |

**Core schemas.** Schemas for the applicable requests and results of query, get entry, create, revise, withdraw, reading one's own grant, reporting onward sharing, and issuer policy read/update (5.2), and of principal policy read/update, keeping both entries in a conflict, declining a proposal, import, hard deletion, reading the audit log, listing grants, the disclosure summary, and the delegations list (4.7.3, 4.7.4, 5.4.2, 5.4.3, 5.4.4, 8.3, 8.6, 9.4.6, 9.4.7, 9.4.13), plus the entry (4.2, 11, 14), the export and import envelope (5.4.1, 5.4.3), the policy rule view (5.2.9), the disclosure (7.4), the grant (6.1.5), the delegation (17.2), the standing rule (6.3), the directive (6.4), the minimization report (7.5), and the Core error (5.5), with HTTP problem details (9.7). Schemas are written in JSON Schema 2020-12, under a base that names the draft. They are open unless explicitly closed: they admit members this specification does not define, which an HCP Provider preserves (A.3). Where a schema and the text of this specification differ, the text governs.

The completion-only result (5.6, 9.6) is published as `operations/completion-result.json` and referenced by the create, revise, withdraw, issuer policy update and import result schemas. Unlike an ordinary extensible entry, it permits exactly its two fixed members. A result schema alone cannot prove that the operation committed, that the caller is authorized, or that the request permits this alternative: a dry-run import, hard deletion and principal policy update do not. Providers must enforce those operation and release rules separately.

**Audit schemas.** Validate stored audit records, including the Context Subject's full log, against `audit-event.json#/$defs/storedEvent`. The root `audit-event.json` is a union that also accepts the authorized active- and former-delegate summary views in 17.7; those projections are not valid stored records. Schema validation does not establish entitlement to any view.

**JSON-LD context.** The context is published for semantic interoperability. Conformance requires no JSON-LD processing (4.1.1), and a credential in `evidence` does not reference the HCP context (14.2), so no conformance requirement depends on the context resolving. A draft of the key terms, updated for this draft's entry structure:

**Published artifact: the JSON-LD context**

    {
      "@context": {
        "hcp": "https://hcp.example/vocab/v2#",
        "ContextEntry": "hcp:ContextEntry",
        "schema": "hcp:schema",
        "subject": "hcp:subject",
        "content": "hcp:content",
        "profile": "hcp:profile",
        "value": "hcp:value",
        "assertion": "hcp:assertion",
        "classification": "hcp:classification",
        "evidence": "hcp:evidence",
        "role": "hcp:role",
        "credential": "hcp:credential",
        "verification": "hcp:verification",
        "record": "hcp:record",
        "declarationType": "hcp:declarationType",
        "categories": "hcp:categories",
        "basis": "hcp:basis",
        "usePolicy": "hcp:usePolicy",
        "principal": "hcp:principal",
        "issuer": "hcp:issuer",
        "permittedPurposes": "hcp:permittedPurposes",
        "dimension": "hcp:dimension",
        "confidence": "hcp:confidence",
        "validUntil": "hcp:validUntil",
        "relationship": "hcp:relationship",
        "provenance": "hcp:provenance",
        "assertedBy": "hcp:assertedBy",
        "assurance": "hcp:assurance",
        "via": "hcp:via",
        "kind": "hcp:kind",
        "assertedAt": "hcp:assertedAt",
        "source": "hcp:source",
        "submittedByClient": "hcp:submittedByClient",
        "authorizedUnder": "hcp:authorizedUnder",
        "recordedByProvider": "hcp:recordedByProvider",
        "recordedAt": "hcp:recordedAt",
        "confirmations": "hcp:confirmations",
        "relationships": "hcp:relationships",
        "proposal": "hcp:proposal",
        "conversion": "hcp:conversion",
        "minimization": "hcp:minimization",
        "retrievalId": "hcp:retrievalId",
        "status": "hcp:status",
        "conflicted": "hcp:conflicted",
        "ContextExport": "hcp:ContextExport",
        "exportedBy": "hcp:exportedBy",
        "exportedAt": "hcp:exportedAt",
        "entries": "hcp:entries",
        "versions": "hcp:versions",
        "rules": "hcp:rules",
        "audit": "hcp:audit"
      }
    }

`capturedBy` and `userVerified` are removed (3.5). `credentialType`, `NLPreference`, `VerifiablePreference`, and `claim` are removed with the tiers (4.2).

The amendment adds Core schemas for issuer/principal policy read and update requests/results. Policy updates use opaque rule-change tokens; issuer update results admit the fixed completion object (5.6). These shape checks do not establish authority, durable commit, token freshness or invalidation.

## A.3 Extension Points

Δ CHANGED (v2-draft-4) --- Policy-specific exceptions to extension preservation (#38). A row for directive actions, which 6.4 cites (#52).

The closed `usePolicy` subtree and retired HCP purpose fields are exceptions to extension preservation (4.2.6). Unknown policy members and retired write fields MUST be rejected, never preserved uninterpreted. MCP rejects retired write aliases even if descriptors omit them. Distinct entry-schema and protocol identifiers plus client checks prevent silent policy loss (9.3, 10.2).

A custom value at any extension point below MUST be an absolute URI under a domain its definer controls. The `hcp-custom:` prefix of v1 is removed. Each extension point states what an implementation does with a value it does not recognize:

| Extension point | Custom values | An unrecognized value | Defined in |
|------------------------------|------------------------------------|------------------------------------------------------------------|------------|
| Category | URI | Rejected on write with invalid request | 4.5 |
| Content profile | URI | Rejected on write with invalid request; an entry already held is preserved and returned as stored | 4.2 |
| Directive action | URI | Read from the directive's `text`; never treated as a permission | 6.4 |
| Entry member not defined by this specification | Member name of the definer's choosing | Preserved and not interpreted, except the closed policy subtree and reserved retired fields | 4.2, 4.2.6 |
| Evidence type | URI | Preserved and not interpreted; never raises assurance | 4.2.2 |
| Grant restriction (`narrowedTo` key) | URI | Rejected at issuance; a provider that cannot enforce it treats the detail as reaching no entry (fails closed) | 6.1.5.1 |
| Purpose code | URI | Accepted; its description is what the person is shown | 6.1.5.2 |
| Relevance method, conflict detection method | Any string | Declarative only; carries no behavior a client relies on | 7.3, 15.2 |

# Appendix B. Recognizing a Governance Scheme (Informative)

Δ NEW (v2-draft-4) --- A procedural test a provider may use when deciding which governance schemes to recognize (#78). From the GliaNet comments on Draft 3 (Richard Whitt, Nov 20, 2026).

This appendix is informative. An HCP Provider that supports governance attestations decides which schemes it recognizes, and lists them in its discovery document (6.5.2, 19.3). HCP endorses no scheme and does not judge what any scheme's duties say. The test below looks only at how a scheme is constituted, so that a provider can apply it in the same way to any scheme.

## B.1 The Test

Δ NEW (v2-draft-4) --- The test (#78).

A scheme passes where:

1. **Its duties are published,** in a form a person can read and in a form a machine can read.
2. **A legal entity owes them.** The scheme names an entity that owes those duties to the Context Subject, under a contract or a direct undertaking.
3. **Conduct is checked over time.** The scheme provides for independent verification of that entity's conduct over a stated period, with revocation that a provider can check (14.7).

## B.2 Using the Test

Δ NEW (v2-draft-4) --- What the test does and does not settle (#78).

- A provider may recognize a scheme that does not pass, and may decline one that does. The test is a way of explaining the decision, not a condition of conformance.
- The test says nothing about whether a particular operator keeps its duties. That is the scheme's work, and the attestation's `verification` says only whether someone other than the operator issued it (6.5.1).
- A scheme that passes can still be weak in substance. A person who relies on a scheme is better served by reading its published duties than by the fact that a provider recognizes it.
