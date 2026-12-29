> **DRAFT — Not for distribution.** Human Context Protocol (HCP) v2, Draft Specification, version 2.0-draft-4. Pages: [Introduction](introduction.md) · [Specification](specification.md) · [Guides](guides.md) · [Path to v2 Final](path-to-v2-final.md)

# Specification

This page is the normative specification. Section 1 says how it is organized and Section 2 maps its terms. Parts I to IV state its requirements, Part V explains what it protects against, Appendix A holds its registries, and the References list the standards it cites.

# 1. About This Specification

This section describes how the specification is organized and sets the rules that bindings, profiles, and Implementation Guides must follow. Its rules govern how this specification and its extensions are written. Requirements on implementations that it summarizes are stated, and claimed, in the Parts it cites.

## 1.1 Parts

HCP is published in four pages: the Introduction, the Specification, the Guides, and the Path to v2 Final. The Specification is divided into Parts. Each Part can later become a separate document without changing its content or its conformance identifier ([1.7](#17-conformance-identifiers)).

| Part | Contents | Normative | Claimable |
|------------------|------------------------------------------------------------------|-----------|-----------|
| Introduction page | Purpose, HCP in brief, roles, worked use cases, scope, related work, acknowledgments (I1–I12) | No | No |
| Specification §1 | This section | Yes, for authors of bindings, profiles, and guides | No |
| Specification §2 | Terms, by building block, and HCP's terms beside OAuth's ([2](#2-terms)) | No | No |
| I — Core | Actors and provenance, data model, operations and errors, authorization, disclosure and minimization, audit (3–8) | Yes | Yes |
| II — Bindings | HTTP Binding ([9](#9-http-binding)), MCP Binding ([10](#10-mcp-binding)) | Yes | Each binding |
| III — Profiles | General Context, First-Party Authorization, OAuth Interop, VC Evidence, Memory Manager, Health Context, Education Context, Delegated Authorization (11–17) | Yes | Each profile |
| IV — Conformance | Conformance claims and packages, discovery document, conformance testing (18–20) | Yes | No |
| V — Security and Privacy Considerations | What HCP protects against and what it leaves to others ([21](#21-security-and-privacy-considerations)) | No | No |
| Appendix A | Registries and published artifacts (A.1–A.3) | Registries only | No |
| References | The standards this specification cites, normative and informative | No | No |
| Guides page | Pilot onboarding, education, health, authorization interaction patterns, deployment patterns, carrying HCP as Trust Task documents (G1–G6) | No | No |
| Path to v2 Final page | Roadmap, changes from v1, changelog (P1–P3) | No | No |

## 1.2 Layers

**Core** defines what is true regardless of how HCP is carried: the actors, the data model, the operations and their results, lifecycle, authorization semantics, disclosure and minimization, audit semantics, and the error taxonomy. Every implementation claiming any HCP conformance conforms to Core (Part I).

**A Binding** carries Core operations and representations over a specific protocol. It defines framing, operation names, protocol metadata, how authorization evidence is carried, response representation, and the mapping of Core errors. A binding MUST preserve the semantics Core defines and MUST NOT redefine the meaning of a Core operation or field.

**A Profile** adds stricter rules for a domain, a security posture, an evidence type, or a deployment pattern. A profile MAY make optional Core behavior mandatory, MAY narrow the choices Core permits, and MAY define additional fields through the extension mechanism. A profile MUST NOT weaken or contradict a Core requirement, and MUST NOT redefine the meaning of a Core operation or field. Core MAY require a profile of any implementation that does a stated thing; the Memory Manager Profile ([15](#15-memory-manager-profile)) and the Health and Education Context Profiles ([16](#16-health-and-education-context-profiles)) are required in this way.

**An Implementation Guide** assembles Core, bindings, and profiles for a use case and adds examples, recommended packages, deployment practice, and interaction patterns. Implementation Guides are non-normative. A guide that needs a rule MUST cite a profile that states it; a rule stated only in a guide is not a requirement of this specification.

There is one canonical meaning for every HCP operation and object, however many bindings carry it and however many profiles constrain it.

## 1.3 Sorting Requirements

Every requirement in this specification, and every requirement proposed for it, is placed by the following questions, asked in order. The first answer of yes places it.

1. Does the requirement define meaning that must be identical everywhere? → **Core**.
2. Does it name HTTP, MCP, framing, headers, methods, tool names, or protocol-specific errors? → **Binding**.
3. Is it a stricter rule for one domain, security posture, evidence type, or deployment pattern? → **Profile**.
4. Does it describe algorithms, storage, user experience, examples, deployment choices, or recommended practice? → **Implementation Guide**.

Applied to requirements carried over from HCP v1:

| Requirement | Placement |
|------------------------------------------------------------------|------------------------------------------------|
| Content that arrives before a grant authorizing its handling produces no entry, no audit event, and no state visible to a Context Client | Core ([4](#4-data-model)) |
| A conflicted entry is not returned to a Context Client | Core ([4](#4-data-model)) |
| Entries in `health_context` are treated as high-sensitivity | Health Context Profile ([16](#16-health-and-education-context-profiles)) |
| Recording the party who authorized a grant on a minor's behalf | Delegated Authorization Profile ([17](#17-delegated-authorization-profile)) |
| The matching rule and normalization used to detect a conflict | Memory Manager Profile ([15](#15-memory-manager-profile)) |
| Temporary access is the default outcome of authorization | Core ([6](#6-authorization)) |
| Authorization Code with PKCE | OAuth Interop Profile ([13](#13-oauth-interop-profile)) |
| Return status 403 for an unauthorized request | HTTP Binding ([9](#9-http-binding)) |
| Return the Core error not authorized | Core ([5](#5-operations-and-errors)) |
| Education credentials use Open Badges 3.0 | Education Context Profile ([16.4](#164-education-context-profile)) |
| Confirming a grant by voice in two prompts | Implementation Guide ([G4](guides.md#g4-authorization-interaction-patterns)) |

## 1.4 The Interface Boundary

HCP governs behavior at the interface boundary, not internal storage. Core states this as a requirement at the start of Part I. Every requirement in Core, the bindings, and the profiles is therefore written as behavior observable across a binding or in an export. Where a requirement names a field, it names the field as exchanged, not as stored.

## 1.5 Bindings and Transports

A binding carries HCP over another protocol. This specification defines two: the HTTP Binding ([9](#9-http-binding)) and the MCP Binding ([10](#10-mcp-binding)). "Transport" is used only in its MCP sense, for MCP's own stdio and Streamable HTTP transports, which sit beneath the MCP Binding.

Core defines one request schema and one result schema for each operation, and one error taxonomy ([5](#5-operations-and-errors)). Each binding maps them:

- A binding MAY expose a subset of an operation's fields. It MUST NOT give any field a different meaning.
- A restriction on what a caller may do is a Core rule, not a property of a binding's shape. That a client cannot attest without issuer authority follows from Core ([3.7](#37-statements-attributed-to-the-context-subject)), not from the fields an MCP tool happens to accept.
- The HTTP Binding maps Core errors to HTTP status codes and problem types. The MCP Binding maps them to tool execution errors. The mappings are in 9 and 10.

The discovery document declares the bindings an implementation exposes as `"bindings": ["http", "mcp"]` ([19](#19-discovery-document)). This replaces v1's `supported_transports`.

HCP may also be carried by other means, such as Trust Tasks over DIDComm or TSP. Such a carriage is outside both bindings: it claims no binding identifier, and Core applies to it in full. How such a carriage is identified and discovered is later work ([P1.4](path-to-v2-final.md#p14-later)).

## 1.6 Context Plane and Governance Plane

HCP operations fall on one of two planes.

| Plane | Operations | Who may call | Bindings |
|-------------------|------------------------------------------------------------|---------------------------------|---------------------|
| Context | Query, get an entry, create, revise, withdraw (soft delete only); an HCP Client reading or relinquishing its own grant, reporting onward sharing ([3.12](#312-onward-disclosure)), or issuer policy access ([5.2.9](#529-issuer-policy-access); HTTP, not MCP) | Any HCP Client holding a grant that covers the operation ([6](#6-authorization)) | HTTP and MCP |
| Governance | List grants; revoke a grant; read the audit log; read the disclosure summary; export and import; hard delete; confirm or reject an entry ([3.8](#38-confirmation)); keep both entries in a conflict ([4.7.3](#473-resolution)); decline a proposal ([4.7.4](#474-proposals)); change an entry's categories ([4.5](#45-category-vocabulary)); inspect or update its principal rule ([5.4.4](#544-principal-policy-access)); set or remove a standing rule ([6.3](#63-standing-rules)); set or remove a directive ([6.4](#64-directives)) | A Management Client acting for the Authorizing Principal ([3.2.3](#323-hcp-client)) | HTTP; not MCP |

Core restricts governance operations to a Management Client acting for the Authorizing Principal ([6](#6-authorization)). Of this specification's two bindings, the HTTP Binding carries them and the MCP Binding carries none ([10](#10-mcp-binding)). A carriage outside both bindings ([1.5](#15-bindings-and-transports)) may carry them for a Management Client acting for the Authorizing Principal, with every Core rule applying; any other caller receives not authorized ([5.5](#55-errors)). A Management Client can also perform context operations.

The planes divide operations, not events. Operations on both planes produce audit events ([8](#8-audit)); reading the audit log is a governance operation.

A binding is not a modality. The person-facing capabilities required by 18 can be offered through any modality the implementation supports, including natural language in an LLM-mediated interface. Where that interface is an HCP Client, it reaches governance operations as a Management Client over the HTTP Binding. A provider whose only binding is MCP, permitted under the First-Party package ([18](#18-conformance-claims-and-packages)), offers those capabilities through its own person-facing interface rather than through an HCP binding.

Issuer policy access ([5.2.9](#529-issuer-policy-access)) is a context-plane operation under an explicitly approved policy grant, carried, of the two bindings, by HTTP only. A carriage outside both bindings may carry it with every Core rule applying, including the issuer binding 5.2.9 requires. Principal policy access ([5.4.4](#544-principal-policy-access)) remains governance; the issuer action is not an exception to management-only governance ([6.1.9](#619-governance-operations)).

## 1.7 Conformance Identifiers

Core, each binding, and each profile has its own versioned conformance identifier. An implementation states what it conforms to as a `conformsTo` list of these identifiers in its discovery document ([19](#19-discovery-document)). This replaces v1's single `conformance_level`. Because claims name Parts rather than the release package, they remain valid if the Parts are later published separately.

Identifiers in this draft use the placeholder domain hcp.example. The permanent namespace will be fixed before v2 is final; the maintainers hope to secure hcp.me for it. Conformance identifiers are compared as exact strings and need not resolve ([19](#19-discovery-document)), so a later move of the specification's location does not invalidate a claim.

| Specification | Conformance identifier |
|-------------------------------------|--------------------------------------------------------------|
| Core | https://hcp.example/spec/core/2.0 |
| HTTP Binding | https://hcp.example/spec/bindings/http/2.0 |
| MCP Binding | https://hcp.example/spec/bindings/mcp/2.0 |
| General Context Profile | https://hcp.example/spec/profiles/general-context/2.0 |
| First-Party Authorization Profile | https://hcp.example/spec/profiles/first-party-authorization/2.0 |
| OAuth Interop Profile | https://hcp.example/spec/profiles/oauth-interop/2.0 |
| VC Evidence Profile | https://hcp.example/spec/profiles/vc-evidence/2.0 |
| Memory Manager Profile | https://hcp.example/spec/profiles/memory-manager/2.0 |
| Health Context Profile | https://hcp.example/spec/profiles/health-context/2.0 |
| Education Context Profile | https://hcp.example/spec/profiles/education-context/2.0 |
| Delegated Authorization Profile | https://hcp.example/spec/profiles/delegated-authorization/2.0 |
| Directives (client claim) | https://hcp.example/spec/clients/directives/2.0 |

Packages name the combinations most implementations claim. They are defined in 18:

| Package | Comprises | v1 equivalent |
|---------------------|----------------------------------------------------------------------------------|---------------|
| First-Party | Core + General Context + any one binding + First-Party Authorization | Core |
| Provider Interop | Core + General Context + HTTP Binding + OAuth Interop | Interop |
| Agent Interop | Provider Interop + MCP Binding | None |
| VC Evidence | Adds to any package | VC-Extended |

An implementation that accepts HCP Clients operated by anyone other than its own Provider Operator is required to claim Provider Interop ([18](#18-conformance-claims-and-packages)).

Until v2 is final, a draft may break compatibility with the draft before it. Each draft's changes to the wire are listed in its changelog entry ([P3](path-to-v2-final.md#p3-changelog)).

This draft uses protocol version `2.0-draft-4` and entry schema `https://hcp.example/spec/entry/2.0-draft-4`. They distinguish its use-policy semantics from the Draft 3 wire contract, whose protocol version was `2.0`. Family-level conformance identifiers above do not establish support for this draft's contract. Clients MUST select and check it as specified in 9.3 and 10.2.

## 1.8 Requirements Language

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, NOT RECOMMENDED, MAY, and OPTIONAL are to be interpreted as described in BCP 14 (RFC 2119, RFC 8174) when, and only when, they appear in all capitals. Sections and passages marked informative contain no requirements.

## 1.9 Building Blocks

HCP is built from six building blocks. They name what the Specification defines; they do not reorder it.

| Building block | What it defines | Where |
|----------------|------------------------------------------------------------------------|--------|
| Entries | The record of one piece of context: content, assertion, classification, use policy, evidence, and record, with provenance and lifecycle | 3, 4 |
| Grants | The Authorizing Principal's permission for one HCP Client: categories, actions, purposes, duration, and revocation | 6.1, 6.2, 12, 13, 17 |
| Disclosure | What a Context Client receives: minimized, with grant-scoped references and a use-until time | 5.2, 7 |
| Rules | Standing rules the provider enforces across every grant, and directives that clients follow | 6.3, 6.4 |
| Audit | The Context Subject's log of every grant, access and change, and its integrity | 8 |
| Discovery | The document in which an implementation describes what it supports | 19 |

## 1.10 Data Formats

Every time in this specification is a date-time as defined by RFC 3339 (section 5.6): a profile of ISO 8601 that always carries a time zone offset, such as `2026-11-05T20:23:00Z`. Templates write it as `{date-time}`. JSON Schema's `date-time` format, which the published schemas use ([A.2](#a2-published-artifacts)), is the same profile.
# 2. Terms

This section is informative. It is a reader's map: each term is defined in the section it cites, and that section governs. The parties come first, then one table for each building block ([1.9](#19-building-blocks)), then the terms HCP shares with OAuth.

## 2.1 Parties

| Term | Meaning |
|------------------------|------------------------------------------------------------------------|
| Context Subject | The natural person the context is about ([3.2.1](#321-context-subject)) |
| Authorizing Principal | Whoever governs a Context Subject's context and approves grants: the person, or a delegate ([3.2.2](#322-authorizing-principal), [17](#17-delegated-authorization-profile)) |
| Delegate | A person who acts for a Context Subject under a delegation the HCP Provider records ([17.1](#171-scope), [17.2](#172-delegations)) |
| HCP Client | Software that makes HCP requests and holds the grant it acts under; it is the security principal, not any model within it ([3.2.3](#323-hcp-client)) |
| Management Client | An HCP Client acting for the Authorizing Principal; only it may perform governance operations ([3.2.3](#323-hcp-client)) |
| Context Client | An HCP Client acting under a grant for a task; it performs context operations only ([3.2.3](#323-hcp-client)) |
| HCP Provider | The service that holds context, enforces grants and rules, and keeps the audit log ([3.2.4](#324-hcp-provider)) |
| HCP instance | What a provider holds for one Context Subject: entries, grants and audit log ([3.1](#31-roles-entities-and-components)) |
| Authorization Service | Authenticates the Authorizing Principal, presents what is asked, and issues grants ([3.2.5](#325-authorization-service)) |
| Context Asserter | Whoever made the statement an entry records: the person, a model, or an issuer ([3.2.6](#326-context-asserter)) |
| Requesting Party | Whoever the HCP Client is working for in a task ([3.2.7](#327-requesting-party)) |
| Client Operator, Provider Operator | The organizations accountable for an HCP Client and for an HCP Provider ([3.2.8](#328-client-operator-and-provider-operator)) |
| Trust domain | Components the Context Subject controls, which read content when storage is end-to-end encrypted ([4.8](#48-encrypted-storage)) |

## 2.2 Entries

| Term | Meaning |
|------------------------|------------------------------------------------------------------------|
| Entry | One piece of context about a Context Subject: `content`, `assertion`, `classification`, `usePolicy`, `evidence` and `record` ([4.2](#42-entry)) |
| Declaration type | Whether the Context Subject stated the content, a model inferred it, or an issuer attested to it ([4.4](#44-declaration-types)) |
| Basis | What an assertion was drawn from: a conversation, a document, an observation, an assessment, or other entries ([4.2.5](#425-basis)) |
| Confidence | A model's estimate for an inference, required only for `model-inferred` entries ([4.4](#44-declaration-types)) |
| Category | A kind of context, registered or custom, that grants and rules name; an entry may be in several ([4.5](#45-category-vocabulary)) |
| Sensitivity | Low, Medium or High, the default each category carries ([4.5](#45-category-vocabulary)) |
| Use policy | A version's principal and issuer rules, which restrict disclosure purposes and have separate administration authority ([4.2.6](#426-use-policy-and-permitted-purposes)) |
| Permitted purposes | The purposes allowed by the applicable use-policy rules; they restrict, and never grant, disclosure authority ([4.2.6](#426-use-policy-and-permitted-purposes), [7.4](#74-disclosures-to-context-clients)) |
| Evidence | Items that make up or support an entry, such as a verifiable credential ([4.2.2](#422-evidence), [14](#14-vc-evidence-profile)) |
| Provenance | Who asserted, submitted and confirmed each version of an entry ([3.5](#35-provenance-layers), [4.2](#42-entry)) |
| Assurance | How strongly the HCP Provider established who the Context Asserter was ([3.6](#36-asserter-assurance)) |
| Confirmation | The Context Subject's confirming or rejecting what was attributed to them or inferred about them ([3.8](#38-confirmation)) |
| Status | Where an entry stands in its lifecycle: `active`, `deprecated`, `conflicted`, `expired`, `revoked`, `suspended` or `deleted` ([4.2.4](#424-status)) |
| Conflict | Two entries about the same thing that cannot both hold; standing decides which prevails ([4.7](#47-conflicts)) |
| Proposal | A client's suggested resolution of a conflict, which only the Authorizing Principal can act on ([4.7.4](#474-proposals)) |
| Storage posture | `server`, or `e2e` where the provider cannot read entry content ([4.8](#48-encrypted-storage), [A.1](#a1-registries)) |

## 2.3 Grants

| Term | Meaning |
|------------------------|------------------------------------------------------------------------|
| Grant | The Authorizing Principal's permission for one HCP Client: what it may do, with which categories, for which purposes, until when ([6.1](#61-grant-model), [6.1.5](#615-grant-representation)) |
| Authorization detail | One element of a grant's `access`: categories, actions, purposes, and any narrowing or onward sharing ([6.1.5](#615-grant-representation)) |
| Action | `read`, `write` or `provenance` ([6.1.5](#615-grant-representation)) |
| Purpose | A code naming what context may be used for; a grant names its purposes ([6.1.5.2](#6152-purposes)) |
| Temporary grant, persistent grant | A grant that ends at an absolute expiry fixed when it is approved, at most 24 hours later, and one the Authorizing Principal elected to keep, until they revoke it or until an end date they chose ([6.1.4](#614-grant-distinction-temporary-vs-persistent)) |
| Narrowed grant | A grant whose `narrowedTo` limits it further than its categories ([6.1.5.1](#6151-narrowed-grants)) |
| Onward sharing | The Authorizing Principal's election that a client may tell organizations it deals with what a task needs from Low-sensitivity context ([3.12](#312-onward-disclosure), [6.1.4](#614-grant-distinction-temporary-vs-persistent)) |
| Context operation, governance operation | Operations on context under a grant, and operations that govern the instance, reserved to a Management Client ([1.6](#16-context-plane-and-governance-plane)) |
| Revocation | Ending a grant, and with it everything issued under it ([6.2](#62-revocation)) |
| Legal retention | A copy a client declared it must keep by law, which revocation does not reach ([6.2.5](#625-copies-kept-under-a-legal-obligation)) |
| Delegation | The record that a delegate may act for a Context Subject, on what basis, with what scope, and until when ([17](#17-delegated-authorization-profile)) |

## 2.4 Disclosure

| Term | Meaning |
|------------------------|------------------------------------------------------------------------|
| Disclosure | What a Context Client receives for one entry: only what the grant covers, minimized ([7.4](#74-disclosures-to-context-clients)) |
| `ref` | A reference to a disclosed entry, valid only under the grant it was disclosed under ([7.4](#74-disclosures-to-context-clients)) |
| Use-until | The time after which a client stops using what was disclosed ([7.6](#76-use-until)) |
| Minimization | Limiting a response to the categories, purposes, quantity and relevance a request needs ([7](#7-disclosure-and-minimization)) |
| Relevance method | How the provider orders entries for a query: `lexical`, `semantic`, `llm` or `none` ([7.3](#73-relevance-ordering), [A.1](#a1-registries)) |
| Processor | A service, such as a hosted model, that another organization runs for an HCP Client solely on the client's instructions, under the conditions in 3.12 |
| Onward disclosure | Passing disclosed context on; allowed within the client's own operator and to its processors, and to other organizations only as 3.12 permits ([3.12](#312-onward-disclosure)) |
| Provenance on request | The `provenance` action, under which a client receives an entry's provenance ([7.4.1](#741-provenance-on-request)) |

## 2.5 Rules

| Term | Meaning |
|------------------------|------------------------------------------------------------------------|
| Standing rule | A rule the Authorizing Principal sets once and the HCP Provider enforces across every grant, such as denying a category to an operator ([6.3](#63-standing-rules)) |
| Directive | An instruction about what an agent may do with context, such as signing or passing it on, which clients that claim to follow directives obey ([6.4](#64-directives)) |
| Directive effect | `deny`, `ask-first` or `permit` ([6.4](#64-directives), [A.1](#a1-registries)) |
| Client conformance claim | A claim an HCP Client makes, such as following directives, recorded with its grants ([6.4](#64-directives), [A.1](#a1-registries)) |

## 2.6 Audit

| Term | Meaning |
|------------------------|------------------------------------------------------------------------|
| Audit log | The record of every grant, access and change in an HCP instance, readable by the Authorizing Principal ([8](#8-audit)) |
| Event type | The kind of event a log entry records, from the list in 8.1 ([8.1](#81-required-log-events), [8.2](#82-log-entry-structure)) |
| Disclosure summary | A readable account of who received what, under which grant, and how long they may use it ([8.6](#86-disclosure-summary)) |
| Integrity level | How tamper-evident the log is, from `append-only` to `anchored` ([8.7](#87-integrity), [A.1](#a1-registries)) |
| Controller-side logging | The Provider Operator's own records, kept apart from the Context Subject's log, for obligations that log cannot meet ([8.5](#85-controller-side-logging)) |
| Security event | A signed notification, such as a revocation, pushed to clients ([9.9](#99-revocation-notification-delivery)) |

## 2.7 Discovery

| Term | Meaning |
|------------------------|------------------------------------------------------------------------|
| Discovery document | The document in which an implementation says what it supports and where ([19](#19-discovery-document)) |
| Conformance identifier | The versioned URI of a Part, binding or profile ([1.7](#17-conformance-identifiers)) |
| Conformance claim | The list of identifiers an implementation conforms to, in `conformsTo` ([18](#18-conformance-claims-and-packages), [19](#19-discovery-document)) |
| Package | A combination of claims, such as First-Party, Provider Interop or Agent Interop ([18](#18-conformance-claims-and-packages)) |
| Binding | How operations are carried: the HTTP Binding ([9](#9-http-binding)) or the MCP Binding ([10](#10-mcp-binding)) |
| Profile | A Part III specification that an implementation may claim (11–17) |

## 2.8 HCP Terms and OAuth

3.2.10 maps the roles to OAuth, MCP and the Verifiable Credentials Data Model. This table gives the reason behind each name.

| HCP term | OAuth term | Why the HCP name |
|------------------------|------------------------|------------------------------------------------------------------------|
| HCP Client | Client | HCP also has clients authorized without OAuth, under the First-Party Authorization Profile ([12](#12-first-party-authorization-profile)), and the name keeps the client apart from any model inside it ([3.2.3](#323-hcp-client)) |
| HCP Provider | Resource server | It does more than serve protected resources: it records provenance, enforces standing rules, and keeps the person's audit log ([3.2.4](#324-hcp-provider)) |
| Authorization Service | Authorization server | It is a role, which may be part of the provider; under the OAuth Interop Profile it is the authorization server ([3.2.5](#325-authorization-service), [13](#13-oauth-interop-profile)) |
| Authorizing Principal | Resource owner | A delegate can authorize for another person, so the one who approves and the one the context is about are named separately ([3.2.2](#322-authorizing-principal), [17](#17-delegated-authorization-profile)) |
| Context Subject | Resource owner, usually | The person the context is about stays the subject whoever authorizes ([3.2.1](#321-context-subject)) |
| Grant | Authorization grant, with the consent behind it | An OAuth grant is a credential for obtaining tokens; an HCP grant is the lasting record of what was approved, which governs every token issued under it ([6.1.5](#615-grant-representation)) |
| Authorization detail | Authorization details (RFC 9396) | The same structure; HCP adds purposes, narrowing and onward sharing ([6.1.5](#615-grant-representation)) |
| Category | Scope | Scopes are derived from categories ([6.1.1](#611-scope-naming-convention)); a category also carries a sensitivity and consent rules that a scope string does not ([4.5](#45-category-vocabulary)) |
| Revocation | Token revocation | Revoking a grant ends every token issued under it, and clients are told ([6.2](#62-revocation)) |
| Requesting Party | — | OAuth does not model who a client acts for in a task; the term follows UMA's ([3.2.7](#327-requesting-party)) |
# Part I — Core

Core defines what is true regardless of how HCP is carried. Every implementation claiming any HCP conformance MUST conform to Core.

**The interface boundary.** HCP governs behavior at the interface boundary, not internal storage. An implementation MAY use any storage, indexing, ranking, or processing architecture, provided its behavior as observed across an HCP binding or in an export conforms to this specification. Where entry content is stored end-to-end encrypted, the requirements that need to read it are met within the Context Subject's trust domain ([4.8](#48-encrypted-storage)).

# 3. Actors and Provenance

This section defines who takes part in HCP, what each party is accountable for, and how an entry records where it came from. It precedes the data model because the meaning of an entry's subject, its declaration type, its provenance, the parties named in a grant, and the parties named in an audit event all depend on it.

## 3.1 Roles, Entities, and Components

A **role** is a responsibility this specification standardizes. A role is defined only where at least one of the following holds: it sends or receives HCP messages; it makes, or is subject to, an authorization decision; its identity is needed for provenance or audit; or this specification assigns it obligations.

An **entity** is the person, organization, or deployed software that occupies one or more roles.

A **component** is part of an entity that HCP does not communicate with directly: a language model, a vector store, a database, a policy engine, a consent screen, an MCP tool implementation. A component is never an actor, however important it is to an implementation.

A model is a component. It MAY be the Context Asserter of an entry ([3.2.6](#326-context-asserter)). It is never the HCP Client, the Authorizing Principal, the Requesting Party, or the Client Operator.

An **HCP instance** is a resource, not an actor: the entries, lifecycle records, grants, and audit log held for one Context Subject and exposed through an HCP Provider. A provider may host many instances. A requirement stated of an instance is a requirement on the HCP Provider for that instance.

| Not an actor | What it is |
|-------------------------|----------------------------------------------------------------|
| HCP instance | A resource held for one Context Subject |
| Context store | A storage component behind the HCP Provider ([1.4](#14-the-interface-boundary)) |
| Model | A processing component; sometimes the Context Asserter |
| MCP host | A common implementation of an HCP Client ([10](#10-mcp-binding)) |
| Grant | An authorization record ([6](#6-authorization)) |
| Access token | A credential representing a grant |
| Audit log | A resource governed on the Context Subject's behalf ([8](#8-audit)) |
| Notification endpoint | An endpoint operated for an HCP Client ([6](#6-authorization)) |
| "System" | Not an identity; each event names the responsible role ([3.9](#39-audit-participants)) |

**Terminology.** Normative sentences in this specification name roles. Explanatory text uses "the person" for the Context Subject where the meaning is plain. "User", "agent", "application", and "system" are not used normatively. Enumerated values follow the same rule: v1's `user-declared` and `user-input` are `person-declared` and `person-input`.

## 3.2 Roles

| Role | Status | Responsibility |
|------------------------|--------------------------|----------------------------------------------------------|
| Context Subject | Required | The person the context describes |
| Authorizing Principal | Required | Grants, narrows, and revokes access |
| HCP Client | Required | Makes HCP requests and holds and presents the grant |
| HCP Provider | Required | Exposes the HCP interface and enforces it for each instance |
| Authorization Service | Required | Obtains the Authorizing Principal's decision and creates the grant |
| Context Asserter | Required for each entry | Originated the assertion an entry contains |
| Requesting Party | Required when it differs from the Context Subject | The person or organization for whose benefit the client acts |
| Client Operator | Required metadata | The organization accountable for an HCP Client |
| Provider Operator | Required metadata | The organization accountable for an HCP Provider |

### 3.2.1 Context Subject

The Context Subject is the natural person an HCP entry describes. An HCP instance has exactly one primary Context Subject, and every entry in it makes assertions about that person ([3.11](#311-actor-invariants), invariant 2). An entry may mention other people — "my manager is unavailable on Fridays" — without making any of them a Context Subject. The entry remains context about its subject.

The Context Subject is not necessarily the person using a client, the author of an assertion, the party requesting access, the party empowered to authorize it, or the holder of a credential. These usually coincide; this specification does not assume they do.

### 3.2.2 Authorizing Principal

The Authorizing Principal is the party with authority to grant, narrow, and revoke access to an HCP instance. It approves or declines grants, chooses temporary or persistent access, revokes grants, reviews grants and the audit log, confirms or rejects entries, and requests correction, export, and hard deletion.

Authentication establishes who is interacting with the Authorization Service. It does not establish that the party has authority to approve access ([6](#6-authorization)). In Core, the Authorizing Principal MUST be the Context Subject ([3.3](#33-co-location-and-delegation)).

### 3.2.3 HCP Client

The HCP Client is the authenticated software that makes HCP requests to an HCP Provider and holds and presents the grant under which it acts. Examples: an assistant application's backend, an agent runtime, an MCP host or its integration, an institutional integration, a command-line tool, and the person's own management application.

An HCP Client acts in one of two capacities:

- **Management Client.** An HCP Client acting for the Authorizing Principal, under credentials the Authorizing Principal obtained by authenticating for that purpose. Governance operations are reserved to a Management Client ([1.6](#16-context-plane-and-governance-plane), [6](#6-authorization)). This replaces v1's references to "the person's own authenticated session".
- **Context Client.** An HCP Client acting under a grant for a task. A Context Client performs context operations only.

The same software MAY act in both capacities under different credentials. The capacity is a property of the credentials presented, not of the software.

A Management Client's credentials, and what they do not cover:

- A key the Authorizing Principal enrolled for a Management Client, and proved on each request, counts as credentials obtained by authenticating for that purpose. A bearer token is not required.
- When a Management Client reads the person's context for management, naming a purpose is optional. Where it names one, the purpose is recorded ([8](#8-audit)).
- A Management Client's create, revise and withdraw still need a covering grant and a named purpose that grant approves, as every context write does ([5.6](#56-completion-and-response-disclosure), [6.1.5.2](#6152-purposes)). Management authority governs which results it may see, not whether it may write ([3.11](#311-actor-invariants), invariant 16).

The HCP Client, not any model operating within it, is the security principal. The component that presents credentials holds the grant ([10](#10-mcp-binding)).

### 3.2.4 HCP Provider

The HCP Provider is the service that exposes the HCP interface for one or more HCP instances and enforces this specification for each. It authenticates HCP Clients, enforces grants and their restrictions, records and retrieves context, applies minimization, maintains lifecycle state, records provenance, produces audit events, and supports governance operations. It enforces a grant independently of any decision made by an intermediary ([3.11](#311-actor-invariants), invariant 10).

Any organization, institution or individual may operate an HCP Provider, including a person running one for themselves. This specification assumes nothing about how a person chooses a provider. A person moves to another provider by export and import ([5.4.1](#541-export), [5.4.3](#543-import)), which carry their entries, with provenance, and their standing rules ([6.3](#63-standing-rules)).

**The provider's processors.** An HCP Provider may use a model that another organization operates, for example to order results ([7.3](#73-relevance-ordering)) or to detect conflicts ([15](#15-memory-manager-profile)). Where it sends entry content or a query to such a model, or to another service that processes content for it without storing it:

- The service MUST meet the conditions on a processor in 3.12, read with the HCP Provider and its Provider Operator in place of the HCP Client and its Client Operator, and with the discovery document in place of the grant.
- The discovery document MUST name the operator of each such service, as `provider_operator.processors` ([19.3](#193-members)).
- A Management Client SHOULD show the Context Subject these operators when they begin using the provider, and tell them when the list changes.

The provider remains responsible for that processing. Under end-to-end encrypted storage it holds no readable content to send ([4.8](#48-encrypted-storage)). This rule does not cover services that store entries for the provider, such as a hosted database ([P1.4](path-to-v2-final.md#p14-later)).

### 3.2.5 Authorization Service

The Authorization Service authenticates the Authorizing Principal, presents what is being requested, records the decision, creates the grant, issues the authorization evidence the HCP Client presents, and expires and revokes grants. It decides what has been authorized; the HCP Provider decides whether a given request falls within it.

The Authorization Service MAY be deployed within the HCP Provider. Under the OAuth Interop Profile ([13](#13-oauth-interop-profile)) it is the OAuth authorization server. Under the First-Party Authorization Profile ([12](#12-first-party-authorization-profile)) it is functionality within the provider or its person-facing application, and its obligations are unchanged.

### 3.2.6 Context Asserter

The Context Asserter is the person, model, or organization that originated the assertion an entry contains. It is recorded separately from the HCP Client that submitted the entry ([3.11](#311-actor-invariants), invariant 7).

| Entry | Context Asserter |
|----------------------------------------------------------|--------------------------------------------|
| "I prefer concise answers." | The Context Subject |
| The person appears to prefer morning flights. | The model that made the inference |
| The student completed Calculus I. | The university |
| The patient is allergic to penicillin. | The clinician or clinical system |

The term issuer is reserved for the issuer of a credential under the VC Evidence Profile ([14](#14-vc-evidence-profile)). The VC roles of issuer, holder, and verifier are defined there and are not Core roles.

### 3.2.7 Requesting Party

The Requesting Party is the person or organization for whose benefit, or at whose direction, the HCP Client seeks access. It is not necessarily the Client Operator.

| Situation | Requesting Party | HCP Client | Client Operator |
|----------------------------------|------------------|------------------------|--------------------------|
| A person plans their own trip | The person | Travel assistant | The travel company |
| A clinician uses an EHR assistant | The clinician or clinic | EHR assistant | The EHR vendor or clinic |
| A teacher uses a tutoring platform | The teacher or school | Tutoring platform | The education company |

The Requesting Party is fixed in the grant when the Authorizing Principal approves it ([3.4](#34-the-grant-binds-the-actors)).

### 3.2.8 Client Operator and Provider Operator

The Client Operator is the organization or person accountable for an HCP Client. The Provider Operator is the organization or person accountable for an HCP Provider. Neither is a protocol peer; both are identified so that the person can tell which organization is accountable.

- Client registration MUST identify the Client Operator by an identifier and a name the person can recognize. A product name alone does not satisfy this. The Client Operator's name MUST be shown to the Authorizing Principal when a grant is requested and wherever grants are listed.
- The Client Operator is the party that registered the client and answers for how it handles context. Where one organization publishes a client and another runs it, as with a plugin in an agent host, the Client Operator is the publisher where the plugin requests and holds its own grant, and the host where the host's own integration holds the grant for the plugins it runs ([10.5](#105-who-holds-the-grant)). A runtime that only carries a client is not its operator ([G5.7](guides.md#g57-plugins-in-an-agent-host)).
- A person MAY be the Client Operator or the Provider Operator of a client or provider they run for themselves. A person who is both may claim the First-Party Profile ([12.1](#121-scope)).
- Registration MAY be completed at the first approval, provided everything 6.1.6 lists is shown before the approving act. The client's name, and the Client Operator's identifier and name, MUST NOT come from the grant request: they come from an earlier registration, the HCP Provider's own configuration, or a client metadata document the provider fetched from the address the client identifier names ([21.7](#217-discovery-and-identity)). Declarations — `claims`, `legalRetention` and a notification endpoint — MAY come from the request; they are recorded and shown as the client's own declarations.
- A client's registration metadata carries these declarations as `hcp_notification_endpoint`, the HTTPS URL that receives revocation notifications ([6.2.3](#623-revocation-notification), [9.9](#99-revocation-notification-delivery)); `hcp_legal_retention`, an object with `record`, `obligation` and `period` ([6.2.5](#625-copies-kept-under-a-legal-obligation)); and `hcp_claims`, a list of client conformance identifiers ([18.1](#181-claims)). A channel other than OAuth registration MAY carry them in its own form.
- Where the client uses processors ([3.12](#312-onward-disclosure)), its registration MUST identify the operator of each, by an identifier and a name the person can recognize, as `hcp_processors`, a list of objects with `id` and `name`. Like the Client Operator's, these MUST NOT come from the grant request.
- The discovery document MUST identify the Provider Operator ([19](#19-discovery-document)).
- Either operator MAY hold a governance attestation: a credential stating that it is bound under a governance scheme, and in what capacity it acts ([6.5](#65-governance-attestations)).

### 3.2.9 How Each Role Is Identified

| Role | Basis of identity or authority |
|-------------------------|--------------------------------------------------------------|
| Context Subject | Bound to the HCP instance; presented to each HCP Client as a per-client pseudonym ([3.4](#34-the-grant-binds-the-actors)) |
| Authorizing Principal | Authenticated by the Authorization Service when granting, and by the provider when acting through a Management Client |
| HCP Client | Client registration and the authorization evidence it presents |
| HCP Provider | Its endpoint and discovery document |
| Authorization Service | The authorization evidence the HCP Provider accepts from it |
| Context Asserter | Recorded with an assurance level ([3.6](#36-asserter-assurance)) |
| Requesting Party | Bound into the grant at approval ([3.4](#34-the-grant-binds-the-actors)) |
| Client Operator | Client registration, with any governance attestation ([6.5.3](#653-checking-a-client-operators-attestation)) |
| Provider Operator | The discovery document, with any governance attestation ([6.5.7](#657-the-provider-operators-attestation)) |

### 3.2.10 Relationship to Other Standards (Informative)

| HCP role | OAuth 2.0 | MCP | VC Data Model and UMA |
|------------------------|-------------------------------|----------------------------------------|---------------------------------|
| Context Subject | Usually the resource owner | No direct equivalent | Credential subject |
| Authorizing Principal | Resource owner | The person taking part in authorization | Not necessarily the holder |
| HCP Client | Client | The host-side application and its client connection | Sometimes a verifier |
| HCP Provider | Resource server | Server | May act as repository or verifier |
| Authorization Service | Authorization server | Authorization server protecting the server | No equivalent |
| Context Asserter | No equivalent | No equivalent | Issuer, where credentialed |
| Requesting Party | Not modeled | No equivalent | UMA requesting party |

The mappings are deliberately not one-to-one. The Context Subject is not the resource owner where a delegate authorizes ([17](#17-delegated-authorization-profile)). The HCP Client is not the MCP client connection alone, because the application's identity, its authorization state, and its control over the model may belong to the wider host.

## 3.3 Co-location and Delegation

Roles MAY be co-located. Co-location does not remove the obligations of any role ([3.11](#311-actor-invariants), invariant 1). In a typical first-party deployment the person is Context Subject, Authorizing Principal, and Requesting Party; the assistant application is the HCP Client; and one service is both HCP Provider and Authorization Service.

In Core, the Authorizing Principal MUST be the Context Subject. A grant authorized by any other party is conformant only under the Delegated Authorization Profile ([17](#17-delegated-authorization-profile)). That profile defines what gives a delegate authority, the scope of that authority, how it ends, the Context Subject's override, and what happens when a minor reaches the age of majority. Under it the Context Subject remains the person the entries describe, and can always revoke a grant made for them ([17.5](#175-the-context-subjects-override)).

The `authorizingPrincipal` member of the grant ([3.4](#34-the-grant-binds-the-actors)) replaces v1's `grantor`, which was recorded but never interpreted.

Because v1 required `grantor` to be recorded, the party who authorized each v1 guardian grant is known. Such grants carry over as delegated grants with an unspecified basis ([17.8](#178-grants-carried-over-from-v1)).

## 3.4 The Grant Binds the Actors

Every grant identifies the Context Subject, the Authorizing Principal, the HCP Client, and the Client Operator, and identifies the Requesting Party when it differs from the Context Subject ([3.11](#311-actor-invariants), invariants 3 and 4). The grant object is defined whole in 6. Its actor members follow these rules:

| Member | Rule |
|-----------------------|----------------------------------------------------------------------|
| `subject` | Identifies the Context Subject by a pseudonym specific to the HCP Client. The provider MUST NOT present the same identifier for one Context Subject to two different HCP Clients, so that clients cannot link the person across services. |
| `authorizingPrincipal` | Identifies the Authorizing Principal. In Core it identifies the Context Subject and carries the same pseudonym as `subject`. Under the Delegated Authorization Profile it identifies the delegate and names the delegation ([17.4](#174-scope-and-grants-under-a-delegation)). Replaces `grantor`. |
| `client.operator` | The Client Operator, taken from client registration ([3.2.8](#328-client-operator-and-provider-operator)). |
| `requestingParty` | Fixed when the grant is approved and shown to the Authorizing Principal before the approving act ([6](#6-authorization)). A request MUST NOT supply or change it. Omitted means the Context Subject. |

## 3.5 Provenance Layers

An entry's provenance records five separate facts, all in `record.provenance`, which is defined whole in 4. Provenance belongs to a version: each version of an entry carries its own.

| Layer | Question | Field | Set by |
|------------------|----------------------------------------|------------------------------------|--------------------------|
| Assertion | Who originated the assertion, and when? | `assertedBy.id`, `assertedAt` | The submitting HCP Client |
| | How was the asserter's identity established? | `assertedBy.assurance`, `assertedBy.via` | The HCP Provider ([3.6](#36-asserter-assurance), [3.7](#37-statements-attributed-to-the-context-subject)) |
| Submission | Which HCP Client sent it? | `submittedByClient` | The HCP Provider |
| Authorization | Which grant permitted the write? | `authorizedUnder` | The HCP Provider |
| Record | Which provider recorded it, and when? | `recordedByProvider`, `recordedAt` | The HCP Provider |
| Confirmation | Did the Context Subject later confirm or reject it? | `confirmations` | The HCP Provider ([3.8](#38-confirmation)) |

Evidence is held in the entry's `evidence` ([4.2](#42-entry)), not in provenance. A credential there is either the entry's content or support for it ([4.2.2](#422-evidence)). Evidence never raises `assertedBy.assurance` by itself ([3.11](#311-actor-invariants), invariant 15); a credential that is the entry's content is recorded as `cryptographically-verified` only when its proof is validated ([14.6](#146-ingest)).

`record.provenance.source` is retained. It is the submitting client's statement of where the assertion came from — a conversation, a document, direct input, an integration — and the provider records it as supplied without verifying it.

Requirements:

- The HCP Provider MUST set `assertedBy.assurance`, `submittedByClient`, `authorizedUnder`, `recordedByProvider`, `recordedAt`, and `confirmations` itself. It MUST NOT take any of them from a request.
- `submittedByClient` has the same shape as the grant's `client` ([3.4](#34-the-grant-binds-the-actors)): the client's identifier and name, and its operator's identifier and name, as they stood when the version was recorded. A later rename or change of operator does not alter them.
- `assertion.declarationType` records what kind of party asserted the entry; `assertedBy.id` records which one.
- Where `assertion.declarationType` is `model-inferred`, `assertedBy.id` SHOULD identify the model that produced the inference at a granularity that distinguishes model versions, rather than naming only the application that wrote the entry.
- `assertedBy` alone records who asserted the entry.
- Where the entry's content is a credential ([14](#14-vc-evidence-profile)), `assertedBy` identifies the credential's issuer, and the credential is not altered.

**Replaces.** `record.provenance.capturedBy` is replaced by `assertedBy` and `submittedByClient`. `capturedAt` is replaced by `assertedAt` and `recordedAt`. `userVerified` is removed; confirmation is recorded in `confirmations` ([3.8](#38-confirmation)). v1's `claim.issuer` and `claim.issuanceDate` are removed: the first repeated `assertedBy.id`, the second `recordedAt`. How a v1 entry's provenance is carried into v2 is set out in 4.3.

**Visibility to Context Clients.** Which provenance fields are returned to a Context Client is shown in 3.10. The redaction rule is in 7; the Context Subject's own access is not redacted.

## 3.6 Asserter Assurance

`assertedBy.assurance` records how the HCP Provider established who the Context Asserter is.

| Value | Meaning |
|----------------------------|------------------------------------------------------------------|
| `unverified` | The submitting HCP Client named the asserter, and nothing else establishes it |
| `authenticated` | The asserter submitted under its own credentials, or through an HCP Client the asserter itself authorized to submit on its behalf, by an authorization the HCP Provider verified ([3.7](#37-statements-attributed-to-the-context-subject), [14.10](#1410-attestation-authorizations)) |
| `cryptographically-verified` | The assertion is signed, and the provider verified the proof |

The value records how strongly the asserter's identity was established. It does not require a strong identity, and it is not a judgment of whether the asserter is trustworthy. That judgment belongs to each consumer of the entry, and HCP does not store it. A provider MUST NOT record a higher value than it established ([3.11](#311-actor-invariants), invariant 15).

A client making a consequential decision on a credential — eligibility, an age threshold, a clinical record — SHOULD verify the credential itself rather than rely on `assurance` or `verification`. A credential can be verified by anyone who receives it ([14](#14-vc-evidence-profile)), and under end-to-end encrypted storage the check behind those values was made on the Context Subject's side ([4.8](#48-encrypted-storage)).

Confirmation by the Context Subject does not change assurance. It is recorded separately ([3.8](#38-confirmation)).

## 3.7 Statements Attributed to the Context Subject

A declaration type supplied by a caller does not by itself establish that the Context Subject made or confirmed an assertion ([3.11](#311-actor-invariants), invariant 8). An entry whose `declarationType` is `person-declared` is recorded with assurance `authenticated` only on one of these bases:

- the entry was written by a Management Client;
- the Authorization Service obtained the Context Subject's confirmation of that statement when it was written.

Without either, the provider accepts the entry and records assurance `unverified`. The Context Subject MAY later confirm it ([3.8](#38-confirmation)).

Only a `person-declared` entry recorded as `authenticated` or `cryptographically-verified`, or an entry the Context Subject has confirmed, has the standing in a conflict that this specification gives the Context Subject's own statements ([4](#4-data-model)). Where an `unverified` `person-declared` entry conflicts with another entry, neither prevails; the conflict is presented to the Context Subject to resolve.

An `issuer-attested` entry is accepted only from an HCP Client authenticated as that issuer, or authorized by that issuer to attest on its behalf. The authorization MUST come from the issuer; a client's own claim to act for an issuer, including one made at registration, is not authorization. The provider rejects any other attempt with the Core error not authorized ([5](#5-operations-and-errors)). A Context Client therefore cannot create `issuer-attested` entries, or entries whose content is a credential, on its own account.

An issuer authorizes a client in one of two ways, and the provider records which in `assertedBy.via` ([4.2](#42-entry)):

- **An attestation authorization.** A Verifiable Credential the issuer issues to the client, naming the client, what it may attest, and until when ([14.10](#1410-attestation-authorizations)). The provider verifies it, and its status, under the VC Evidence Profile. An entry written under one is recorded as `authenticated`.
- **A recorded arrangement.** An agreement between the issuer and the Provider Operator, outside HCP, which the provider records. The provider has only its own word for it, so an entry written under one is recorded as `unverified` ([3.11](#311-actor-invariants), invariant 15).

When an issuer revokes an authorization, or it expires, the provider refuses further `issuer-attested` writes under it. Entries already written keep the assurance recorded with them: provenance belongs to a version and records how the asserter was established when it was written ([3.5](#35-provenance-layers)).

**Statements by another private person.** A flatmate, a relative or a friend may tell an HCP Client something about the Context Subject. Such a person is not an issuer, and what they say is not `issuer-attested`.

- An HCP Client MUST NOT record the statement until the Context Subject has stated or confirmed it, and MUST NOT record it as `model-inferred` instead. The client MAY ask the Context Subject.
- Once the Context Subject has stated or confirmed it, it is their statement. It is recorded as `person-declared`, with the Context Subject as its asserter, and with the assurance set out above.
- Someone who speaks for an organization in their work, such as a nurse for her clinic, is not covered here. Their statement is the organization's, and the rules above on `issuer-attested` entries apply. The issuer of a credential is an issuer, whether an organization or an individual ([14.3](#143-roles)).
- Nothing here limits what a delegate may do for the Context Subject within the delegation's scope ([17](#17-delegated-authorization-profile)).

The HCP Provider cannot see who spoke. The HCP Client is responsible for following this rule.

Attestation authorization permits terms on a newly attested version ([4.2.6](#426-use-policy-and-permitted-purposes)), not in-place administration of an existing version's policy. Direct issuer policy access requires its own current identity binding and explicitly approved action ([5.2.9](#529-issuer-policy-access)).

## 3.8 Confirmation

Confirming or rejecting an entry is a governance operation ([1.6](#16-context-plane-and-governance-plane)), performed by the Context Subject through a Management Client. The provider appends a confirmation record: the `disposition` (`confirmed` or `rejected`), `confirmedBy`, and `confirmedAt`.

A client that hears the Context Subject confirm or correct an inference in conversation writes what they said as a new `person-declared` entry that `supersedes` the inference ([4.2.3](#423-relationships)); G4 shows the flow.

- A confirmation does not change the entry's `declarationType` or its `assertedBy` ([3.11](#311-actor-invariants), invariant 12), and does not create a new version.
- A confirmation applies to the version it was made on. A new version starts with no confirmations, so a revision never inherits the Context Subject's endorsement of earlier wording.
- A Context Client MUST NOT revise an entry whose current version the Context Subject has rejected.
- Where the Context Subject edits a non-issuer-attested entry while confirming it, the edit is a content revision ([5.2.4](#524-revise)), requiring current write authority for every current category and the target under one named approved purpose ([4.2.6](#426-use-policy-and-permitted-purposes), [6.1.5.2](#6152-purposes)). Confirmation authority alone does not authorize the write. The new version is the Context Subject's own statement: `declarationType` `person-declared`, `assertedBy.id` identifying the Context Subject, and assurance `authenticated`.
- For an issuer-attested entry, the Context Subject's correction is a separate person-declared assertion under the create operation's write authority ([5.2.3](#523-create)); it MUST NOT relabel or revise the issuer's attestation as the person's statement ([4.2.6](#426-use-policy-and-permitted-purposes)). Where the person chooses to replace the old entry, the Management Client MUST assert `supersedes` in that write so the provider preserves the old principal restriction under 4.2.6. Confirmation or rejection of the issuer's version remains a governance operation.
- Status transitions on confirmation and rejection are those in 4.

An entry is authoritative in a conflict if it is a `person-declared` entry recorded as `authenticated` or `cryptographically-verified`, or if the most recent confirmation record on its current version is `confirmed`, whoever asserted it. Consumers MUST determine standing from assurance and confirmation records, not from `declarationType` alone.

This reverses v1, under which accepting an inference rewrote its `declarationType` to `user-declared` (now `person-declared`).

## 3.9 Audit Participants

Each audit event identifies its participants in a `participants` block, which replaces v1's `actorId` and `actorType`. The audit event, including the block, is defined whole in 8.

`initiator.role` is one of `management-client`, `context-client`, `authorization-service`, or `hcp-provider`.

- `initiator` and `provider` are always present. Where the initiator is an HCP Client, `clientOperator` is present, with the operator's governance attestations in force at a provider that supports them ([6.5.5](#655-recording)).
- `requestingParty`, `authorizingPrincipal`, and `retrievalId` are present wherever the event concerns a grant or a disclosure.
- `model` is present where the initiating client identifies the model that constructed the request. It never replaces the client.
- An event with no initiating client, such as a grant expiring or a conflict being detected, names the Authorization Service or the HCP Provider as initiator. No event names "system".

## 3.10 Actor-Identifying Fields

Every field that identifies a party, or records how a party was identified, is listed below. Each is defined in the object named, and that definition governs. The table is a cross-reference for checking that the grant, the entry, and the audit event identify parties consistently.

| Field | Object | Set by | Returned to a Context Client | Defined in |
|--------------------------------|------------|------------------------|----------------------|------------|
| `subject` | Grant | Authorization Service | Yes, in its own grant | 6 |
| `authorizingPrincipal` | Grant | Authorization Service | Yes, in its own grant | 6 |
| `authorizingPrincipal.delegation` | Grant | Authorization Service, under the Delegated Authorization Profile | No | 6, 17 |
| `delegate`, `basis.establishedBy` | Delegation | Authorization Service | No | 17 |
| `client.id`, `client.name` | Grant | Client registration | Yes, in its own grant | 6 |
| `client.operator` | Grant | Client registration | Yes, in its own grant | 6 |
| `client.claims` | Grant | Client registration | Yes, in its own grant | 6, 18 |
| `client.processors` | Grant | Client registration | Yes, in its own grant | 3.12, 6 |
| `requestingParty` | Grant | Authorization Service, at approval | Yes, in its own grant | 6 |
| `assertedBy.id` | Entry | Submitting HCP Client | No | 4 |
| `assertedBy.assurance` | Entry | HCP Provider | Yes, as `standing.assurance` ([7.4](#74-disclosures-to-context-clients)) | 4 |
| `assertedBy.via` | Entry | HCP Provider | No | 3.7, 4 |
| `basis.parent` | Delegation | Authorization Service | No | 17.10 |
| `assertedAt` | Entry | Submitting HCP Client | Only with `provenance` ([7.4.1](#741-provenance-on-request)) | 4 |
| `source` | Entry | Submitting HCP Client | No; its kind only, with `provenance` ([7.4.1](#741-provenance-on-request)) | 4 |
| `submittedByClient` | Entry | HCP Provider | No; the client's and its operator's names only, with `provenance` ([7.4.1](#741-provenance-on-request)) | 4 |
| `authorizedUnder` | Entry | HCP Provider | No | 4 |
| `recordedByProvider` | Entry | HCP Provider | No | 4 |
| `recordedAt` | Entry | HCP Provider | Only with `provenance` ([7.4.1](#741-provenance-on-request)) | 4 |
| `confirmations[].disposition`, `confirmedAt` | Entry | HCP Provider | No; `standing.confirmed` says whether the version is confirmed ([7.4](#74-disclosures-to-context-clients)) | 4 |
| `confirmations[].confirmedBy` | Entry | HCP Provider | No | 4 |
| `relationships[].assertedBy` | Entry | HCP Provider, from the asserting HCP Client or Memory Manager | No | 4 |
| `conversion.convertedBy` | Entry | HCP Provider | No | 4 |
| `participants` (all members) | Audit event | HCP Provider | No; reading the audit log is a governance operation | 8 |

## 3.11 Actor Invariants

A grant authorizes an HCP Client — the authenticated party holding and presenting it — not any component that happens to construct a request on that client's behalf. The following invariants hold in every binding and profile.

| # | Invariant | Applied in |
|------|----------------------------------------------------------------------|------------|
| 1 | Roles MAY be co-located. Co-location does not remove the obligations of any role. | 3.3 |
| 2 | An HCP instance has exactly one primary Context Subject, and every entry in it makes assertions about that Context Subject. | 3.2.1, 4 |
| 3 | Every grant MUST identify the Context Subject, the Authorizing Principal, the HCP Client, and the Client Operator. | 3.4, 6 |
| 4 | Every grant MUST identify the Requesting Party when it differs from the Context Subject. | 3.4, 6 |
| 5 | Every protected operation MUST be attributable to an authenticated HCP Client. An operation with no attributable client is not authorized, regardless of its content. | 6 |
| 6 | An HCP Client MUST NOT derive additional authority from model-generated intent or request arguments. That a model produced a plausible request for a scope, or that its output implies the Context Subject's intent, does not itself satisfy an authorization requirement of this specification. | 6 |
| 7 | The Context Asserter MUST be recorded separately from the HCP Client that submitted the assertion. | 3.5, 4 |
| 8 | A declaration type supplied by a caller MUST NOT by itself establish that the Context Subject made or confirmed the assertion. | 3.7, 4 |
| 9 | A model MUST NOT be treated as the authenticated HCP Client merely because it generated the request's arguments. Authentication attaches to the client presenting the grant, not to whatever component assembled the call. | 6, 10 |
| 10 | The HCP Provider enforces a grant's scope and restrictions independently of any permission decision made by an MCP host, agent runtime, or other intermediary. A host permitting a tool call does not substitute for, or relax, HCP's own enforcement. | 6, 10 |
| 11 | An issuer's signature secures the integrity of a credential; it does not itself authorize its disclosure. Whether the HCP Provider may release an entry carrying that credential to a given HCP Client is governed entirely by the grant ([6](#6-authorization)). | 6, 14 |
| 12 | Confirmation of an assertion by the Context Subject MUST NOT change its recorded Context Asserter. | 3.8, 4 |
| 13 | Audit events MUST identify every security-relevant participant, not a generic user, agent, or system actor. | 3.9, 8 |
| 14 | The HCP Client is responsible for downstream processing performed by models and other components operating under it. Delegating a request's construction to a model does not delegate the client's obligations under this specification. | 3.12, 6 |
| 15 | An actor identity that cannot be verified MUST NOT be silently upgraded to a trusted identity. An unauthenticated or unverifiable caller MUST be recorded and treated as such, not promoted to trusted status by default or by omission. | 3.6, 6 |
| 16 | Three authorities over an entry are separate: authority to write or correct its content, authority to change the restrictions on how its content may be used, and authority to receive its content. Holding any one of them MUST NOT by itself confer either of the others. | 4.2.6, 5.2.9, 5.4.4 |
| 17 | No operation silently weakens an entry's use policy. A revision, replacement, conversion, export or import MUST NOT loosen a restriction on how an entry's content may be used, or pass control of a restriction to another party. A restriction is loosened only by the party that controls it, deliberately, through the operation provided for that purpose. | 4.2.6, 4.3, 5.4 |
| 18 | Each version of an entry remains bound by the restrictions recorded on it. Loosening the restrictions on a later version MUST NOT remove a restriction on an earlier one. | 4.2.6 |
| 19 | A use restriction the HCP Provider cannot read, establish or enforce MUST NOT be treated as absent. Whatever depends on it, whether a disclosure or a write that would inherit it, is refused. An unknown restriction is not the same as no restriction. | 4.2.6, 4.3, 5.4.3 |
| 20 | Restrictions on how an entry may be used MUST NOT by themselves prevent a party with current write authority from correcting or withdrawing it. | 4.2.6 |
| 21 | Every use restriction has an identified party that controls it. Supplying, writing or correcting an entry does not by itself make a party the controller of a restriction on it. | 4.2.6, 5.4.4, 17 |
| 22 | A recorded identity is not current authority. That an entry records who supplied or attested it, including in an imported history, does not authorize anyone to change its restrictions now. Authority to act is established by the credentials presented at the time. | 4.2.6, 5.2.9, 5.4.3 |

Invariants 5, 6, 9, 10, 14, and 15 were adopted in v1 at 4.1.8, and invariant 11 at 2.4.1. Invariants 1–4, 7, 8, 12, and 13 are new in v2. Invariants 16–22 are new in Draft 4.

## 3.12 Onward Disclosure

An HCP Client MUST NOT pass context disclosed to it under a grant to a party operated by a different organization — that is, by anyone other than its own Client Operator. That party obtains its own grant from the Authorizing Principal. An HCP Client MAY pass disclosed context to components and services operated by its own Client Operator, and to its processors as defined below, and remains responsible for that processing under invariant 14. The copy's use-until time travels with it ([7.6](#76-use-until)).

The rule is deliberately strict. A handoff between two organizations' agents requires a fresh authorization by the person, because that is the point at which a new organization gains access. A directive can restrict passing context further, including within one operator; none can relax this section ([6.4](#64-directives)).

**Processors.** An HCP Client may run part of its own processing on a service that another organization operates, such as a hosted language model. The service is a processor, operating under the client ([3.11](#311-actor-invariants), invariant 14), only where all of the following hold:

- It acts solely on the client's instructions, under an agreement between its operator and the Client Operator that binds it to these conditions.
- It keeps nothing of what it receives, or of what it derives from it, once the processing is done.
- It uses none of it for its operator's own purposes, including to train or improve a model.
- It passes none of it to another organization, except one that is itself a processor of the client.
- Its operator is listed in the grant's `client.processors` ([6.1.5](#615-grant-representation)), which the Authorizing Principal was shown at approval ([6.1.6](#616-authorization-is-distinct-from-authentication)).

Any other service run by a different organization is a party operated by a different organization, and the rule at the start of this section applies to it. An organization that only supplies infrastructure on which the Client Operator or a processor runs its own software is not, for that reason alone, a party the context is passed to.

A client may change which of a listed operator's services or models it uses, or stop using one, without a new approval. Using a processor whose operator the grant does not list needs a further affirmative act ([6.1.6](#616-authorization-is-distinct-from-authentication)). A change to the client's registration does not change an existing grant.

**Individuals.** An individual who acts for no organization, such as a friend in a group chat, is also another party under this section. Onward sharing, below, covers organizations only, so an HCP Client MUST NOT tell such a person anything drawn from context disclosed to it. This does not apply to the Context Subject, to a delegate acting for them within the delegation's scope ([17](#17-delegated-authorization-profile)), or to the grant's Requesting Party. A client may give the Context Subject what they need to tell someone themselves.

**Onward sharing the person allowed.** One exception rests on the grant itself. Where an authorization detail carries `onwardSharing` ([6.1.5](#615-grant-representation)), which the Authorizing Principal elects by a separate act ([6.1.4](#614-grant-distinction-temporary-vs-persistent)), the HCP Client MAY tell an organization it deals with in carrying out a task for the Context Subject what that task needs from an entry disclosed to it with `onwardSharing` set ([7.4](#74-disclosures-to-context-clients)), for one of the detail's purposes:

- It MUST state only what the task needs, in its own words. It MUST NOT pass on entries, `ref`s, provenance, evidence or credentials, or a copy of a disclosure.
- It MUST NOT share with an organization outside `onwardSharing.domains`, where that is present, or named in `onwardSharing.notTo`.
- A directive whose `action` is `share` applies: under `deny` the client MUST NOT share, and under `ask-first` it MUST ask the Context Subject each time ([6.4](#64-directives)).
- It MUST report each share to the HCP Provider ([5.2.8](#528-report-onward-sharing)).

**Identifying the receiving organization.** To apply `domains` and `notTo`, and to report a share, the HCP Client identifies the organization it tells:

- Where the organization serves, from its own registrable domain, a statement naming itself as the party to the task, such as a commerce profile, it is identified by that domain.
- Otherwise, it is identified by the registrable domain of the endpoint the client sends to.

A registrable domain is a public suffix, as the Public Suffix List defines it, plus one further label. A domain in `domains` or `notTo` is compared with the domain so identified. A host that serves many unrelated organizations, such as a platform's shared checkout endpoint, does not identify any one of them. A client that cannot identify the organization cannot match it against `domains` or `notTo`, and MUST NOT share with it under this section. This section does not require a statement to follow any particular protocol. The client reports how it identified each recipient ([5.2.8](#528-report-onward-sharing)).

**A service provider in the same task.** A service provider that the receiving organization uses in the same task, such as a payment processor, is a separate organization. The client tells it only what that step needs. Where that draws on an entry disclosed with `onwardSharing`, it is a separate share: the service provider is identified, matched against `domains` and `notTo`, and reported on its own.

The receiving organization is outside HCP. What it does with what it was told is beyond the protocol's reach ([21.1](#211-what-hcp-does-not-prevent), [21.4](#214-disclosure)).

Context a Management Client exports at the Authorizing Principal's direction is not disclosed under a grant and is not subject to this section.

## 3.13 How the Roles Interact (Informative)

**Read.**

1. The Requesting Party gives the HCP Client a task.
2. The HCP Client requests a grant. The Authorization Service authenticates the Authorizing Principal and shows the client, its operator, the Requesting Party, the categories and actions, the purposes, the duration, and any restrictions.
3. The Authorizing Principal approves. The Authorization Service creates the grant and issues authorization evidence to the HCP Client.
4. The HCP Client sends a query to the HCP Provider with the evidence, the categories, the query, and a declared purpose.
5. The HCP Provider identifies the client, finds the grant, applies scope and restrictions, selects and minimizes entries, and records the disclosure and declared purpose in the audit log.
6. The HCP Client decides what reaches any model. Credentials never enter the model's context ([10](#10-mcp-binding)).

**Model-inferred write.**

1. A model produces an inference. The HCP Client decides whether to submit it.
2. The HCP Client submits the assertion, naming the model as Context Asserter.
3. The HCP Provider records the model as asserter with assurance `unverified`, the client as submitter, the grant, and the time it recorded the entry.
4. The Context Subject may later confirm or reject it. A confirmation adds a record and leaves the asserter unchanged.

**Revocation.**

1. The Authorizing Principal revokes the grant through a Management Client or the Authorization Service.
2. The Authorization Service marks the grant revoked and invalidates the evidence issued under it. The HCP Provider rejects later requests under it and records the revocation.
3. The HCP Client is notified ([6](#6-authorization)) and remains responsible for what it already holds.
# 4. Data Model

## 4.1 Overview

An HCP entry describes the Context Subject through independent properties:

| Property | What it holds | Set by | Defined in |
|-----------------------|------------------------------------------------|------------------------------------------------------------|----------------------|
| `subject` | Who the entry is about | HCP Client; MUST identify the Context Subject | 4.2 |
| `content` | What is said, in the shape a content profile defines | HCP Client | 4.2; General Context Profile ([11](#11-general-context-profile)) |
| `assertion` | What kind of party said it, how confident it is, and until when it holds | HCP Client | 4.2, 4.4 |
| `classification` | Which category it belongs to, and the dimension it addresses | HCP Client on create; afterwards only by governance ([4.2.1](#421-mutability)) | 4.2, 4.5 |
| `usePolicy` | Purpose restrictions on this content version | Inherited/narrowed on content writes; principal and established issuer administer their own rules | 4.2.6 |
| `evidence` | Credentials that are the content, or that support it | HCP Client | 4.2.2; VC Evidence Profile ([14](#14-vc-evidence-profile)) |
| `record` | Lifecycle, version, provenance, and relationships | HCP Provider | 4.2, 3.5, 4.2.3 |

The properties vary independently. A statement the Context Subject made about a health condition is high-sensitivity without carrying any credential; an Open Badges credential carries a proof without being sensitive; and either may be inferred, declared, or attested. This section defines the entry, declaration types, the category vocabulary, and what Core requires when entries conflict.

## 4.1.1 Processing Requirements

Conformance requires no JSON-LD processing.

- The `@context` array is a fixed constant. Implementations MUST emit it exactly as specified in 4.2 and MAY compare it literally on ingest.
- Implementations are not required to perform JSON-LD expansion, compaction, flattening, framing, or RDF canonicalization, and are not required to embed a JSON-LD processor.
- Validation of an entry is JSON Schema validation against the schema published alongside this specification ([Appendix A](#appendix-a-registries-and-published-artifacts)).
- An implementation that treats entries as plain JSON documents carrying a constant `@context` is fully conformant to Core.

A credential in `evidence` may be secured with a mechanism that requires canonicalization ([14](#14-vc-evidence-profile)). That requirement is confined to the credential.

**Absent, null and empty.** An optional member that is absent means the same as that member present with the value null, unless the text gives its absence a meaning of its own. A writer MAY carry such a member as null or leave it out, and a reader treats the two alike. An empty list is not an absent one: where the text says what an omitted list means, an empty list does not take that meaning ([5.2.1](#521-query)).

## 4.2 Entry

Every HCP entry is a JSON document conforming to the following structure. It has one form ([4.3](#43-one-form-and-conversion-from-v1)).

**Template: the entry, as the HCP Provider holds it**

    {
      "@context": ["https://hcp.example/contexts/v2"],
      "schema": "https://hcp.example/spec/entry/2.0-draft-4",
      "id": "urn:uuid:{entry-uuid}",
      "type": ["ContextEntry"],
      "subject": { "id": "{subject-identifier}", "relationship": null },
      "content": { },
      "assertion": {
        "declarationType": "person-declared | model-inferred | issuer-attested",
        "confidence": "{high | medium | low | null}",
        "validUntil": "{date-time | null}",
        "basis": { }
      },
      "classification": {
        "categories": ["{category}"],
        "dimension": "{dimension-string | null}"
      },
      "evidence": [ ],
      "usePolicy": { "rules": {} },
      "record": { }
    }

`subject.id` MUST identify the Context Subject of the HCP instance that holds the entry ([3.11](#311-actor-invariants), invariant 2). The subject identifier MAY be any URI, including a pseudonym the HCP Provider issues. HCP defines no DID method. `subject.relationship` is reserved ([11.3](#113-relationship)).

`content` is what is said about the Context Subject. Its shape is named by `content.profile`, a URI. This specification defines two content profiles: the General Context Profile, for statements in natural language or as structured objects ([11](#11-general-context-profile)), and the VC Evidence Profile, for an entry whose content is a credential ([14](#14-vc-evidence-profile)). Where the content is a credential, `content` names the evidence item that holds it instead of restating it ([4.2.2](#422-evidence)).

`assertion` is what the submitting HCP Client states about the assertion: what kind of party made it ([4.4](#44-declaration-types)), how confident an inferring model is ([4.4](#44-declaration-types)), and `validUntil`, the time after which the content no longer holds. `validUntil` describes the content. It is not the time after which a client may no longer use a disclosed copy ([7](#7-disclosure-and-minimization)). The assertion may also state what it was drawn from, in `basis` ([4.2.5](#425-basis)). `usePolicy` holds the separate, version-specific permitted-use rules ([4.2.6](#426-use-policy-and-permitted-purposes)).

`classification` is HCP's classification of the entry: its categories ([4.5](#45-category-vocabulary)) and its dimension. Purpose restrictions belong to `usePolicy` ([4.2.6](#426-use-policy-and-permitted-purposes)). Classification sits apart from `content` and `evidence` because HCP determines it: an issuer of a Verifiable Credential has no reason to know HCP's category vocabulary, and category governs authorization scope, which is not an issuer's decision to make.

`schema` identifies the version of this entry structure. It is required on every entry, including entries in an export, and its value in this draft is `https://hcp.example/spec/entry/2.0-draft-4`, compared as an exact string ([1.7](#17-conformance-identifiers)). An HCP Provider MUST reject with invalid request ([5.5](#55-errors)) a write naming a schema it does not accept ([4.3](#43-one-form-and-conversion-from-v1)).

### record

**Template: the entry's `record` member**

    "record": {
      "status": "active | deprecated | conflicted | expired | revoked | suspended | deleted",
      "version": 1,
      "provenance": {
        "assertedBy": {
          "id": "{identifier}",
          "assurance": "unverified | authenticated | cryptographically-verified",
          "via": { "kind": "authorization-credential | arrangement", "id": "{identifier}" }
        },
        "assertedAt": "{date-time}",
        "source": "{conversation-id | document-id | person-input | integration}",
        "submittedByClient": {
          "id": "{client-identifier}",
          "name": "{client name}",
          "operator": { "id": "{operator-identifier}", "name": "{organization name}" }
        },
        "authorizedUnder": "{grant-id}",
        "recordedByProvider": "{provider-identifier}",
        "recordedAt": "{date-time}",
        "confirmations": [
          {
            "disposition": "confirmed | rejected",
            "confirmedBy": { "id": "{identifier}" },
            "confirmedAt": "{date-time}"
          }
        ]
      },
      "relationships": [
        {
          "type": "derivedFrom | supersedes | contradicts | duplicates",
          "target": "{entry-id}",
          "assertedBy": { "role": "{role}", "id": "{identifier}" },
          "recordedAt": "{date-time}",
          "proposal": { }
        }
      ]
    }

`record.provenance` records who asserted, submitted, authorized, recorded, and confirmed each version of the entry. Its rules are in 3.5–3.8. `record.relationships` is defined in 4.2.3, and `record.conversion`, present only on an entry converted from v1, in 4.3.

### Required Fields

| Field | Type | Description |
|-------------------------------------------|------------|------------------------------------------------------------------|
| `schema` | URI | The entry structure version |
| `id` | URN (UUID) | Globally unique entry identifier. Stable across all versions of the entry; never reassigned on revision. |
| `type` | Array | Must include "ContextEntry" |
| `subject.id` | URI | The Context Subject |
| `content.profile` | URI | The content profile defining the shape of `content` |
| `assertion.declarationType` | Enum | `person-declared`, `model-inferred`, or `issuer-attested`; never omitted. See 4.4. |
| `classification.categories` | Array | One or more categories, each a slug from the registered category vocabulary or a custom category URI, without duplicates ([4.5](#45-category-vocabulary)) |
| `usePolicy` | Object | The version's principal and issuer purpose rules, with independently authorized changes ([4.2.6](#426-use-policy-and-permitted-purposes)) |
| `record.provenance.assertedBy.id` | String | The Context Asserter ([3.5](#35-provenance-layers)) |
| `record.provenance.assertedBy.assurance` | Enum | How the asserter's identity was established ([3.6](#36-asserter-assurance)) |
| `record.provenance.assertedAt` | Date-time | When the assertion was made, as the submitting client states it |
| `record.provenance.source` | String | Origin of the entry, as the submitting client states it |
| `record.provenance.submittedByClient` | Object | The HCP Client that submitted this version, and its operator ([3.5](#35-provenance-layers)) |
| `record.provenance.authorizedUnder` | String | The grant under which this version was written |
| `record.provenance.recordedByProvider` | String | The HCP Provider that recorded this version |
| `record.provenance.recordedAt` | Date-time | When the provider recorded this version |
| `record.version` | Integer | Monotonically increasing revision number, starting at 1 |
| `record.status` | Enum | Lifecycle state of the entry |

The `record.version` field is a positive integer beginning at 1. Each successful revision MUST increment `record.version` by exactly 1. Implementations MUST NOT skip or reuse version numbers within an entry's revision history. Revision history is linear: the version preceding version *n* is *n* − 1, and a revision names the version it revises ([5.2.4](#524-revise)). `record.provenance.recordedAt` of the current version is the time the entry was last revised.

No UUID version is mandated for `id`: any RFC 9562 version MAY be used, and implementations MUST NOT assume or require a particular one.

The fields required in `content` are defined by its content profile ([11](#11-general-context-profile), [14](#14-vc-evidence-profile)).

### Optional Fields

| Field | Notes |
|--------------------------------------|------------------------------------------------------------------|
| `assertion.confidence` | MUST be present and non-null when `assertion.declarationType` is `model-inferred`. MUST be null or omitted for any other declaration type. |
| `assertion.validUntil` | If absent or null, the content does not expire. |
| `assertion.basis` | What the assertion was drawn from ([4.2.5](#425-basis)) |
| `classification.dimension` | Free-form identifier for the dimension addressed by the entry, scoped within its categories. A hint for conflict detection ([15](#15-memory-manager-profile)). No vocabulary is registered. It MAY be a URI naming a concept in an external code system, such as SNOMED CT or LOINC, and is then compared as an exact string. |
| `evidence` | Evidence items ([4.2.2](#422-evidence)). Absent or empty when the entry carries none. |
| `record.provenance.confirmations` | Confirmation records for this version ([3.8](#38-confirmation)). Absent or empty when the version has none. |
| `record.provenance.assertedBy.via` | Present only where an HCP Client attested for an issuer under the issuer's authorization: its kind, and the identifier of the attestation authorization or the recorded arrangement ([3.7](#37-statements-attributed-to-the-context-subject)) |
| `record.deprecated` | Provider-maintained `true` marker retaining deprecation beneath another lifecycle status ([4.2.4](#424-status)). False and null are invalid. |
| `record.relationships` | Relationships to other entries ([4.2.3](#423-relationships)). Absent or empty when there are none. |
| `record.conversion` | Present only on an entry converted from v1 ([4.3](#43-one-form-and-conversion-from-v1)). |
| `record.metadata` | Optional. Object. Free-form key-value data an implementation attaches to the entry for its own purposes — internal identifiers, application tags, integration bookkeeping. Not part of the assertion and not interpreted by HCP. |

`classification.dimension` is scoped within the entry's categories: the same string on two entries that share no category denotes two different dimensions and MUST NOT be treated as a match.

`record.metadata` carries no HCP-defined meaning and MUST NOT be used to store data that affects category, scope, or authorization. Conflict handling ([4.7](#47-conflicts)), minimization ([7](#7-disclosure-and-minimization)), and grant restrictions ([6.1.5.1](#6151-narrowed-grants)) operate over the fields those sections name, not over `metadata`. No vocabulary is registered, and `metadata` contents are not guaranteed portable across implementations.

An HCP Provider MUST preserve members of an entry that this specification does not define and MUST NOT interpret them ([A.3](#a3-extension-points)).

## 4.2.1 Mutability

These rules are stated as behavior observable across a binding or in an export ([1.4](#14-the-interface-boundary)).

- Once a version of an entry has been exposed, its `content`, `assertion`, and `evidence` MUST NOT change. A change to any member of them produces a new version, and `record.version` increments. The one exception is `verification` on an evidence item, which the HCP Provider updates when a credential's status changes ([4.2.2](#422-evidence), [14.7](#147-credential-status)).
- A change to a credential in `evidence` requires a new credential from its issuer. The HCP Provider MUST NOT alter a credential.
- `subject` MUST NOT change.
- The fields in `classification` and `record` MAY change without a new version, with one exception: `record.provenance` belongs to a version and is fixed when that version is recorded, apart from confirmation records appended to it ([3.8](#38-confirmation)). No credential's proof covers `classification` or `record`.
- `classification.categories` determines which grants reach the entry. Adding, removing, or replacing a category moves the entry between authorization scopes, and is therefore a governance operation ([5.4](#54-governance-operations)): it MUST be performed only by a Management Client acting for the Authorizing Principal, and MUST be recorded as a `context.recategorized` event naming the prior and new categories in detail. The one exception is the mapping of a category that a new version of the category registry retires, which the HCP Provider applies and records in the same way ([4.5](#45-category-vocabulary)).
- `usePolicy` belongs to each content version. Its rules may change directly under 4.2.6 without changing content, the content version, provenance or confirmations; the change is recorded as `context.restricted`. It is not part of the immutable assertion.
- `record.provenance` sits in `record` because it describes how this HCP Provider received each version, not what an issuer attested. Two providers holding the same credential will hold different provenance for it, and both are correct.

## 4.2.2 Evidence

Each item in `evidence` carries a credential and states its role:

**Template: an evidence item**

    "evidence": [
      {
        "role": "content | supports",
        "type": "verifiable-credential",
        "credential": { },
        "verification": { "result": "verified | failed", "at": "{date-time}", "by": "provider | trust-domain" }
      }
    ]

| Member | Rule |
|-------------|------------------------------------------------------------------|
| `role` | `content`: the credential is the entry's content. `supports`: the credential backs the statement in `content.value`. |
| `type` | The kind of evidence. This draft defines `verifiable-credential`, a complete W3C Verifiable Credential ([14](#14-vc-evidence-profile)). |
| `credential` | The credential, whole, exactly as its issuer secured it |
| `verification` | The HCP Provider's record of its most recent verification of the credential: `result`, `verified` or `failed`, and `at`, when it was established. Set only under the VC Evidence Profile ([14.6](#146-ingest), [14.8](#148-supporting-credentials)). `by` says where it was made: `provider`, or `trust-domain` where the provider's storage is end-to-end encrypted and a component in the Context Subject's trust domain verified the credential for it ([4.8](#48-encrypted-storage)). |

Requirements:

- An entry carries at most one item whose `role` is `content`. Where it carries one, `content` names it ([14.2](#142-credential-and-signature-boundary)) and carries no `value`.
- The signature boundary: a credential's proof covers that credential and nothing else in the entry. `subject`, `content`, `assertion`, `classification`, `record`, and `verification` are never covered by any proof, and lifecycle changes to them do not invalidate one.
- The HCP Provider MUST NOT alter a credential, or any member of an evidence item other than `verification`.
- The HCP Provider sets `verification` itself. It MUST NOT take it from a request, and MUST NOT emit it for a credential it has not verified.
- An evidence item never raises `assertedBy.assurance` by itself, whatever its `verification` ([3.11](#311-actor-invariants), invariant 15). An entry is recorded as `cryptographically-verified` only under the VC Evidence Profile, when the credential that is its content passes validation ([14.6](#146-ingest)).
- An HCP Provider that does not conform to the VC Evidence Profile ([14](#14-vc-evidence-profile)) MUST reject with invalid request ([5.5](#55-errors)) a write carrying an evidence item whose `role` is `content`. It MAY accept `supports` items, which it preserves and does not interpret.
- An evidence item of a `type` the HCP Provider does not recognize is preserved and not interpreted ([A.3](#a3-extension-points)).

Under the VC Evidence Profile, a `supports` credential is verified on ingest and its status kept; a failure is recorded, not rejected ([14.8](#148-supporting-credentials)). An HCP Provider that does not conform to that profile records no `verification`.

## 4.2.3 Relationships

`record.relationships` records how an entry relates to other entries held by the same HCP instance.

| Type | Meaning | Effect in this draft |
|----------------|------------------------------------------------------------------|----------------------|
| `derivedFrom` | This entry was inferred or composed from the target | None; informational |
| `supersedes` | This entry replaces the target | Always an authorized replacement within create or revise under 4.2.6; the target is deprecated, subject to lifecycle precedence ([4.2.4](#424-status)). Never informational only |
| `contradicts` | This entry and the target cannot both be true | The conflict rules in 4.7 |
| `duplicates` | This entry states the same thing as the target | None; informational |

Requirements:

- Imported relationships are preserved as historical records under 5.4.3. The following rules for fresh assertion, assigning initiator/time, target access and immediate effects do not re-assert or replay those records.
- A relationship is asserted by an HCP Client with a create or revise ([5.2.3](#523-create), [5.2.4](#524-revise)), by a Management Client, or by the HCP Provider under the Memory Manager Profile ([15](#15-memory-manager-profile)). The provider records `assertedBy` (the role, as in 3.9, and identifier of the asserting party) and `recordedAt`. It MUST NOT take either from a request.
- Every fresh `supersedes` MUST be asserted within create or revise under 4.2.6, for every asserting role. A standalone operation attempting it MUST fail with not authorized; it MUST NOT silently succeed as an informational relationship. Other relationships retain their existing requirements.
- An HCP Client MAY assert a relationship only to an entry in a category its grant authorizes it to read. Any other target fails with not authorized ([5.5](#55-errors)), without disclosing whether the target exists.
- A `contradicts` relationship is symmetric: the provider records it on both entries. It MAY carry a proposal for resolving the conflict, which changes nothing until the Context Subject accepts it ([4.7.4](#474-proposals)).
- When either entry in a `contradicts` relationship is revised, a relationship asserted by an HCP Client is removed unless the revision asserts it again, and a relationship asserted under the Memory Manager Profile is kept only if the provider's method still finds the conflict ([15.3](#153-re-evaluation)).
- A Context Client receives a relationship only where its target is disclosed in the same response, with the target named by its `ref` ([7.4](#74-disclosures-to-context-clients)). When it asserts a relationship, it names the target by its `ref`.

## 4.2.4 Status

`record.status` is the entry's lifecycle state. A change of status never creates a version ([4.2.1](#421-mutability)).

| Status | Meaning | Entered when | Left when | Context Client |
|------------------------------|-----------------------------------|------------------------------------------------|----------------------------------------|----------------|
| `active` | Current and usable | Created; or returned to by the transitions in 4.7.3 and below, subject to retained deprecation and lifecycle precedence | Any other transition | Reads it |
| `deprecated` | Replaced or set aside | An authorized `supersedes` replacement ([4.2.3](#423-relationships)); acceptance of a conflicting entry ([4.7.3](#473-resolution)) | A revision | Cannot read it |
| `conflicted` | Held until a conflict is resolved | 4.7.2 | Authorized replacement or resolution under 4.7 | Cannot read it |
| `expired` | Its content no longer holds | Its `assertion.validUntil`, or its credential's `validUntil` ([14.2](#142-credential-and-signature-boundary)), has passed | A revision whose validity has not passed | Cannot read it |
| `revoked` | Its content credential's issuer has revoked it | The status of its content credential shows it revoked ([14.7](#147-credential-status)) | A revision carrying a new credential | Cannot read it |
| `suspended` | Its content credential's issuer has suspended it | The status of its content credential shows it suspended ([14.7](#147-credential-status)) | The issuer lifts the suspension, applying the retained deprecation and precedence rules below; or a revision carrying a new credential | Cannot read it |
| `deleted` | Withdrawn, and still held | Withdraw ([5.2.5](#525-withdraw)); rejection in a conflict ([4.7.3](#473-resolution)) | Hard deletion ([5.4.2](#542-hard-deletion)), which removes the entry | Cannot read it |

- A Context Client reads only `active` entries. A query never returns an entry in another state, and a get entry by `ref` for one MUST fail with not authorized ([5.5](#55-errors)), exactly as for an entry that does not exist.
- The Context Subject sees entries in every state, through a Management Client and in export ([5.4.1](#541-export)).
- `expired` is set lazily, as a grant's expiry is ([8.1](#81-required-log-events)). Expiry takes effect when the validity passes, whatever the HCP Provider's state: the provider MUST NOT disclose an entry whose validity has passed, whether or not it has set the status yet. It MUST set `expired`, and append a `context.expired` event, within the deadlines of 8.1, which count only time during which the provider is running.
- `expired` takes precedence over `active`, `deprecated`, `conflicted` and `suspended`; `revoked` over every state but `deleted`; `suspended` over `active`, `deprecated` and `conflicted`; `deprecated` over `conflicted` and `active`; `deleted` over all. A deleted entry is held in full until it is hard-deleted.
- Deprecation is retained entry lifecycle state, even when another status is visible. The provider MUST emit `record.deprecated: true` whenever deprecation is masked by `expired`, `revoked`, `suspended` or `deleted`. It MAY also emit it with `status: deprecated`; that status itself establishes deprecation. The marker MUST be absent with `active` or `conflicted`, and false or null is invalid. This covers both deprecation of an already blocked entry and a later condition masking an already-deprecated entry. Exports and imports preserve it without needing the replacement entry or its relationship to be present.
- Lifting suspension on a deprecated entry MUST yield `deprecated` unless a higher-priority condition remains. Removing a conflict or changing the replacement cannot clear this deprecation. Only a successful authorized revision of the target itself may clear it for the new current state; retained historical records are not rewritten, and any newly applicable deprecation still applies. Historical-version records MUST NOT overwrite the current entry's lifecycle state.
- The marker is provider-maintained, not a content-write input. Create, revise and withdraw MUST reject caller-supplied `record.deprecated`, including false or null, as invalid request ([5.5](#55-errors)). Import validates and preserves it under 5.4.3.
- `revoked` and `suspended` are set without delay once the provider establishes the status ([14.7](#147-credential-status)), and each change is recorded as a `context.credentialStatus` event ([8.1](#81-required-log-events)).

## 4.2.5 Basis

An assertion is judged by what it was drawn from. `assertion.basis` records that, so that the Context Subject, and a client that receives the entry, can judge it. It is part of the assertion: it belongs to a version, and it is disclosed with the entry ([7.4](#74-disclosures-to-context-clients)).

**Template: the `assertion.basis` member**

    "basis": {
      "drawnFrom": ["conversation | document | observation | assessment | entries"],
      "task": "{the task during which the assertion was made}",
      "setting": "{where it was made, such as a classroom or a clinic visit}",
      "rationale": "{why, in words the Context Subject can read}"
    }

| Member | Rule |
|--------------|------------------------------------------------------------------|
| `drawnFrom` | The kinds of material the assertion was drawn from. The set is open; the values above are defined. `entries` means other entries, which the asserting client SHOULD also name by `derivedFrom` relationships ([4.2.3](#423-relationships)). |
| `task`, `setting`, `rationale` | Natural language. Each is optional. |

- A `model-inferred` entry SHOULD carry `assertion.basis`. An entry of any other declaration type MAY.
- `assertion.basis` MUST NOT identify any party other than the Context Subject, and MUST NOT carry an identifier of a client, a grant, a conversation, or a document. Who made the assertion, and where, is recorded in `record.provenance` ([3.5](#35-provenance-layers)), which is withheld from Context Clients ([7.4](#74-disclosures-to-context-clients)). The HCP Provider cannot check free text against this rule; the submitting HCP Client is responsible for it.

## 4.2.6 Use Policy and Permitted Purposes

A use policy limits the purposes for which the content of an entry version may be disclosed. It is separate from authority over the content itself: who may write or correct an entry, who may restrict how it is used, and who may receive it are three different questions, answered by different rules ([3.11](#311-actor-invariants), invariants 16–22). Each content version carries its own policy, and the restrictions on one version are not lost when another is written. The wire contract is `2.0-draft-4` ([1.7](#17-conformance-identifiers), [9.3](#93-general-requirements)).

Worked outcomes of these rules, usable as test cases, are listed in G4.

### 4.2.6.1 The Policy Object

Every stored content version MUST carry `usePolicy`, an object with exactly one member, `rules`. `rules` is an object with two optional members, `principal` and `issuer`, and no others. Each rule present is an object containing exactly `permittedPurposes`, an array of distinct purpose codes ([6.1.5.2](#6152-purposes)). Unknown members anywhere in `usePolicy` MUST be rejected.

- An absent rule imposes no additional purpose limit.
- An empty `permittedPurposes` permits no disclosure purpose.
- Rules restrict access; they never grant it.
- Purpose codes are compared as exact strings ([6.1.5.2](#6152-purposes)).

**Example: stored policy on an issuer-attested version**

    { "rules": {
        "principal": { "permittedPurposes": ["https://purposes.example/care"] },
        "issuer": { "permittedPurposes": ["https://purposes.example/care", "https://purposes.example/research"] }
    } }

A rule is a restriction the protocol enforces. It is not proof of a legal obligation.

### 4.2.6.2 Who Controls Each Rule

Who controls a rule follows from the version; a caller cannot choose it.

- **The principal rule** is controlled by the instance's Authorizing Principal, through authorized management ([5.4.4](#544-principal-policy-access)). A delegate acts on it only within the limits of 5.4.4 and 17.4.
- **The issuer rule** is permitted only on an `issuer-attested` version, and is controlled by that version's established issuer.

For an `issuer-attested` version, its **established issuer** is the identifier in `record.provenance.assertedBy.id`, compared as an exact string whatever the version's recorded assurance. The established issuer identifies which restrictions to preserve and combine. It does not upgrade assurance, and it does not authenticate a caller: administering the rule directly still requires the current verified issuer binding of 5.2.9, including for imported or `unverified` versions.

Source labels and ordinary authorship confer no authority to administer a policy.

### 4.2.6.3 Policy Set on a Content Write

A create or revise sets the new version's policy through two bounded inputs, never by supplying `usePolicy` itself ([4.2.6.8](#4268-retired-fields-portability-and-extension)).

**Narrowing on a write.** Create and revise accept an optional `narrowPurposes`, an array of distinct purpose codes, valid for every declaration type, including `issuer-attested` writes.

- It intersects the new version's inherited principal rule. It cannot widen or remove a principal restriction.
- Where it is omitted, the inherited rule is preserved. A create starts without a principal rule, except for a superseding replacement ([4.2.6.4](#4264-superseding-replacements)).
- The content, this narrowing and their required audit MUST commit together.
- The contributor recorded is the client that actually wrote, not an explicit policy decision by the person.

**Issuer terms on a write.** An authorized `issuer-attested` write may also supply `issuerPurposes`, an array of distinct purpose codes or null.

- An array sets the new version's issuer rule; null removes it from the new version.
- Where it is omitted, the new version inherits the current version's issuer rule if the established issuer is the same, and otherwise has no issuer rule.
- Where `narrowPurposes` and `issuerPurposes` are both supplied, they MUST take effect atomically.
- `issuerPurposes` together with an explicitly supplied declaration type other than `issuer-attested` is invalid request ([5.5](#55-errors)).
- Where a revision supplies `issuerPurposes` and inherits its declaration type, the provider MUST still check the effective type and the caller's current issuer authority. A stored type other than `issuer-attested`, or insufficient issuer authority, MUST produce not authorized ([5.5](#55-errors)), revealing neither the stored type nor the issuer. A revision that does not supply `issuerPurposes` is not subject to this check.
- Existing attestation authority ([3.7](#37-statements-attributed-to-the-context-subject), [14.10](#1410-attestation-authorizations)) suffices to set the terms of a new version. It does not authorize direct policy administration ([4.2.6.5](#4265-direct-changes-to-a-rule)).

**Revisions and issuer integrity.** These checks apply to every caller. Failure is not authorized ([5.5](#55-errors)), revealing neither the stored declaration type nor the issuer.

- A revision MUST NOT make a version `issuer-attested` unless the current version is already `issuer-attested` by the same established issuer.
- A revision of an `issuer-attested` current version MUST remain `issuer-attested` by that issuer or its authorized attestation client.

An issuer's attestation about an entry the person stated or a model inferred, and the person's correction to an attestation, are separate assertions, each created under its own write authority. Neither takes over the other's entry history.

### 4.2.6.4 Superseding Replacements

**What a replacement is.** Every freshly asserted `supersedes` ([4.2.3](#423-relationships)) requests a real replacement. There is no informational fallback. Its authorization, the policy it inherits and its lifecycle effects MUST NOT depend on whether the replacement and its target record the same asserter identifier.

**What it inherits.** When a create or revise asserts `supersedes`, the provider MUST intersect the new version's principal rule with the current principal rule of every target, evaluated at commit, before applying `narrowPurposes`.

- On a revision, the replacement's own inherited principal rule also remains in the intersection.
- An absent rule adds no limit. An empty intersection permits no content disclosure.
- A target's rule applies even if the target is already deprecated, or lifecycle precedence keeps it in another state.
- No issuer rule is copied, and no transitive relationship is followed.
- Inheritance creates no ongoing coupling: later changes to a target do not edit the replacement's policy.

**Absence must be established.** A required inherited principal restriction that is unknown or cannot be enforced, including one awaiting faithful conversion under 4.3, MUST NOT be treated as absent or replaced by an editable empty rule. Before committing a revision or a superseding write, the provider MUST establish and enforce every required inherited principal restriction, including the revised entry's own inherited rule. If it cannot, the whole write MUST fail with not authorized ([5.5](#55-errors)), with no partial change to content, policy or lifecycle, and no audit event of a successful write. This copies no target's issuer rule, and does not alter recovery for an earlier or uncertain commit ([5.6](#56-completion-and-response-disclosure), [9.6](#96-idempotency)).

**Authority to replace.** The existing conditions on access to targets, for each role, and on the effects of relationships still apply. In addition:

- Besides write authority for the replacement, the same named execution purpose MUST have current write coverage for every current category of every `supersedes` target, and for the target itself, whatever its current status and whether or not that status will change.
- This additional check does not apply to other informational relationships or proposal peers, which still need only their existing authorized access to the target, nor to ordinary conflict quarantine ([4.7.2](#472-consequences)).
- A `contradicts` relationship alone does not authorize self-replacement ([4.7](#47-conflicts)).
- A failed target check MUST reject the whole write with not authorized, without identifying hidden categories or the target's state.

**Committing a replacement.** The replacement content, the restrictions it inherits, the authorized lifecycle changes to its targets (including retained deprecation) and the required audit MUST commit together. Target eligibility, policies and category authority MUST reflect the same commit decision, ordered with concurrent revisions, recategorization and policy changes. No separate `policy` action, and no disclosure of any rule, is needed to preserve these restrictions. Inheritance grants neither authority to change a target nor authority to disclose the replacement. New assertions that supersede nothing, and informational relationships, inherit no policy automatically.

### 4.2.6.5 Direct Changes to a Rule

A rule can be changed in place, without a new content version, in two ways only:

- **By management.** The principal rule of a selected version may be added, widened, narrowed or removed through management ([5.4.4](#544-principal-policy-access)), within the limits on delegates there. Management never changes an issuer rule.
- **By the issuer.** A currently authenticated direct issuer may inspect its own version's issuer rule, and narrow it, under a separately approved `policy` action ([5.2.9](#529-issuer-policy-access)). It never widens or removes that rule in place: only the Context Subject loosens a restriction without a new version.

Neither path replaces the whole policy, and neither changes the content, the content version, its provenance or its confirmations. Each change MUST append `context.restricted` with the target version, the rule kind, the prior and new rule, and the real initiator ([8](#8-audit)).

An issuer may still re-attest with different terms, wider or narrower, under its existing write authority. That creates a new content version, which inherits no confirmations. The `policy` action governs in-place edits and administrative inspection; it does not govern every later disclosure of the same facts.

### 4.2.6.6 Disclosure of Earlier Versions

When a Context Client reads a selected version N of an entry whose current latest content version is C, its purpose MUST satisfy:

- the principal rule of N and the principal rule of C;
- N's issuer rule, where present;
- C's issuer rule, only where N and C are `issuer-attested` by the same established issuer.

Established issuer identifiers are compared exactly, never by display name or source label. Equality here is only a restrictive test: it neither authenticates a caller nor upgrades assurance. The same applies to imported histories. A later issuer does not acquire control of an earlier statement by the person, or of another issuer's attestation. Current grants, standing rules, target reach, lifecycle, validity, minimization and copy deadlines still apply. Management disclosure keeps its separate authority.

A narrower latest principal rule restricts all history. Widening it does not rewrite the limits on older versions, and a broader latest issuer rule cannot override the selected version's own rule.

These rules apply equally to fresh historical reads, delayed content-bearing write results and retries ([5.6](#56-completion-and-response-disclosure), [9.6](#96-idempotency)). A change that takes effect MUST permanently invalidate every affected prepared or retained response; restoring the earlier rule does not revive it. Revision, recategorization, policy change and release MUST be ordered so that inherited rules and category authority reflect the state at commit, and no invalidated prepared result escapes. No particular storage or locking mechanism is required.

### 4.2.6.7 Changing Content Is Separate

Use-policy rules MUST NOT prevent an otherwise authorized revision or withdrawal of content, even where the permitted purposes before and after are empty or share nothing ([3.11](#311-actor-invariants), invariant 20).

- Revising or withdrawing a whole entry requires current `write` authority for every current category and for the target, under one named execution purpose approved for each required category ([6.1.5.2](#6152-purposes)). Where any is missing, the request fails with not authorized, without revealing the category.
- Applicable checks on versions, rejection and lifecycle remain. The issuer-integrity checks in 4.2.6.3 restrict revisions; they do not restrict the person's otherwise authorized withdrawal of an attestation.
- A person's correction requires explicit current write authority. Signing in to management alone is not enough.
- Permission to make a change does not authorize disclosure of the content.

### 4.2.6.8 Retired Fields, Portability and Extension

**Retired fields.** `assertion.permittedPurposes` and `classification.permittedPurposes` are retired, for stored entries and for writes.

- Either field on a write, including with a null or empty value or mixed with the new form, MUST produce invalid request. Neither is preserved as an ignored extension.
- A content write MUST NOT accept a caller-supplied `usePolicy` in place of `narrowPurposes` and `issuerPurposes`.
- Import MUST reject each entry that uses the retired entry schema `https://hcp.example/spec/entry/2.0`, or either retired field, even where an entry under the old schema carries no purpose list.
- Domain data inside `content` is not a retired HCP field.

**Export and import.** An exported version carries its actual `usePolicy`. Import MUST preserve each rule's kind and the version it belongs to, and MUST reject an entry whose restrictions cannot be enforced. It never relabels an issuer restriction as one the principal controls. A supported export in the new format MUST be importable without a computed disclosure field: the effective-purpose projection exists only in 7.4, never in stored entries, management views or exports.

**Extension.** This draft defines these two rule kinds only. Any further restrictive semantics need explicit support and a defined composition; ignored extension members are not safe extensibility. A portable delegation of issuer policy, and bulk edits to historical versions, are later work ([P1.4](path-to-v2-final.md#p14-later)).

## 4.3 One Form, and Conversion from v1

The structure in 4.2 is the only form in which an HCP Provider emits an entry.

- An HCP Provider MUST emit entries only in the form specified in 4.2, with `schema` set as specified there.
- An HCP Provider MAY accept entries written under v1, in v1's grouped form or its flat form, through import only. It MUST declare every entry schema it accepts in its discovery document as `accepts_entry_schemas` ([19](#19-discovery-document)).
- A context operation ([5.2](#52-context-operations)) carrying an entry in any form other than 4.2 MUST be rejected with invalid request ([5.5](#55-errors)).
- An HCP Provider MUST remain able to read entries in any form it has previously written.

**Retained data from the earlier `2.0` contract.** An upgrade MUST NOT discard retained data or silently widen its permitted uses. Before serving a retained entry under this draft's contract, the provider MUST preserve the old effective restrictions for every retained version in the new representation; if it cannot do so, it MUST withhold that entry from Context Clients rather than treat missing converted rules as unrestricted. This requirement does not enable old-format writes or imports rejected by 4.2.6, require a particular storage migration, or authorize reconstruction of retained retry responses under a different contract ([9.6](#96-idempotency)).

Conversion MUST use the following mapping, preserving rule kinds and version associations: apply the old entry-wide `classification.permittedPurposes` as a principal rule on every retained version. For each version, its old `assertion.permittedPurposes` becomes the issuer rule if issuer-attested; otherwise it is intersected into that version's principal rule. An absent list contributes no limit; an empty list remains an empty limit. If the provider cannot establish the old restrictions or enforce them after conversion, it MUST fail closed for Context Client disclosure. Ordinary principal or issuer policy administration MUST NOT release data withheld because its original restrictions could not be faithfully converted or enforced. Withholding ends only when that preservation and enforcement are established; no particular internal representation of the block is required. An amended export MUST preserve those restrictions and their controllers for every included version; if an otherwise-included entry or requested version cannot be represented faithfully, the export MUST fail without an export document ([5.4.1](#541-export), [9.4.8](#948-export)). It MUST NOT silently omit that record or replace an issuer restriction with a principal-controlled fallback, including an empty principal rule. Conversion changes neither content versions nor their provenance, assurance or confirmations; it is not a content revision or a new authorization to widen policy.

This draft's eligibility and permanent affected-response invalidation rules ([4.2.6](#426-use-policy-and-permitted-purposes), [9.6](#96-idempotency)) apply when converted data becomes available; an old prepared or retained response MUST NOT escape those checks merely because its stored representation predates this draft.

**Conversion from v1.** An HCP Provider that accepts a v1 entry converts it to the form in 4.2:

- Conversion is not a revision. It does not increment `record.version`, does not create a version, and does not append a `context.revised` event.
- Conversion initializes each version's `usePolicy` as `{ "rules": {} }`, because the defined v1 entry form has no HCP purpose-rule fields. A provider MUST NOT use this initialization to drop any additional restriction it had applied to retained data; it preserves and enforces that restriction or withholds Context Client disclosure. The same preservation and export-failure requirements above apply.
- Conversion leaves the provenance v1 recorded unaltered, under the mapping below. It adds no confirmation record.
- Every v1 asserter is recorded with assurance `unverified`, because v1 did not record how the asserter was identified. The one exception is an entry whose content is a credential that the provider validates at conversion under the VC Evidence Profile ([14.6](#146-ingest)), which is recorded as `cryptographically-verified`.
- v1's `userVerified` creates no confirmation record and gives the entry no standing in a conflict ([4.7.1](#471-standing)). A v1 entry that was `user-declared` therefore has no standing until the Context Subject confirms it ([3.8](#38-confirmation)).
- The provider records the conversion in `record.conversion`. The Context Subject's own access shows it, and it is withheld from Context Clients ([7.4](#74-disclosures-to-context-clients)).
- The HCP Provider SHOULD offer the Context Subject, through a Management Client, a way to confirm converted entries whose `record.conversion.unmapped` carries `userVerified: true`. A confirmation so made is an ordinary confirmation record ([3.8](#38-confirmation)).

**Template: `record.conversion`, on an entry converted from v1**

    "conversion": {
      "from": "{v1 entry schema}",
      "convertedAt": "{date-time}",
      "convertedBy": "{provider-identifier}",
      "unmapped": { "userVerified": true }
    }

`unmapped` holds, verbatim, every v1 member that has no place in the form in 4.2.

| v1 field | v2 field |
|-----------------------------------------|------------------------------------------------------------------|
| `credentialType` | Removed. `NLPreference` becomes `content.profile` set to the General Context Profile ([11](#11-general-context-profile)); `VerifiablePreference` becomes an evidence item whose `role` is `content` ([14](#14-vc-evidence-profile)). |
| `claim.subject.id`, `claim.credentialSubject.id` | `subject.id` |
| `claim.subject.preference` | `content.value` |
| `claim.subject.relationship` | `subject.relationship` |
| `claim.issuer`, `claim.issuanceDate` | Removed |
| `claim.expirationDate` | `assertion.validUntil` |
| `record.category`, `record.dimension` | `classification.categories`, holding the one category; `classification.dimension` |
| `record.declarationType` | `assertion.declarationType`; `user-declared` becomes `person-declared` |
| `record.confidence` | `assertion.confidence` |
| `record.status`, `record.version` | Unchanged |
| `record.previousVersion` | Removed |
| `record.provenance.capturedBy` | `record.provenance.assertedBy.id`, with assurance as above |
| `record.provenance.capturedAt` | `record.provenance.assertedAt` |
| `record.provenance.source` | Unchanged; `user-input` becomes `person-input` |
| `record.provenance.userVerified` | `record.conversion.unmapped` |

v1 recorded neither the submitting client nor the grant. Where the HCP Provider cannot establish them, it records `submittedByClient` and `authorizedUnder` as the import that carried the entry ([5.4.1](#541-export)), and `recordedByProvider` and `recordedAt` as itself and the time of conversion.

## 4.4 Declaration Types

`assertion.declarationType` records what kind of party asserted the content of an entry; `record.provenance.assertedBy.id` records which one ([3.5](#35-provenance-layers)). It is never omitted and never null.

| Value | Meaning |
|---------------------|------------------------------------------------------------------|
| `person-declared` | The Context Subject stated it |
| `model-inferred` | A model derived it from the Context Subject's activity, without the Context Subject having stated it |
| `issuer-attested` | A party other than the Context Subject and other than an inferring model asserted it — a credential issuer, an institutional integration, or an assessing platform. What another private person says about the Context Subject is not `issuer-attested` ([3.7](#37-statements-attributed-to-the-context-subject)) |

- `assertion.confidence` is required and non-null only for `model-inferred` entries. For `issuer-attested` entries the assurance is the proof of a credential that is the entry's content ([14](#14-vc-evidence-profile)), or otherwise the recorded provenance, not a confidence estimate.
- Where `assertion.declarationType` is `model-inferred`, the model is identified as set out in 3.5. A confidence value is not interpretable without knowing what produced it, and a Context Subject deciding whether to accept a quarantined inference ([4.7.3](#473-resolution)) is entitled to know what made it. A `derivedFrom` relationship ([4.2.3](#423-relationships)) can name the entries an inference was drawn from, and `assertion.basis` what else it was drawn from, the task and the setting ([4.2.5](#425-basis)).
- Confidence is its asserter's own estimate. Values from different asserters are not comparable: `high` from one model and `high` from another say nothing about each other. An HCP Provider MUST NOT use confidence values from different asserters as an input to relevance ordering ([7.3](#73-relevance-ordering)) or to standing ([4.7.1](#471-standing)).
- `issuer-attested` is the expected value for an entry whose content is a credential, but it is not restricted to them. An entry captured from an institutional integration without a credential is `issuer-attested` even though nothing signs it; in that case `record.provenance.source` and `record.provenance.assertedBy` are the only evidence of the assertion, and implementations SHOULD NOT treat it as carrying the assurance a validated credential would.
- A declaration type supplied by a caller does not by itself establish that the Context Subject made the assertion ([3.7](#37-statements-attributed-to-the-context-subject)). Confirmation is recorded separately from declaration type ([3.8](#38-confirmation)): a Context Subject can confirm an `issuer-attested` entry is about them without having asserted its content.

**Conflicts involving issuer-attested entries.** An `issuer-attested` entry is never quarantined ([4.7](#47-conflicts)). Against an unconfirmed `model-inferred` entry it stands, and the inference is quarantined: an institution's record outranks a model's guess. Against the Context Subject's own declaration it is a real and consequential case — a measured result against what someone says about themselves — and which should prevail is not obvious. It depends on the domain, on what the claim is being used for, and on how much the Context Subject contests it. Neither entry is quarantined, and the conflict is never settled by the provider: it is surfaced to the Context Subject, who may withdraw their own entry or take the matter up with the issuer ([4.7](#47-conflicts)). A personal correction therefore never silently rewrites an attestation, and an attestation never silently overrides the person.

## 4.5 Category Vocabulary

Categories are the primary unit of access control. Every HCP entry belongs to one or more categories, listed in `classification.categories`. Grants are scoped to categories ([6](#6-authorization)). A grant reaches an entry when it covers any one of the entry's categories, so a second category widens which clients may receive the entry. For that reason:

- An HCP Client MAY assign on create only categories its grant authorizes it to write ([5.2.3](#523-create)). It MUST NOT add a category to an existing entry.
- Adding or removing a category on an existing entry is a governance operation of the Authorizing Principal ([4.2.1](#421-mutability), [5.4](#54-governance-operations)).
- Where a standing rule denies a Client Operator any of an entry's categories, the entry MUST NOT be disclosed to that operator's clients, whichever category a request names ([6.3](#63-standing-rules)).
- An entry's default sensitivity is the highest default sensitivity among its categories ([7.6](#76-use-until)).
- A disclosure lists only those of the entry's categories that the requesting grant covers ([7.4](#74-disclosures-to-context-clients)).

An entry is in each of its categories. A requirement that applies to entries in a category applies to every entry that lists it, whatever its other categories ([16](#16-health-and-education-context-profiles)).

The following categories are registered, as version 2 of the category registry ([A.1](#a1-registries)). The registry is versioned separately from this specification, and an implementation declares the registry version it uses in its discovery document as `category_registry` ([19](#19-discovery-document)). This vocabulary is provisional; it is drawn from the use cases and domains represented at the Global Memory Workshop and has not yet been pressure-tested across sectors. Cross-sector SME engagement is the intended mechanism for expanding and validating it ([P1](path-to-v2-final.md#p1-roadmap)).

Implementers may define custom categories. A custom category MUST be an absolute URI under a domain its definer controls, so that two definers cannot collide. Custom categories are not portable across HCP implementations without bilateral agreement.

An HCP Provider MUST reject with invalid request ([5.5](#55-errors)) a write any of whose `classification.categories` is neither a registered category it holds nor a custom category it supports. It declares both in `supported_categories` ([19](#19-discovery-document)), describing each one: its name, a description, its default sensitivity, and the registry it comes from, or its definer for a custom category. A client choosing categories, and an Authorization Service showing a grant request, can then show what each category means. The Authorization Service MUST describe each requested category to the Authorizing Principal as the HCP Provider describes it, not as the client does ([6.1.6](#616-authorization-is-distinct-from-authentication)).

A custom category MUST declare a default sensitivity of Medium or High. Low is reserved for registered categories, whose sensitivity the registry sets.

`classification.categories` determines which grants reach an entry ([4.2.1](#421-mutability)); a custom category's description and sensitivity are declared by each provider that supports it, so two implementations agree on what access it implies only where they declare it alike.

| Category Slug | Description | Default Sensitivity |
|------------------------------|----------------------------------------------------------|-------------------|
| `general_preferences` | Communication style, formatting, language preferences | Low |
| `goals_and_constraints` | Long-term goals, time constraints, stated priorities | Low |
| `health_context` | Medical conditions, accessibility needs, medications | High |
| `education_learner_profile` | Mastery state, learning preferences, pacing | Medium |
| `work_context` | Role, tools, professional preferences | Medium |
| `shopping_preferences` | Stated shopping preferences: sizes, brands, materials, price ranges | Low |
| `purchase_history` | Past purchases, and inferences drawn from them | Medium |
| `values_and_ethics` | Stated ethical commitments, content boundaries | Medium |
| `location_context` | Geographic preferences and constraints | Medium |
| `coordination_context` | Scheduling rules, availability, relationship constraints | Medium |

Sensitivity levels inform default sharing behavior but do not override the grants the Authorizing Principal has made.

**Version 2 of the registry.** Version 1 registered `purchase_history_preferences` (Low). Version 2 replaces it with `shopping_preferences`, for preferences the person states, and `purchase_history`, for what they bought and what can be inferred from it. Purchases are a well-known route to sensitive inferences, such as a pregnancy, a health condition, a religion or a person's finances, and an inference drawn from purchases rarely carries the category it reveals ([G5.8](guides.md#g58-shopping-agents)). An HCP Provider that moves from version 1 to version 2:

- Replaces `purchase_history_preferences` with `purchase_history` on each entry that carries it, the safer reading of the old category, and records a `context.recategorized` event for each ([4.2.1](#421-mutability)). The Authorizing Principal can move an entry that is a plain stated preference to `shopping_preferences`, as a governance operation ([5.4](#54-governance-operations)).
- Replaces `purchase_history_preferences` in each authorization detail with both new categories, so that the grant reaches what it reached before. Where the detail carries `onwardSharing`, it becomes two details with the same actions, purposes and narrowing: one with `shopping_preferences` in place of the old category, which keeps `onwardSharing`, and one for `purchase_history` alone, without it ([6.1.5](#615-grant-representation)). Losing onward sharing for `purchase_history` narrows the grant, so it needs no new approval, but the Authorizing Principal MUST be told of it ([18.4](#184-person-facing-capabilities)). Each grant so changed is recorded as a `grant.narrowed` event ([8.1](#81-required-log-events)).
- Applies the same mapping to an entry imported with the version 1 category ([5.4.3](#543-import)).
- Refuses a new grant request that names `purchase_history_preferences`: with `invalid_scope` for a scope string ([13.3](#133-grant-request)), and with invalid request for an authorization detail ([5.5](#55-errors)). It does not map the request, because the client would not know that it had been given both new categories, and onward sharing for only one of them.

## 4.6 Content Received Before a Grant

Content destined for an HCP instance that arrives before a grant authorizing its handling exists MUST NOT produce an entry, an audit event on the Context Subject's log, or any state visible to a Context Client. It is not yet part of the Context Subject's context. How such content is held, if at all, is outside this specification; the health guide describes one safe pattern ([G3](guides.md#g3-health-guide)).

## 4.7 Conflicts

Core defines what happens when two entries conflict. Two entries conflict when a freshly asserted `contradicts` relationship links them ([4.2.3](#423-relationships)), whether an HCP Client, a Management Client, or the HCP Provider asserted it. Imported historical relationships alone do not establish a new unresolved conflict or trigger status changes ([5.4.3](#543-import)). How a provider independently finds conflicts itself is defined by the Memory Manager Profile ([15](#15-memory-manager-profile)). An HCP Provider that accepts `model-inferred` entries MUST conform to the Memory Manager Profile.

What a conflict changes depends on the declaration types of the two entries:

| Entries in conflict | Consequence |
|----------------------------------------|------------------------------------------------------------------|
| `person-declared` and `model-inferred` | 4.7.2 |
| `issuer-attested` and `model-inferred` | 4.7.2, with the `issuer-attested` entry treated as authoritative |
| Two `model-inferred` entries, same asserter | 4.7.2; a later inference alone does not replace the earlier one |
| Two `model-inferred` entries, different asserters | 4.7.2 |
| Any other pair: `person-declared` and `issuer-attested`, two `person-declared`, two `issuer-attested` | No status changes. The conflict is surfaced to the Context Subject ([4.7.2](#472-consequences)) |

"Same asserter" means the same `record.provenance.assertedBy.id` on the current versions. The HCP Provider MUST NOT set `record.status` to `conflicted` on an `issuer-attested` entry ([4.4](#44-declaration-types)), and MUST NOT compare confidence values across asserters to decide a conflict ([4.4](#44-declaration-types)).

**Explicit replacement.** Self-replacement requires `supersedes` within an authorized create or revise ([4.2.6](#426-use-policy-and-permitted-purposes)), not merely a `contradicts` relationship or provider-detected conflict. For a pair covered by a superseding replacement authorized in that same write, the replacement rules determine the pair's status effects; 4.7.2 MUST NOT additionally quarantine either entry because of that pair. A failed replacement rejects the whole write; it is not downgraded to an informational relationship. Other unresolved conflicts and lifecycle precedence remain effective. A contradiction involving an already-deprecated entry MUST NOT, by itself, quarantine the other entry or reactivate the deprecated entry.

Whatever the pair, the HCP Provider appends `conflict.detected` and surfaces the conflict ([4.7.2](#472-consequences)). Where an explicit replacement settles that pair, it also appends `conflict.resolved` in the same commit, with transition `superseded`, regardless of asserter identity. No unresolved conflict remains for that pair. A replacement currently conflicted solely because of that pair MUST return to `active` when no other unresolved conflict or lifecycle restriction prevents it; resolution does not clear retained deprecation. A conflict that changed no status and was not settled by a replacement stays recorded while the `contradicts` relationship stands, and is resolved with transition `ended` when either entry is withdrawn, rejected, or revised so that the conflict no longer holds; the Context Subject may also keep both ([4.7.3](#473-resolution)).

A provider never selects a replacement merely because it detects a conflict. It may propose a resolution ([4.7.4](#474-proposals)) or apply an explicitly authorized replacement as above.

### 4.7.1 Standing

Which entry prevails in a conflict is decided by standing, not by declaration type alone. An entry is authoritative if it is a `person-declared` entry recorded as `authenticated` or `cryptographically-verified`, or if the most recent confirmation record on its current version is `confirmed` ([3.8](#38-confirmation)).

For an entry this provider holds by import ([5.4.3](#543-import)), only what this provider has established counts. Its assurance counts only where this provider verified the credential itself on import ([14.6](#146-ingest)), and its confirmations count only where this provider recorded them. Assurance and confirmations carried in the export remain the exporting provider's record and give no standing here, because this provider cannot tell a genuine export from an altered one ([21](#21-security-and-privacy-considerations)). The same holds for v1 entries converted on import ([4.3](#43-one-form-and-conversion-from-v1)).

### 4.7.2 Consequences

Subject to the explicit-replacement and already-deprecated-entry rules in 4.7, however a conflict is asserted, the following are required without variation:

- Where one entry is authoritative and the other is not, the HCP Provider MUST set the entry that is not authoritative to `conflicted`, and the authoritative entry MUST remain active.
- Where neither entry is authoritative — for instance, an `unverified` `person-declared` entry and a `model-inferred` entry — the HCP Provider MUST set both to `conflicted`, so that the Context Subject resolves the conflict ([3.7](#37-statements-attributed-to-the-context-subject)), except as the next item provides.
- Where neither entry is authoritative, and a Context Client asserted the conflict against an entry it did not itself submit (`submittedByClient` on the target's current version, [3.5](#35-provenance-layers)), the HCP Provider MUST set only the asserting client's entry to `conflicted`. The other entry keeps its status. One client therefore cannot take another's entry out of use by asserting that the two conflict. The exception ends where the provider's own method also finds the conflict ([15.2](#152-candidates)); both entries are then set to `conflicted`.
- The HCP Provider MUST NOT set an authoritative entry to `conflicted`.
- Where both entries are authoritative, no status changes. Conflicts between two of the Context Subject's own statements, confirmed or declared, are surfaced to them, never settled ([4.7](#47-conflicts)).
- The HCP Provider MUST append a `conflict.detected` event to the audit log, identifying both entries. This holds for every pair in 4.7, including those whose status does not change.
- A conflicted entry MUST NOT be returned to a Context Client in response to a query or a single-entry request. It remains visible to the Context Subject.
- The HCP Provider MUST surface the conflict to the Context Subject through the audit log, and MAY additionally surface it by notification.

### 4.7.3 Resolution

Resolution is an act of the Context Subject, performed through a Management Client. Automated resolution is not defined ([P1](path-to-v2-final.md#p1-roadmap)); a provider or client may propose one ([4.7.4](#474-proposals)).

A delegated resolution requires scope for every entry whose status, deprecation or conflict state the act must change ([17.4](#174-scope-and-grants-under-a-delegation)). If any required effect is outside scope, the whole act MUST fail opaquely before any mutation; it MUST NOT apply only the in-scope part.

Before the Context Subject resolves a conflict, the Management Client SHOULD show them, for each entry, its basis ([4.2.5](#425-basis)), declaration type ([4.4](#44-declaration-types)), standing ([4.7.1](#471-standing)), and permitted purposes ([4.2.6](#426-use-policy-and-permitted-purposes)), and any proposal with its rationale ([4.7.4](#474-proposals)). These are what a person needs to judge an inference, and what a proposal is required to say it weighed.

The acts are:

- **Rejecting an entry.** A rejection of the conflicted entry ([5.4](#54-governance-operations)). The provider appends a `rejected` confirmation record and sets the entry's `record.status` to `deleted`. Where the other entry is `conflicted` and has no other unresolved conflict, the provider MUST return it to `active`, subject to the rules on return below. It appends no confirmation record to it, because the person rejected one entry rather than accepting the other. An authoritative entry is unaffected.
- **Accepting an entry.** A confirmation of an entry in an unresolved conflict ([5.4](#54-governance-operations)). The provider appends a `confirmed` confirmation record. The accepted entry MUST become `active` unless another unresolved conflict or lifecycle restriction prevents it ([4.2.4](#424-status)); acceptance MUST NOT clear retained deprecation. Where the other entry is still `active` and is not authoritative, because only the asserting client's entry was quarantined ([4.7.2](#472-consequences)), the provider MUST set it to `conflicted`. Where another entry in the conflict was authoritative, the provider MUST deprecate that entry, retaining deprecation beneath any higher-priority status ([4.2.4](#424-status)), unless it is `issuer-attested`: an attestation is never deprecated by the person's acceptance of another entry. In that case acceptance deprecates neither entry, and the remaining disagreement stays surfaced and is treated as a conflict that changed no status for the keeping-both and ended-resolution rules ([4.7](#47-conflicts)); each is active only where its other conflicts and lifecycle state permit ([4.4](#44-declaration-types), [4.7](#47-conflicts)). The entry's `declarationType` and `assertedBy` are unchanged ([3.8](#38-confirmation)). The prior state remains available through version history.
- **Superseding both.** A revision of the entry the Context Subject wants to keep. The HCP Provider MUST re-evaluate the conflict against the revised entry ([4.2.3](#423-relationships)); where the revision no longer conflicts, any entry quarantined by it MUST return to `active`, subject to the lifecycle and other-conflict rule below.
- **Keeping both.** Where the conflict changed no status ([4.7](#47-conflicts)), the Context Subject may close it and keep both entries as they are, by the keep-both operation ([5.4](#54-governance-operations)). Where the two entries have no open conflict of that kind, the operation MUST fail with not authorized ([5.5](#55-errors)). The provider records the transition `dismissed` and keeps the `contradicts` relationship as history. The conflict is not surfaced again unless either entry is revised, when it is evaluated anew ([15.3](#153-re-evaluation)).

The HCP Provider MUST append a `conflict.resolved` event on any of these transitions. Confirmation outside an unresolved conflict remains governed by 5.4 and MUST NOT reapply the status effects of a previously resolved conflict, except where the Context Subject confirms an entry they had passed over, below.

Automatic return to `active` after a conflict ends is permitted only when it is currently `conflicted`, no other unresolved conflict keeps it quarantined, and lifecycle precedence ([4.2.4](#424-status)) permits it. Removing or re-evaluating a contradiction, or revising or withdrawing a replacement, MUST NOT reactivate a target deprecated by that replacement. A later authorized revision of the target itself follows 4.2.4.

Further rules govern a return to `active`:

- Under the Memory Manager Profile, the provider evaluates the entry again before it is disclosed ([15.3](#153-re-evaluation)). A contradiction found then is an unresolved conflict like any other.
- Where the Context Subject accepted one entry over another, the entry they passed over MUST NOT return to `active` because a different conflict ends. It stays `conflicted` until one of the two is revised, when the pair is evaluated anew, or until another act in this section or a withdrawal changes its status.
- The Context Subject may change their mind. Where they confirm an entry they had passed over, and it is still `conflicted` on that account, the confirmation has the effects of accepting it, with its `conflict.resolved` event: it becomes `active` and the entry they first accepted is deprecated, under the same conditions and exceptions as **Accepting an entry** above. Confirming the first entry again changes no status.

Where an authoritative entry is deleted while a conflict is outstanding, the conflicted entry MUST remain conflicted. It does not become authoritative by the removal of what it contradicted.

### 4.7.4 Proposals

A proposal says how its author would resolve a conflict, and why. It is carried on the `contradicts` relationship ([4.2.3](#423-relationships)):

**Template: a proposal, on the relationship that records a conflict**

    "proposal": {
      "act": "reject | accept | supersede",
      "entry": "{entry-id}",
      "rationale": "{why, in words the Context Subject can read}",
      "weighed": ["basis | declarationType | standing | permittedPurposes | recency | confidence"],
      "proposedBy": { "role": "{role}", "id": "{identifier}" },
      "proposedAt": "{date-time}",
      "eventId": "urn:uuid:{uuid}"
    }

| Member | Rule |
|--------------|------------------------------------------------------------------|
| `act`, `entry` | One of the acts in 4.7.3, and the entry it applies to: reject it, accept it, or supersede it by a revision the Context Subject makes |
| `rationale` | Why, in natural language |
| `weighed` | What the proposal considered. The set is open; the values above are defined. `confidence` may be weighed only between entries of the same asserter ([4.4](#44-declaration-types)). |
| `proposedBy`, `proposedAt` | Set by the HCP Provider, never taken from a request |
| `eventId` | The `eventId` of the proposal's `conflict.proposed` event ([8.1](#81-required-log-events)). Set by the HCP Provider, never taken from a request. It identifies the proposal when the Context Subject declines it. |

- The HCP Provider, under the Memory Manager Profile ([15](#15-memory-manager-profile)), MAY propose a resolution of a conflict it detected. An HCP Client MAY propose a resolution of a conflict it asserts, with the create or revise that asserts it ([5.2.3](#523-create), [5.2.4](#524-revise)). A relationship carries at most one proposal; a later one replaces it.
- A proposal changes no status. The HCP Provider MUST NOT apply it. It MUST append a `conflict.proposed` event ([8.1](#81-required-log-events)) and surface the proposal with the conflict ([4.7.2](#472-consequences)).
- The Context Subject accepts a proposal by performing the act it names, through a Management Client ([4.7.3](#473-resolution)). The act is theirs, and its `conflict.resolved` event records that it followed a proposal. A proposal the Context Subject declines, through the decline-proposal operation ([5.4](#54-governance-operations)), is removed, and the conflict stays open. The provider appends a `conflict.proposalDeclined` event ([8.1](#81-required-log-events)).
- A decline names the `eventId` of the proposal the Management Client showed the Context Subject. Where the conflict no longer carries that proposal, because another replaced it or it was removed, the operation MUST fail with version conflict ([5.5](#55-errors)) and change nothing, so that a person never declines a proposal they have not seen.
- The record of a decline lets a provider avoid repeating a proposal the person has turned down, and shows how often people accept proposals, which is evidence automated resolution waits for ([P1.4](path-to-v2-final.md#p14-later)).

A proposal is never disclosed to a Context Client ([7.4](#74-disclosures-to-context-clients)).

## 4.8 Encrypted Storage

An HCP Provider declares how it stores entry content, as `storage_encryption` in its discovery document ([19](#19-discovery-document)):

- `server`: the provider can read entry content. Every requirement applies as written.
- `e2e`: the provider stores entry content encrypted under keys it does not hold. The steps that need to read content are performed within the Context Subject's trust domain, as set out below.

**The trust domain.** The Context Subject's trust domain is the set of components that act only for the Context Subject and hold the keys to their content: their own device, a wallet, or an agent they run. The Provider Operator, and every component it operates, is outside it.

**What is encrypted.** Under `e2e`, `content`, `evidence`, `assertion.basis`, and `classification.dimension` are encrypted. The rest of `classification` and `assertion`, and `record`, are not, because they are what the provider enforces: the category bound, standing rules, directives, the status lifecycle, and the audit log. An operator under `e2e` can therefore still see which categories an entry is in, when entries are written and revised, and who wrote them. A Management Client SHOULD tell the Context Subject so.

**Steps performed within the trust domain.** Under `e2e`, a component within the Context Subject's trust domain performs these steps. The HCP Provider conforms to them where its behavior across a binding conforms (Part I).

| Step | Requirement |
|--------------------------------------------|----------------------------------|
| Decrypting entries, and building disclosures from them | 7.4 |
| Relevance ordering, and the quantity bound applied to it | 7.2, 7.3 |
| Narrowing by anything other than categories or entry identifiers | 6.1.5.1, Rule 4 |
| Conflict detection | 15 |
| Checks on content at write: its profile's shape, a credential's validation and status, and the asserter taken from a credential's issuer | 5.2.3, 14.6, 14.7 |

- The HCP Provider MUST NOT hold the keys, and a component it operates is never part of the trust domain.
- Keys MUST NOT be released to an HCP Client for a category or a grant. A Context Client receives only the entries disclosed to it, decrypted, exactly as under `server`; a client holding keys to a whole category would defeat the quantity bound ([7.2](#72-quantity-bound)).
- The trust-domain component reports to the HCP Provider which entries it disclosed, and the provider records them, so that the audit log is as complete as under `server` ([8.2](#82-log-entry-structure)). Where the component verifies a credential, the provider records the result with `verification.by` `trust-domain`, so that anyone relying on it can see who checked ([4.2.2](#422-evidence)). An entry whose content credential the component validated is still recorded as `cryptographically-verified`, because its proof was verified ([14.6](#146-ingest)).
- Where a request needs the trust-domain component and it cannot be reached, the request MUST fail with subject unavailable ([5.5](#55-errors)). It MUST NOT be answered with ciphertext, with fewer checks, or with entries chosen without the relevance ordering.

G1.4 describes what this means for a deployment.
# 5. Operations and Errors

## 5.1 Operations

HCP supports the following operations on entries for HCP Clients acting under a grant, and a set of governance operations for the Authorizing Principal. Any conformant system — an AI assistant, a healthcare portal, an education platform — interacts with an HCP instance through exactly these operations, and only under the access the Authorizing Principal has explicitly granted.

| Operation | Plane ([1.6](#16-context-plane-and-governance-plane)) | In plain language | Section |
|--------------------------|------------|-----------------------------------------------------------------|---------|
| Query | Context | Retrieve entries relevant to a query. Only entries in authorized categories are returned, filtered to the minimum necessary for the stated purpose. | 5.2.1 |
| Get entry | Context | Retrieve one named entry, for a stated purpose. | 5.2.2 |
| Create | Context | Create a new entry. Its provenance is recorded automatically ([3.5](#35-provenance-layers)). | 5.2.3 |
| Revise | Context | Create a new version of an entry. The prior version is never deleted; it is versioned. | 5.2.4 |
| Withdraw | Context | Mark an entry as deleted (soft delete). | 5.2.5 |
| Read own grant | Context | An HCP Client reads the grant under which it acts. | 5.2.6 |
| Relinquish own grant | Context | An HCP Client gives up the grant under which it acts. | 5.2.7 |
| Report onward sharing | Context | An HCP Client tells the HCP Provider what it shared with another organization, where the person allowed it. | 5.2.8 |
| Issuer policy access | Context | Inspect or update only the authenticated issuer's selected rule under explicit policy authority. | 5.2.9 |
| Governance operations | Governance | List and revoke grants, read the audit log and the disclosure summary, export and import, hard delete, confirm or reject an entry, change an entry's categories, inspect or update its principal purpose rule, set and remove standing rules and directives. | 5.4 |

Core defines one request and one result for each operation below. A binding MAY expose a subset of an operation's fields; it MUST NOT give any field a different meaning ([1.5](#15-bindings-and-transports)).

No operations on stored entries other than the context operations are available to a Context Client. Context Client access is always query-scoped and minimized; bulk retrieval of a Context Subject's entries by a Context Client is not supported. The Context Subject's own export of their data ([5.4](#54-governance-operations)) is a governance operation and is not restricted by this section.

## 5.2 Context Operations

### 5.2.1 Query

| Request field | Required | Description |
|------------------|-------------|------------------------------------------------------------------|
| `query` | Yes | Natural language query describing the context or task |
| `categories` | No | Categories to query. An entry matches where any of its categories is among them. Omitted means every category the grant can read for the purpose named; on a management read, every category the caller's management authority reaches. An empty list is invalid request ([4.1.1](#411-processing-requirements)). |
| `purpose` | Yes; optional on a management read | A purpose code: one the grant approved for the categories queried ([6.1.5.2](#6152-purposes)) |
| `purposeDescription` | No | Plain language statement of the task. Recorded in the audit log. |
| `maxEntries` | No | Maximum entries to return. Default 5; subject to the grant's ceiling ([7.2](#72-quantity-bound)). |

| Result field | Description |
|----------------------|------------------------------------------------------------------|
| `entries` | The entries returned, in relevance order ([7.3](#73-relevance-ordering)): disclosures where the requester is a Context Client ([7.4](#74-disclosures-to-context-clients)) |
| `retrievalId` | `urn:uuid:` identifier of this retrieval, recorded in the audit event |
| `minimization` | The minimization report ([7.5](#75-reporting)) |
| `categoriesSearched` | The categories searched: those named in the request, or, where it named none, the categories that an omitted `categories` means |
| `directives` | The directives that apply, where the requester is a Context Client ([6.4](#64-directives)); absent for any other requester |
| `timestamp` | Date-time of the response |

A query naming any category outside the grant's scopes, or a purpose the grant did not approve for those categories, MUST fail with not authorized ([5.5](#55-errors)). Query results are not paginated ([7.2](#72-quantity-bound)). Both bindings return `categoriesSearched`.

**Management reads.** A Management Client's query or get entry for management ([3.2.3](#323-hcp-client)) is made under management authority, not under a grant. The conditions that a grant cover the categories and approve the purpose therefore do not apply to it, nor do the use-policy conditions on purpose ([4.2.6.6](#4266-disclosure-of-earlier-versions)). A delegate's reaches only what is within the delegation's scope ([17.4](#174-scope-and-grants-under-a-delegation)). Where the request names a purpose, the purpose is recorded in the audit event ([8.2](#82-log-entry-structure)) and has no other effect; where it names none, the event's `purpose` is null. A Context Client's request without a purpose is invalid request ([5.5](#55-errors)).

### 5.2.2 Get Entry

Retrieves a single entry. A Context Client names it by the `ref` it was disclosed with ([7.4](#74-disclosures-to-context-clients)); a Management Client by its `id`.

| Request field | Required | Description |
|------------------|-------------|------------------------------------------------------------------|
| `ref` or `entryId` | Yes, one of them | The entry's `ref` (a Context Client) or its `id` (a Management Client) |
| `purpose` | Yes; optional on a management read ([5.2.1](#521-query)) | A purpose code: one the grant approved for a category of the entry ([6.1.5.2](#6152-purposes)) |
| `purposeDescription` | No | Plain language statement of the task. Recorded in the audit log. |
| `version` | No | Integer. Returns the specified version rather than the current one. |

| Result field | Description |
|----------------------|------------------------------------------------------------------|
| `entry` | The entry: a disclosure where the requester is a Context Client ([7.4](#74-disclosures-to-context-clients)) |
| `retrievalId` | `urn:uuid:` identifier of this retrieval |
| `minimization` | The minimization report ([7.5](#75-reporting)) |
| `directives` | The directives that apply, where the requester is a Context Client ([6.4](#64-directives)); absent for any other requester |
| `timestamp` | Date-time of the response |

Requirements:

- Except on a management read ([5.2.1](#521-query)), at least one of the entry's categories MUST be within the caller's authorized scopes with `purpose` among those the grant approved for it ([6.1.5.2](#6152-purposes)). The entry is subject to the bounds in 7.1: no standing rule may deny the caller's Client Operator any of its categories ([6.3](#63-standing-rules)), and the purpose MUST satisfy the selected and latest versions' applicable use-policy rules ([4.2.6](#426-use-policy-and-permitted-purposes)).
- The HCP Provider MUST append a `context.read` event identical in structure to the event appended for a query, including any stated purpose.
- A Context Client receives a disclosure ([7.4](#74-disclosures-to-context-clients)), with its use-until time ([7.6](#76-use-until)), as for a query.
- Entry-selection minimization under 7 is inapplicable by construction, since the caller has named a single entry. Conformance testing MUST NOT treat the absence of entry-selection filtering on this operation as non-conformance.
- A Context Client can name only refs held under the same grant, including refs returned by an entry-narrowed own grant ([5.2.6](#526-read-own-grant)). Possession of a ref does not grant content-read authority.
- A request for an entry that does not exist, or that is outside the caller's authorized scopes, MUST fail with not authorized ([5.5](#55-errors)). So MUST a Context Client's request for an entry whose `ref` belongs to another grant, or that is not `active` ([4.2.4](#424-status)). The response does not say which applies, so that entry existence is not disclosed to unauthorized callers.
- An otherwise authorized Management Client acting for the Context Subject may retrieve an entry the provider still holds whatever its status, `deleted` included, so that the person can inspect an entry before deciding what to do with it. A delegate's Management Client may do so only within the delegation's scope ([17.4](#174-scope-and-grants-under-a-delegation)). This bullet lifts only the check on the entry's status.

The entry is returned inside a result rather than bare, so that the minimization report required by 7.5 has somewhere to sit.

### 5.2.3 Create

| Request field | Required | Description |
|------------------------------|-------------|------------------------------------------------------------------|
| `schema` | Yes | The entry structure version ([4.2](#42-entry)) |
| `purpose` | Yes | The purpose of this write, approved by the covering grant ([6.1.5.2](#6152-purposes)). Request metadata, not an entry member or a future-use restriction. |
| `subject.id` | Yes | The Context Subject ([4.2](#42-entry)) |
| `content` | Yes | The content, in the shape its profile defines ([11](#11-general-context-profile), [14](#14-vc-evidence-profile)) |
| `evidence` | No | Evidence items ([4.2.2](#422-evidence)) |
| `classification.categories` | Yes | One or more category slugs or custom category URIs, each one the grant authorizes the caller to write ([4.5](#45-category-vocabulary)) |
| `assertion.basis` | No | What the assertion was drawn from ([4.2.5](#425-basis)) |
| `narrowPurposes` | No | Distinct purpose codes intersected with the new version's principal rule ([4.2.6](#426-use-policy-and-permitted-purposes)) |
| `issuerPurposes` | No | Distinct purpose codes, or null, for new-version issuer terms; only on an authorized issuer-attested write ([4.2.6](#426-use-policy-and-permitted-purposes)) |
| `assertion.declarationType` | Yes | `person-declared`, `model-inferred`, or `issuer-attested` ([4.4](#44-declaration-types)) |
| `classification.dimension` | No | Dimension within the entry's categories ([4.2](#42-entry)) |
| `assertion.confidence` | Conditional | Required and non-null when `declarationType` is `model-inferred`; null or omitted otherwise |
| `assertion.validUntil` | No | When the content stops holding ([4.2](#42-entry)) |
| `record.provenance.assertedBy.id` | Conditional | The Context Asserter. Required unless `declarationType` is `person-declared`, in which case the provider records the Context Subject, or the entry's content is a credential, in which case the provider takes it from the credential's issuer ([14.6](#146-ingest)). |
| `record.provenance.assertedAt` | No | When the assertion was made. Omitted means the provider records `recordedAt`. |
| `record.provenance.source` | Yes | Origin of the entry |
| `record.relationships` | No | Relationships to assert, each a `type` and a `target`: the target's `ref` for a Context Client, its `id` for a Management Client ([4.2.3](#423-relationships)). A superseding replacement preserves principal restrictions and requires the authority in 4.2.6. A `contradicts` relationship MAY carry a `proposal` ([4.7.4](#474-proposals)), naming its entry the same way. |

The HCP Provider assigns everything else:

| Field | Assigned by |
|-------------------------------------------|---------------------------------------------------------|
| `id` | HCP Provider |
| `record.status`, `record.deprecated` | HCP Provider ([4.2.4](#424-status)); the deprecation marker is never accepted from a content write |
| `record.version` | HCP Provider |
| `record.provenance.assertedBy.assurance`, `submittedByClient`, `authorizedUnder`, `recordedByProvider`, `recordedAt`, `confirmations` | HCP Provider ([3.5](#35-provenance-layers)) |
| `record.relationships[].assertedBy`, `recordedAt` | HCP Provider ([4.2.3](#423-relationships)) |

Requirements:

- A write that omits or nulls `confidence` while declaring `model-inferred` MUST be rejected with invalid request ([5.5](#55-errors)). A write that supplies a non-null `confidence` while declaring anything other than `model-inferred` MUST be rejected the same way.
- A write naming a `schema` the HCP Provider does not accept, or any category it does not hold, MUST be rejected with invalid request ([4.2](#42-entry), [4.5](#45-category-vocabulary)). A write naming a category the caller's grant does not authorize it to write MUST fail with not authorized ([5.5](#55-errors)).
- An `issuer-attested` write is accepted only from an HCP Client authenticated as the issuer, or authorized by it; any other is rejected with not authorized ([3.7](#37-statements-attributed-to-the-context-subject)). A write whose content is a credential is `issuer-attested`.
- Where the content is a credential, the client supplies it whole, including its proof, in an evidence item, and the HCP Provider MUST NOT modify it ([4.2.2](#422-evidence)).
- Under end-to-end encrypted storage, the checks on content are made within the Context Subject's trust domain ([4.8](#48-encrypted-storage)).

Result: the created entry with provider-assigned fields populated, as a disclosure carrying its new `ref` where the requester is a Context Client ([7.4](#74-disclosures-to-context-clients)), or the completion-only result ([5.6](#56-completion-and-response-disclosure)).

### 5.2.4 Revise

| Request field | Required | Description |
|--------------------------|-------------|------------------------------------------------------------------|
| `ref` or `entryId` | Yes, one of them | The entry to revise, named as for get entry ([5.2.2](#522-get-entry)) |
| `expectedVersion` | Yes | The `record.version` of the current version, which this revision replaces |
| `purpose` | Yes | The purpose of this write, approved by the covering grant ([6.1.5.2](#6152-purposes)) |
| `content` | Yes | The revised content, whole. Where the content is a credential, the new credential, whole, in `evidence`. |
| `evidence` | No | The revision's evidence items, whole ([4.2.2](#422-evidence)). Omitted means none. |
| `reason` | Yes | Reason for the revision. Recorded in the audit log. |
| `narrowPurposes`, `issuerPurposes` | No | As for create; policy inheritance and issuer-integrity rules in 4.2.6 apply |
| `assertion.declarationType` | No | The declaration type of the revised assertion. Omitted means unchanged. |
| `assertion.confidence`, `assertion.validUntil`, `assertion.basis` | Conditional | As for create |
| `record.provenance.assertedBy.id`, `assertedAt`, `source` | Conditional | As for create, for the revised assertion |
| `record.relationships` | No | As for create ([4.2.3](#423-relationships)) |

A revision MUST satisfy the all-current-category write and separate purpose-policy rules in 4.2.6, checked at commit. A revision creates a new version. It replaces `content`, `assertion`, and `evidence` whole; `subject` and `classification` are not changed by a revision ([4.2.1](#421-mutability)). Its provenance belongs to the new version and is recorded as for create ([3.5](#35-provenance-layers)): the revised assertion is attributed to its own Context Asserter, and the new version starts with no confirmations ([3.8](#38-confirmation)).

Where `expectedVersion` is not the entry's current `record.version`, the revision MUST fail with version conflict ([5.5](#55-errors)) and change nothing. Revisions are therefore never lost to a concurrent one: a client that read version 4 cannot overwrite a version 5 it has not seen.

Result: the revised entry, with `record.version` incremented by 1, as a disclosure where the requester is a Context Client ([7.4](#74-disclosures-to-context-clients)), or the completion-only result ([5.6](#56-completion-and-response-disclosure)). The entry's `id`, and its `ref` under the grant, are unchanged by a revision.

A Context Client MUST NOT revise an entry whose current version the Context Subject has rejected ([3.8](#38-confirmation)). Such a revision fails with not authorized ([5.5](#55-errors)) and changes nothing.

An entry that is `deleted` cannot be revised by any caller, whatever `ref` or `expectedVersion` the request carries: the revision MUST fail with not authorized ([5.5](#55-errors)) and change nothing. An entry in any other state that is not `active` may be revised where the write is otherwise authorized. That is how expired content is renewed, a revoked credential replaced, or a deprecated entry brought back ([4.2.4](#424-status)).

### 5.2.5 Withdraw

| Request field | Required | Description |
|------------------|-------------|------------------------------------------------------------------|
| `ref` or `entryId` | Yes, one of them | The entry to withdraw, named as for get entry ([5.2.2](#522-get-entry)) |
| `reason` | Yes | Reason for withdrawal. Recorded in the audit log. |
| `purpose` | Yes | The purpose of this write, approved by the covering grant ([6.1.5.2](#6152-purposes)) |

Withdraw MUST satisfy the all-current-category write and separate purpose-policy rules in 4.2.6, checked at commit. Withdraw sets the entry's `record.status` to `deleted`. A deleted entry is hidden from Context Clients immediately. It remains held, and remains visible to the Context Subject, until hard-deleted ([5.4](#54-governance-operations)).

Withdrawal does not change use-policy rules. `narrowPurposes`, `issuerPurposes`, caller-supplied `usePolicy`, and retired purpose fields ([4.2.6](#426-use-policy-and-permitted-purposes)) are invalid request, not ignored inputs.

Result: the `ref` or `entryId` named, `status` (`deleted`), and `timestamp`, or the completion-only result ([5.6](#56-completion-and-response-disclosure)). It MAY also carry `hardDeleted`, which on a withdrawal is false; its absence means false ([5.4.2](#542-hard-deletion)).

### 5.2.6 Read Own Grant

An HCP Client MAY read the grant under which it acts ([6.1.5](#615-grant-representation)). It receives that grant only, with the directives that apply to it ([6.4](#64-directives)). The result has two members: `grant`, the grant object ([6.1.5](#615-grant-representation)), and `directives`, the directives that apply to it, an empty list where none applies. A directive applies to a grant where its `operators` match the client's Client Operator or are absent, and its `categories` are absent or include a category in the grant's `access`. Where the grant is narrowed to particular entries ([6.1.5.1](#6151-narrowed-grants)), a Context Client receives their `ref`s, never their `id`s. Reading it discloses nothing the client was not already told at authorization time, and no audit event is required.

### 5.2.7 Relinquish Own Grant

An HCP Client MAY relinquish the grant under which it acts. Relinquishing is a revocation of that grant: it takes effect as 6.2.2 requires and is recorded as a `grant.revoked` event naming the client as initiator ([3.9](#39-audit-participants)). Where the grant is no longer active, the outcomes in 6.2.1 apply, and a relinquishment is never charged to a load budget shared with unknown senders ([6.2.1](#621-revocation-by-the-authorizing-principal)). No revocation notification is sent to the client that relinquished the grant.

A client can relinquish only the grant it presents. A request naming any other grant MUST fail with not authorized ([5.5](#55-errors)). Revoking any other grant remains a governance operation ([5.4](#54-governance-operations), [6.2.1](#621-revocation-by-the-authorizing-principal)).

Result: none. The HTTP Binding carries this operation and responds 204, with no body ([9.4.6](#946-grants)). The MCP Binding does not carry it in this draft.

### 5.2.8 Report Onward Sharing

An HCP Client that shares context with another organization under 3.12 MUST report each share to the HCP Provider, when it next reaches the provider.

| Field | Required | Description |
|---------------|----------|------------------------------------------------------------------|
| `recipient` | Yes | The organization told: its DNS `domain`, identified as 3.12 describes, and a `name` the person can recognize |
| `recipient.identifiedBy` | Yes | `statement` where the organization was identified from a statement it serves from its own domain, `endpoint` where from the registrable domain of the endpoint ([3.12](#312-onward-disclosure)) |
| `recipient.statement` | No | Where `identifiedBy` is `statement`: the URL of the statement the client relied on |
| `refs` | Yes | The `ref` of each entry the client drew on ([7.4](#74-disclosures-to-context-clients)) |
| `purpose` | Yes | The purpose code, one of the detail's purposes ([6.1.5.2](#6152-purposes)) |
| `sharedAt` | Yes | When the client shared |

The HCP Provider appends a `context.shared` event for every report ([8.1](#81-required-log-events)), naming the entries by their `id`. Where the share was not one the grant allowed — the detail carries no `onwardSharing`, an entry was not eligible ([7.4](#74-disclosures-to-context-clients)), or the recipient is outside `domains` or in `notTo` — the event records `permitted: false`, and the operation fails with not authorized ([5.5](#55-errors)). The event is recorded either way, because the share has already happened and the Context Subject is entitled to see it.

- **When the share is judged.** `permitted` is judged against the grant's terms as they stood at the reported `sharedAt`. A share reported as made after the grant was revoked or expired was not permitted. The HCP Provider records both the `sharedAt` the client reported and the time it received the report ([8.2](#82-log-entry-structure)), and does not otherwise rely on the reported time.
- **After the grant or token ends.** A client may still be holding a report when its grant is revoked or expires, or when its access token lapses and it cannot obtain another. For this operation alone, an access token that fails only because the grant has been revoked or has expired, or because the token has itself expired, MUST be accepted as authenticating a report, until the latest `useUntil` among the copies disclosed under that grant ([8.2](#82-log-entry-structure)). The token MUST still verify as one the HCP Provider issued to that client under that grant. It authenticates the report and nothing else: it restores no access, and any other request presenting it fails as 6.2.2 and 5.5 require. After that time, it no longer authenticates a report.
- **Duplicates.** A report identical to one already recorded from the same client under the same grant — the same `recipient`, `refs`, `purpose` and `sharedAt` — is recorded once. No second event is appended, and the client receives the result the first report received.

Result: none. The HTTP Binding responds 204, with no body ([9.4.16](#9416-onward-sharing)). The MCP Binding carries it as `hcp_reportSharing` ([10.3.6](#1036-hcp_reportsharing)).

### 5.2.9 Issuer Policy Access

Read and directly update the issuer rule of a selected content version. These are context operations under a grant; they do not authorize governance. Of the two bindings, only HTTP carries them; a carriage outside both may carry them, as 1.6 allows.

Both requests carry `ref` and `purpose`. Read optionally carries `version` (omitted means current). Update requires `version`, `rule` equal to `issuer`, `expectedVersion` (the observed latest content version), `expectedRuleToken`, and `permittedPurposes`, a distinct-purpose array that narrows the rule.

**Narrowing only.** An issuer update MUST only narrow the selected version's issuer rule. Where the rule is present, every purpose in `permittedPurposes` MUST be in it; where it is absent, any array narrows. After full current authorization, an update that would add a purpose, or a `permittedPurposes` of null, MUST fail with invalid request ([5.5](#55-errors)) and change nothing. An issuer widens or removes its terms only by attesting a new content version ([4.2.6](#426-use-policy-and-permitted-purposes)). That version starts with no confirmations, so it does not carry the Context Subject's endorsement of an earlier version ([3.8](#38-confirmation)). It inherits the principal rule ([4.2.6](#426-use-policy-and-permitted-purposes)), and its disclosure remains subject to the grant and that rule. Core does not require the Context Subject to confirm it before it is disclosed.

Each request MUST reject unrecognized members with invalid request. This closed request shape applies after the binding maps its path, query and body fields; it does not change the extension rules for stored entries.

The current grant MUST explicitly approve `policy` and the named operation purpose for the target and every current category. Applicable standing rules and active lifecycle still apply. The purpose describes this administration; it does not bound the future-use codes being set. The caller MUST currently be authenticated as the selected version's established issuer, on the same verified basis used for that issuer's own authenticated writes ([3.6](#36-asserter-assurance), [3.7](#37-statements-attributed-to-the-context-subject)). Registration claims, past provenance/assurance, a credential signature, and attestation-only delegation are insufficient. Providers MUST document the direct binding they support and deny administration if it cannot be established. A universal portable client-to-issuer binding or policy delegation is not defined here ([P1.4](path-to-v2-final.md#p14-later)).

The ref MUST already be available under the same grant, from authorized disclosure or the client's own entry-narrowed grant ([5.2.6](#526-read-own-grant)). This action adds no listing, credential-ID lookup, stable-ID addressing or new write-completion receipt. Replacing a grant invalidates its refs; if content cannot be disclosed under the new grant, the recovery path is an explicitly approved entry-narrowed grant on a provider supporting it. Otherwise administration remains unavailable and the restriction persists. Fresh consent for another action does not invariably require replacement of the grant. No cross-grant ref reuse is permitted.

**Result: authorized own-rule view**

    { "version": 2, "latestVersion": 3,
      "rule": { "permittedPurposes": ["https://purposes.example/care"] },
      "ruleToken": "opaque-rule-token" }

`rule` is null when absent. These four fields are the entire view: no content, principal rule, effective combined purposes, categories, lifecycle status, confirmations, stable identifiers or policy history. This view is authorized by `policy`, independently of permitted-use lists, so an empty rule does not block administration when the caller still has a valid ref and current authority. It does not guarantee rediscovery. A successful own-rule read MUST append `context.policyRead` ([8](#8-audit)); it is not an entry-content disclosure or a new permission to use content.

Missing/withdrawn entries, nonexistent or differently attested versions, foreign-grant refs, insufficient target/category reach and standing-rule denials MUST produce the same opaque not-authorized error. Structural invalid requests and authentication failures retain 5.5's taxonomy. Full current authorization MUST precede comparing guards; a conflict must not become an existence probe.

**Guards.** Both update paths (here and 5.4.4) MUST require the observed latest content version and an opaque token for the selected rule's change state, including absence. A mismatch is version conflict with no current version, rule state or token returned. Tokens MUST change on every actual change to their own rule, including addition/removal; A to B to A MUST NOT restore the first token, including across restart. A semantically unchanged save need not rotate the token. Principal changes MUST NOT change the issuer token and vice versa. Value comparison or hashing only the current rule is insufficient. No public counter or storage design is required.

Tokens MUST NOT reveal activity outside their own rule, including account-wide counts, sequence positions or timestamps. This is a property of what callers can learn, not a prohibition on any particular internal sequence, storage layout or cryptographic construction.

Update changes only the named rule and its audit ([4.2.6](#426-use-policy-and-permitted-purposes), [8](#8-audit)). Its ordinary result is the own-rule view. Recheck the current grant, issuer binding and full result authority at release. If update and required audit are known committed but that result cannot be released, the original response MUST use 5.6's fixed completion result, without resource headers or policy state. An own-rule read never receives completion. This adds no key or historical recovery entitlement under 9.6. Following a lost reply, a currently authorized read establishes current state, not proof that a particular previous request committed; a client must reconcile before deciding on a further change, not blindly refresh a stale token and replay an old decision.

## 5.3 Minimal Response Mode (Removed)

Draft 1 let a query ask for a `minimal` response, which reduced each General Context entry to its identifier, category, dimension, and value. A Context Client now always receives disclosures ([7.4](#74-disclosures-to-context-clients)), which carry no provenance or lifecycle fields beyond what judging standing requires. The section number is kept so that citations of it resolve.

## 5.4 Governance Operations

Governance operations are performed only by a Management Client acting for the Authorizing Principal ([6.1.9](#619-governance-operations)), and, of this specification's two bindings, are carried only by the HTTP Binding ([1.6](#16-context-plane-and-governance-plane), [9](#9-http-binding)). A carriage outside both bindings may carry them for a Management Client, as 1.6 allows. The audit events they produce are listed in 8.1. Delegated entry-level governance and whole-entry management inspection/export require all current categories within scope ([17.4](#174-scope-and-grants-under-a-delegation)); recategorization also requires all resulting categories within scope. The scope covers every required effect on other entries and import comparisons, as specified in 17.4.

| Operation | Effect | Section |
|-------------------------|------------------------------------------------------------------|---------|
| List grants | Enumerates all grants for the instance, filtered by status if asked | 6.1.5 |
| Revoke grant | Revokes a grant | 6.2 |
| Read audit log | Returns the audit log, filtered as asked | 8.3 |
| Export | Returns the Context Subject's entries | 5.4.1 |
| Import | Loads entries from an export, at the Context Subject's direction | 5.4.3 |
| Disclosure summary | Summarizes what each client has received | 8.6 |
| Hard delete | Permanently removes an entry | 5.4.2 |
| Confirm or reject | Appends a confirmation record to an entry's current version | 3.8, 4.7.3 |
| Keep both | Closes a conflict that changed no status, keeping both entries | 4.7.3 |
| Decline a proposal | Removes a proposal from a conflict; the conflict stays open | 4.7.4 |
| Change categories | Sets an entry's categories | 4.2.1, 4.5 |
| Principal policy access | Reads or updates a selected version's principal rule | 5.4.4 |
| Set or remove a standing rule | Denies context to named Client Operators, or to clients without a claim, across all categories or within some | 6.3 |
| Set or remove a directive | States what clients may do with context they receive, or on the person's behalf | 6.4 |

Confirm or reject and change categories MUST carry `expectedVersion`, the `record.version` the Management Client showed the Context Subject. Keep both MUST carry it for each of the two entries. Where it is not the entry's current version, the operation MUST fail with version conflict ([5.5](#55-errors)) and change nothing, so that a person never confirms, rejects, recategorizes, or keeps a version they have not seen. Decline a proposal names the proposal instead, under the same rule ([4.7.4](#474-proposals)).

### 5.4.1 Export

**Document.** An export is a JSON-LD document. It MUST preserve restrictions and their controllers as required by 4.3. If an otherwise-included entry or requested version cannot be represented faithfully, the request fails without an export document ([9.4.8](#948-export)); it does not silently omit that record or substitute a person-controlled rule. Apply management authority and delegation scope before this check: an out-of-scope record MUST NOT cause a distinguishable conversion failure.

The document has this form:

**Response body: HCP Provider → Management Client (export, HTTP)**

    {
      "@context": ["https://hcp.example/contexts/v2"],
      "type": "ContextExport",
      "schema": "https://hcp.example/spec/export/2.0",
      "subject": { "id": "{subject identifier}" },
      "exportedBy": "{provider-identifier}",
      "exportedAt": "{date-time}",
      "options": { "excludeDeleted": false, "includeVersions": false, "includeAudit": false },
      "entries": [ ],
      "versions": [ ],
      "rules": [ ],
      "directives": [ ],
      "delegations": [ ],
      "audit": [ ]
    }

| Member | Rule |
|--------------|------------------------------------------------------------------|
| `schema` | The export structure version, compared as an exact string ([1.7](#17-conformance-identifiers)) |
| `subject`, `exportedBy`, `exportedAt` | The Context Subject, the exporting HCP Provider, and when the export was made |
| `options` | The options requested, below: always present, with `excludeDeleted`, `includeVersions` and `includeAudit` each true or false, so that a reader can tell an option not requested from one that found nothing |
| `entries` | The current version of each entry exported, in the form of 4.2 |
| `versions` | Superseded versions, each in the form of 4.2. Present only where requested. |
| `rules` | The Context Subject's standing rules ([6.3](#63-standing-rules)) |
| `directives` | The Context Subject's directives ([6.4](#64-directives)) |
| `delegations` | The delegations made for the Context Subject, ended ones included, as a record ([17.2](#172-delegations)). A delegate's export carries only those the delegate can list ([9.4.13](#9413-delegations)). An import does not establish them: a delegation is established by an Authorization Service. |
| `audit` | The authorized audit view: stored-event or delegated-summary forms under 8.2 and 17.7. Present only where requested. |

**Default content.** The current version of every entry across all categories that has not been hard-deleted. This includes entries whose `record.status` is `active`, `deprecated`, `conflicted`, `expired`, `revoked`, `suspended`, or `deleted`. Every entry carries its status. The export also carries the Context Subject's standing rules ([6.3](#63-standing-rules)).

The default follows one principle: **the export contains anything whose existence the Context Subject could not otherwise infer from it.** A soft-deleted entry is still held and still processed, and a person reading a filtered export has no way to discover that it exists — they cannot ask for what they do not know is there. A superseded version, by contrast, is announced by the current entry's `record.version`, and the audit log is separately available ([8.3](#83-access-to-the-audit-log)). Both are therefore opt-in.

An export request MAY ask for:

- **Excluding deleted entries.** Omits entries whose `record.status` is `deleted`. Intended for a Context Subject preparing to move their context to another provider, where entries they have deleted should not travel with it.
- **Including versions.** Additionally returns superseded versions of each entry returned, rather than the current version alone.
- **Including the audit log.** Additionally returns the audit view the caller is authorized to receive under 8.3 and 17.7, using the stored-event or summary forms of 8.2. It is offered as a convenience, not as additional audit authority.

Entries removed by hard deletion are by definition unrecoverable and MUST NOT be returned under any option.

The HCP Provider MUST append a `context.exported` event for an export prepared successfully for authorized release, recording the options used in detail. A conversion-failed export under 4.3 and 9.4.8 produces no export document and MUST NOT append this successful-export event. Subsequent loss of result authority or delivery does not erase an event already committed ([8.4](#84-durability)).

A provider MAY refuse an export larger than the size it declares in discovery (`max_document_bytes`, [19.3](#193-members)), with invalid request ([5.5](#55-errors)), the limit stated in the detail. Paged or chunked export is not yet defined ([P1.4](path-to-v2-final.md#p14-later)).

### 5.4.2 Hard Deletion

Implementations MUST support hard deletion at the Context Subject's request, to support applicable erasure and deletion obligations. Hard deletion is a governance operation: a Context Client cannot perform it, and an attempt by any caller other than a Management Client acting for the Authorizing Principal MUST fail with not authorized ([5.5](#55-errors)). A Context Client can only withdraw ([5.2.5](#525-withdraw)), which hides the entry from Context Clients immediately.

Hard deletion MAY be carried out by destroying every copy of the keys that decrypt the entry, in backups as well, provided the entry's unencrypted members are also removed. The outcome is the same: the entry is unrecoverable, and is never returned again ([5.4.1](#541-export)).

Hard deletion reaches every copy of the entry's content that the HCP Provider holds, not only the entry itself:

- **Stored results.** Every result the provider keeps to answer a retried or redelivered request, and that discloses the entry, is removed: that of a create or revision of it, a query, a get entry, an export. A retried or redelivered read is checked again before handoff ([6.2.2](#622-revocation-propagation)), and discloses nothing of the entry.
- **Duplicate protection.** For each protected write that targeted the entry ([9.6](#96-idempotency)), the provider keeps, for the rest of that write's protected interval, a binding that holds no content: the operation, its target, its key, and the fact that it committed. An exact retry under that key fails with not authorized ([5.5](#55-errors)) and causes no second mutation, so a retry cannot create the entry again. Any other request under that key fails the same way.
- **The audit log.** Optional audit data that copies the entry's content is removed, and the free-text reasons given for revising or withdrawing it are replaced by a fixed marker. The facts of each event remain, and the redaction is itself recorded ([8.2](#82-log-entry-structure), [8.7](#87-integrity)).

Hard deletion cannot reach copies already disclosed to HCP Clients. Their use is bounded as 7.6 and 6.2.2 set out.

Result: the `entryId`, `hardDeleted` (true), and `timestamp`. It carries no `status`, because the entry is no longer held. Hard deletion has no completion-only result ([5.6](#56-completion-and-response-disclosure)).

### 5.4.3 Import

Import validates each entry under 4.2.6, including every supplied historical version. An unsupported/retired schema or restriction rejects the affected entry with its history; it MUST NOT reject unrelated valid entries merely because they share the envelope. The permissive import-document envelope schema does not validate or authorize its contents.

Import loads the entries of an HCP export ([5.4.1](#541-export)) into the Context Subject's instance, at their direction, through a Management Client. It is not federation: one person moves their own context ([P1](path-to-v2-final.md#p1-roadmap)).

| Request field | Required | Description |
|------------------|-------------|------------------------------------------------------------------|
| `export` | Yes | An HCP export ([5.4.1](#541-export)), with entries in any schema the provider accepts ([4.3](#43-one-form-and-conversion-from-v1)) |
| `dryRun` | No | If true, report the outcome for each entry and change nothing |
| `categoryMap` | No | For categories the provider does not hold: the category each is to be replaced by |
| `subjects` | For a non-dry-run import | The subject identifiers in the export that the Context Subject has associated with themselves (below) |

Result:

| Member | Description |
|------------------|------------------------------------------------------------------|
| `outcomes` | One for each current entry in the export, with the entry's `id` and its `outcome`: `imported`; `converted` (a v1 entry, converted under 4.3); `skipped`; or `rejected`. A `skipped` or `rejected` outcome carries a `reason` from the table below, and MAY carry `detail`, text that explains it. Where the `id` is already held, it also carries `heldVersion` and `incomingVersion`. Supplied historical versions take the outcome of their entry. |
| `subjects` | Every distinct subject identifier in the export: in its envelope, its entries and their supplied versions |
| `notApplied` | Each standing rule and directive in the export that was not applied, with its `kind`, its `id` in the export, and a `reason`: `out-of-scope`, `category-mapped` or `not-evaluable` (below, [6.5.6](#656-standing-rules-that-require-an-attestation)) |
| `auditKept` | Where the export carried an `audit` member: whether the provider kept its events (below) |
| `dryRun` | True for a dry run |

For a non-dry-run import, the completion-only result ([5.6](#56-completion-and-response-disclosure)) is an alternative.

| Reason | Outcome | When |
|--------------------------|------------|------------------------------------------------------------------|
| `duplicate` | `skipped` | The entry is an exact duplicate of one held (below) |
| `held-newer` | `skipped` | The entry is identical to an earlier version of one held: this instance already holds a later version |
| `deleted-not-carried` | `skipped` | A deleted entry the provider chose not to carry |
| `held-different` | `rejected` | The `id` is held with different content, whatever the version numbers (below) |
| `history-not-held` | `rejected` | For an `id` already held, a supplied version this instance does not hold |
| `policy-different` | `rejected` | For an `id` already held, a supplied version's use policy differs from the held version's |
| `status-different` | `rejected` | For an `id` already held, the current status or retained deprecation differs |
| `schema-not-accepted` | `rejected` | An entry schema the provider does not accept, or one retired ([4.3](#43-one-form-and-conversion-from-v1)) |
| `restriction-not-supported` | `rejected` | A use-policy restriction the provider does not support, or one retired ([4.2.6](#426-use-policy-and-permitted-purposes)) |
| `invalid-entry` | `rejected` | The entry or a supplied version fails validation under 4.2.6 |
| `credential-invalid` | `rejected` | A credential fails verification again. `detail` names the check that failed, as for the Core error ([5.5](#55-errors)). |
| `category-unmapped` | `rejected` | A category the provider does not hold, with no replacement |
| `subject-not-associated` | `rejected` | The entry names a subject identifier the Context Subject has not associated |
| `out-of-scope` | `rejected` | In a delegate's import, an entry outside the delegation's scope, with the same reason whether or not its `id` is held ([17.4](#174-scope-and-grants-under-a-delegation)) |

A failure that concerns one entry is that entry's outcome, never a Core error: the rest of the import proceeds. A Core error ([5.5](#55-errors)) is returned only where the request as a whole fails: it is not authorized, `export` is not an HCP export, `subjects` is missing from a non-dry-run import, or the import is larger than the provider accepts (below). A dry run reports every outcome, `subjects`, `notApplied` and `auditKept` as the import would, and changes nothing.

Requirements:

- Delegated import authorizes each entry and its supplied history before held-ID comparisons ([17.4](#174-scope-and-grants-under-a-delegation)): all incoming categories and all resulting categories after `categoryMap` must be in scope. If that ID is already held, every current category of the held entry must also be in scope before comparing content, policy, status or duplicate identity. Insufficient scope gives an opaque per-entry `rejected` outcome, never a revealing `skipped`/difference result; unrelated authorized entries can still import.
- An implementation that imports v1 entries converts them as 4.3 requires.
- An entry whose `id` is already held, with different content, MUST be rejected. It is never overwritten, advanced to a later version, or merged with the held entry (below).
- For an `id` already held, every supplied current or historical version MUST have a corresponding held version with the same `usePolicy`; otherwise the entry and its supplied history are rejected. Compare purpose arrays as sets, while keeping absent and empty rules distinct. A policy difference is not an exact duplicate: import MUST NOT skip it as one, merge it, or overwrite the held policy. Omitted historical versions do not alter held history, and supplied versions this instance does not hold are never added to it. Import MUST NOT alter a held entry's lifecycle: a differing current status or retained deprecation state also rejects the incoming entry and its history. Presence of `record.deprecated: true` with visible `deprecated` is equivalent to that status alone ([4.2.4](#424-status)). Policy changes to an entry already held use the separately authorized operations in 5.2.9 and 5.4.4.
- The HCP Provider MUST NOT reinstate as active any entry carrying `record.status: deleted`. It either preserves the status or omits the entry (`skipped`, `deleted-not-carried`). Which is the provider's choice; the request has no option for it. The safeguard against deleted context resurfacing at another provider belongs on the reading side, not in what a person is permitted to see of their own data.
- For entries that pass the existing credential checks, import MUST preserve exported non-active status and retained deprecation. Verification or conflict re-evaluation at import MUST NOT reset a deprecated, conflicted or deleted entry to active; current credential/validity checks may impose further restrictions or reject the import. Normal subsequent authorized lifecycle transitions remain available ([4.2.4](#424-status)).
- The HCP Provider MUST preserve each entry's `assertion.declarationType` and `record.provenance`, including its confirmation records, as exported. Assurance values and confirmation records remain the exporting provider's record, which `recordedByProvider` shows. They give the entry no standing at this provider until it establishes standing itself ([4.7.1](#471-standing)). Nothing is upgraded ([3.11](#311-actor-invariants), invariant 15). The Management Client MAY offer the Context Subject, as part of the import, to confirm entries they choose; each is an ordinary confirmation ([3.8](#38-confirmation)), recorded by this provider.
- An entry whose content is a credential is verified again under the VC Evidence Profile, with its status ([14.6](#146-ingest), [14.7](#147-credential-status)). One that fails is rejected (`credential-invalid`). An `issuer-attested` health or education entry that carries no credential is treated as 16.5 sets out. A supporting credential is verified again and its `verification` recorded anew ([14.8](#148-supporting-credentials)).
- The HCP Provider MUST NOT silently re-categorize an imported entry: because `classification.categories` governs which grants reach the entry ([4.2.1](#421-mutability)), assigning a different category on import changes what the Authorizing Principal's existing and future grants mean. An entry with a category the provider does not hold is rejected, unless `categoryMap` replaces each such category, or the category registry maps it to one the provider holds ([4.5](#45-category-vocabulary)). Each replacement is recorded as a `context.recategorized` event naming the prior and new categories, exactly as for any other change of categories ([4.2.1](#421-mutability)).
- Imported relationships are preserved as recorded history, not freshly asserted by the importing Management Client. Their recorded initiators and times are preserved; 4.2.3's fresh-assertion rules do not apply. Historical links alone MUST NOT replay supersession, policy inheritance or conflict-quarantine effects. Required provider conflict detection ([15](#15-memory-manager-profile)) still evaluates the imported content independently and may assert a new conflict; it is not a replay of an incoming link. For delegated import, all effects required by that detection must pass the peer-scope checks in 17.4 before that entry commits, or the affected entry is opaquely rejected without those effects.
- Standing rules in the export are applied as the Context Subject's own ([6.3](#63-standing-rules)). Where `categoryMap` replaces a category, a standing rule naming it is applied with the replacement in its place: a rule only withholds, so the mapped entries stay within its reach, and reaching context already held under the replacement only narrows. A directive naming a replaced category is not applied, because carrying it over could widen what it permits for context already held under the replacement ([6.4](#64-directives)). It is reported with the reason `category-mapped`, and the Context Subject may set it again. In a delegate's import, only the standing rules and directives the delegate could have set are applied, recorded as set by the delegate ([17.4](#174-scope-and-grants-under-a-delegation)); the rest are reported with the reason `out-of-scope`. A standing rule that names a governance attestation this provider cannot evaluate is not applied, and is reported with the reason `not-evaluable` ([6.5.6](#656-standing-rules-that-require-an-attestation)). The result reports each one not applied in `notApplied`, with its kind, its identifier in the export, and the reason; a person's protections are never dropped without a report. Delegations in the export are not established; the Management Client shows them to the Context Subject as a record ([17.2](#172-delegations)).
- The HCP Provider MUST append one `context.imported` event for each import other than a dry run, listing the entries and their outcomes and the subject identifiers associated ([8.1](#81-required-log-events), [8.2](#82-log-entry-structure)). It also appends a `rule.set` or `directive.set` event for each standing rule and directive the import applies ([6.3](#63-standing-rules), [6.4](#64-directives)), so that the Context Subject's log shows them like any other.

**Entries already held.** An entry's `id` names the same entry wherever it is held, but its version numbers are not proof of ancestry: two providers holding the same version can each revise it, and both produce the next number. Import therefore decides by comparing what it is given with what is held:

| The incoming entry, against the held entry with the same `id` | Outcome |
|------------------------------------------------------------------|------------------------------|
| Every supplied version is identical to the held version of the same number | `skipped`, `duplicate` |
| It is identical to an earlier held version: this instance holds a later one | `skipped`, `held-newer` |
| Same version number, different content | `rejected`, `held-different` |
| Higher version number, different content, even where its supplied history includes the held version | `rejected`, `held-different` |
| Lower version number, different from the held version of that number | `rejected`, `held-different` |
| Otherwise a duplicate, but its supplied history includes a version this instance does not hold | `rejected`, `history-not-held` |

Identical means that the version-bound members (`content`, `assertion`, `evidence`) and `record.provenance` are the same. Two things that change without a new version are not compared, and the held values stand: classification ([4.2.1](#421-mutability)), and confirmation records ([3.8](#38-confirmation)), which are not added to the held version. Use policy is compared as the requirements above set out. Lifecycle is compared for a duplicate; for `held-newer`, the incoming entry is compared with the held version of its number, and the held entry's later lifecycle is not.

For `held-different`, `heldVersion` and `incomingVersion` give both version numbers, and the Management Client SHOULD show the Context Subject both values, with the provider that recorded each. Where the Context Subject wants the incoming value, the Management Client MAY offer to write it as a revision of the held entry at their direction ([5.2.4](#524-revise)), as 3.8 describes for an edit: the new version is the Context Subject's own statement. The incoming version and its provenance are not carried.

**Subjects.** The subject identifiers in an export may differ from the one this instance uses for the Context Subject. Providers choose their own ([4.2](#42-entry)), and an export may carry identifiers from an earlier import as well. Before a non-dry-run import, the Management Client shows the Context Subject every identifier the dry run reported in `subjects`, all together, and the Context Subject associates with themselves those that identify them. The request names them in `subjects`; this instance's own identifier needs no association.

- How strongly the provider checks the association before accepting it is its own policy. Whatever it checks, the association records what the Context Subject said: it authenticates no source, confirms no assertion, and upgrades no assurance ([3.11](#311-actor-invariants), invariant 15).
- An entry naming an identifier that is neither associated nor this instance's own is rejected (`subject-not-associated`).
- `subject.id` is kept as exported and is never rewritten to this instance's identifier ([4.2.1](#421-mutability)). Where the VC Evidence Profile applies, the same-person check between a credential's subject and the entry's subject still applies ([14.2](#142-credential-and-signature-boundary)).

**The exporting provider's audit log.** Events in the export's `audit` member are the exporting provider's record. They are never appended to this provider's log, or shown as events it performed.

- The provider MAY keep them apart, as the exporting provider's record: the Context Subject can read them ([8.3](#83-access-to-the-audit-log)), and a later export includes them as such. An event already kept, with the same `eventId` from the same exporting provider, is not kept twice.
- Whether it kept them is given in `auditKept`.
- They establish no current authority: a historical grant or delegation event grants nothing ([6.1](#61-grant-model), [17](#17-delegated-authorization-profile)).

**Size.** A provider MAY refuse an import, or an export, larger than the size it declares in discovery (`max_document_bytes`, [19.3](#193-members)), with invalid request ([5.5](#55-errors)), the limit stated in the detail.

### 5.4.4 Principal Policy Access

Only management authority for the Authorizing Principal or an authorized delegate ([17](#17-delegated-authorization-profile)) permits this operation; a Context Client's grant never does ([6.1.9](#619-governance-operations)).

A delegate may read or update a principal rule only when every current category of the entry is within the delegation's scope. Check the full current scope before disclosing a rule or comparing update guards; insufficient scope is opaque not authorized, without identifying the excluded categories.

Within scope, a delegate MAY narrow any principal rule, or add one where none is present. It MAY widen or remove a principal rule only within what it set itself:

- Where the delegate added the rule, it MAY widen or remove it, as for standing rules ([6.3](#63-standing-rules), [9.4.14](#9414-standing-rules)).
- Where the delegate narrowed a rule someone else set, it MAY later widen that rule only back to the value it had before the delegate's own changes, and only while no one else has changed it since. It MUST NOT remove that rule. Narrowing someone else's rule does not make the delegate its controller ([3.11](#311-actor-invariants), invariant 21).

Any other widening or removal is opaque not authorized. The HCP Provider determines who set each value, and the value each change replaced, from its own record of each change ([8](#8-audit)). A rule set by the Context Subject, by another delegate, or through a content write never becomes less strict than its controller left it, except by that controller's act.

Read selects `entryId` and optionally `version` (omitted means current). Update requires `entryId`, explicit `version`, `rule` equal to `principal`, `expectedVersion`, `expectedRuleToken`, and `permittedPurposes` (a distinct-purpose array, or null to remove the selected principal rule). The old request containing only `permittedPurposes` and `expectedVersion` is invalid request, not an alias for setting the latest rule. Removing this rule does not promise to remove other versions' restrictions. No operation purpose or context grant is required for these governance operations.

Each request is closed to the fields specified for it, after the binding maps path, query and body fields. Unrecognized members MUST produce invalid request, as in 5.2.9.

Read and update return the four-field rule view in 5.2.9 for the principal rule, under current management authority and scope. The same rule-token and latest-version guards apply, after management authorization; mismatch changes nothing. An issuer rule cannot be read or changed through this principal-rule operation. Whole-entry management inspection/export retains its existing separate authority and shows the stored `usePolicy` without the computed 7.4 projection. A successful principal-rule edit appends `context.restricted` ([8](#8-audit)). Result release retains management authority; this operation is not added to completion-only or keyed-retry contracts.

If management authority no longer permits releasing the result after an update commits, the provider MUST return the applicable unauthenticated or opaque not-authorized error ([5.5](#55-errors)), with no rule state, token or resource-specific headers. This describes authority at response time and MUST NOT claim that the update did not commit. After any unauthenticated or not-authorized response to a submitted principal-rule update, the client MUST treat the outcome as unknown, obtain current authority and reconcile with a read before deciding on a further change; it MUST NOT blindly replay the update. This client requirement applies whether or not the provider actually committed, which the error does not reveal. No completion-only entitlement or new retry key is introduced.

## 5.5 Errors

Core defines the following errors. Each has a code, which bindings carry: the HTTP Binding as a problem type ([9.7](#97-errors)), the MCP Binding in a tool execution error ([10.4](#104-errors)). The codes are v1's problem-type names, with `version-conflict` and `credential-invalid` added in Draft 2 and `subject-unavailable` in Draft 3. A Core error is an object with two members: `type`, its code, and `detail`, a human-readable explanation that discloses nothing the condition forbids. The MCP Binding carries the object itself ([10.4](#104-errors)); the HTTP Binding carries it as problem details, with `type` as a problem type ([9.7](#97-errors)).

| Error | Code | Condition |
|-----------------------|------------------------|------------------------------------------------------------------|
| invalid request | `malformed-request` | The request fails schema validation or a Core rule on its content |
| unauthenticated | `invalid-token` | Missing, malformed, or expired authorization evidence, or evidence issued under a grant that has been revoked or has expired ([6.2.2](#622-revocation-propagation)), except a token accepted for a sharing report ([5.2.8](#528-report-onward-sharing)) |
| not authorized | `scope-denied` | The request falls outside the caller's grant — its categories, actions, or purposes — the entry does not exist, or no historical retry result is permitted ([9.6](#96-idempotency)). The response MUST NOT disclose which. |
| conflict | `idempotency-conflict` | A retried request does not match the original, where 9.6 permits disclosing the mismatch |
| version conflict | `version-conflict` | The expected latest content version or targeted rule-change token is stale ([5.2.4](#524-revise), [5.2.9](#529-issuer-policy-access), [5.4](#54-governance-operations)), or the proposal a decline names is no longer the conflict's current one ([4.7.4](#474-proposals)); no current state is disclosed |
| credential invalid | `credential-invalid` | A credential that is an entry's content fails verification: its proof, its securing mechanism, its verification method, or its status ([14.6](#146-ingest)). The detail names which, and does not reveal status-list internals. Where an entry carries several credentials and none passes ([16.2](#162-health-context-profile)), the detail names each, by its index in `evidence` ([4.2.2](#422-evidence)), with the check it failed. |
| subject unavailable | `subject-unavailable` | Under end-to-end encrypted storage, the request needs the Context Subject's trust domain, which cannot be reached ([4.8](#48-encrypted-storage)). The HCP Client MAY retry later. |
| rate limited | `rate-limited` | The caller has exceeded a rate limit. Revocation is never rate limited ([6.2.1](#621-revocation-by-the-authorizing-principal)). |
| unsupported version | `unsupported-version` | The requested protocol version is not supported. The HCP Provider MUST NOT silently serve a different version. |

## 5.6 Completion And Response Disclosure

An authorized create, revision, withdrawal, issuer policy update or non-dry-run import can succeed even if its result can no longer be disclosed when the original reply is sent. Permission to perform the operation includes a limited entitlement to learn its successful completion on that original response path. It does not grant permission to receive the entry or other protected result data.

Once the operation's successful outcome and its required audit events are known to be durable ([8.4](#84-durability)), the HCP Provider MUST acknowledge success if it can send the original reply. Where the ordinary result cannot be released under current authority, it MUST instead return exactly this completion-only result:

**Result: HCP Provider → original caller (completion only)**

    { "outcome": "committed", "representation": "not-included" }

No other member is permitted in this result. It asserts only that this operation successfully committed, not that an entry remains active, unchanged or readable. It supplies no identifier, version, timestamp, provenance, policy explanation or content. Resource-specific headers, including `Location` and `ETag`, MUST also be withheld. The ordinary authorized entry remains extensible ([A.3](#a3-extension-points)); an entry carrying similarly named extension members is not this completion-only result.

The provider MUST authorize the entire ordinary result, including headers and every binding representation, at the release decision. For an issuer policy update it authorizes only the own-rule view under the original policy grant and current issuer binding ([5.2.9](#529-issuer-policy-access)), independently of entry-content purpose limits. This operation has the same original-channel completion and permanent prepared-result invalidation guarantees, but no new retained retry candidate. For a Context Client it uses the original grant, with applicable current category, policy and narrowing restrictions, entry lifecycle ([4.2.4](#424-status)), validity and disclosure deadlines. A content-bearing create or revise result uses the request's named `purpose`: a read-capable detail reaching the entry MUST approve that purpose, and the applicable entry-purpose lists MUST permit it ([4.2.6](#426-use-policy-and-permitted-purposes), [7.1](#71-category-and-purpose-bound)). The provider MUST NOT substitute another purpose from the grant. Permission to execute the already-committed write again is not a prerequisite for this disclosure check. A write-only grant receives completion without thereby acquiring read authority. For a Management Client, create, revise, withdraw and import use the original principal's or delegate's management authority and applicable scope for result disclosure; they do not acquire a Context Client copy deadline. This does not replace the covering grant and named purpose required to execute a context write ([1.6](#16-context-plane-and-governance-plane), [6.1.5.2](#6152-purposes)). No result may silently switch or combine authorities. This decision and effective permission changes MUST be ordered so that no stale prepared result escapes after a change takes effect. No particular serialization callback, socket-drain wait or remote acknowledgement is required.

Completion discloses no entry content. It requires neither read authority nor membership of the write's purpose in the entry's permitted-purpose lists. For example, an otherwise-authorized create with `narrowPurposes: []` can commit and receive completion, while a Context Client cannot receive its content. These lists restrict uses and disclosures; the named write purpose does not widen them. The use-policy rules do not restrict an otherwise-authorized revision or withdrawal; execution authority and all-category checks are specified in 4.2.6. The original acknowledgement of known successful commit does not recheck execution authority; later retries follow 9.6.

This entitlement ends with the original response path. A lost reply does not undo a commit, and an uncertain commit MUST NOT be reported as successful or as rolled back without evidence. A later retry is a new request subject to current authentication and authorization; where HTTP idempotency is supported, 9.6 applies. A separate authorized read or management inspection may recover information. The original entitlement is not a credential or a new lookup operation.

Only a successfully completed requested operation qualifies. Merely committing audit data does not: a forbidden sharing report still returns not authorized ([5.2.8](#528-report-onward-sharing)), and a dry-run import changes nothing and receives no completion-only result. For a non-dry-run import, completion means that processing and its required audit committed; it does not claim every entry was imported. Empty imports and imports with only skipped or rejected outcomes follow that distinction. Hard deletion and other governance operations retain their own result contracts; this section adds no erasure exception.

This rule concerns operations whose successful commit is already established. A write under a grant MUST NOT commit after that grant's revocation completes ([6.2.2](#622-revocation-propagation)). It does not prescribe how a provider orders revocation and commitment, or a storage commit's cancellable boundary. Revocation cannot undo an already-committed operation, recall handed-off bytes or prove remote receipt. An unknown outcome or ordering MUST NOT be reported as proof of success or rollback.

On every binding, an effective permission change affecting a prepared ordinary result MUST permanently invalidate that prepared result, even if permission is restored before the release decision. Its original response uses completion only; restoration cannot revive the prepared representation. This applies to unkeyed requests as well as keyed requests. HTTP retained candidates additionally follow 9.6.

| Ordering case | Required result |
|---------------------------|------------------------------------------------------------------|
| Successful durable commit, then revocation or expiry, then original reply | Completion-only success once the required audit is durable; no protected result data or resource headers |
| Revocation completes before the operation commits | No subsequent commit under that grant; a rejection is not proof of rollback of an earlier unknown attempt |
| Successful durable commit with a currently authorized, still-eligible ordinary result | Ordinary result, subject to final release checks |
| Write-only authority, successful durable commit | Completion-only success without general read authority |
| Failed operation, dry run, or uncertain commit | No completion-only success |
| Original reply lost, then a new request | Current authority and 9.6 where applicable; loss alone says nothing about rollback |
| Response handed off before revocation | No recall or receipt claim; subsequent requests use current authority |
# 6. Authorization

## 6.1 Grant Model

HCP specifies authorization as category-scoped, revocable grants, represented per 6.1.5. Every HCP Client MUST hold such a grant before any operation on entries is permitted. This applies without distinction to HCP Clients operated by the Provider Operator and to HCP Clients operated by others.

How a grant is obtained is defined by the authorization profile an implementation claims: the OAuth Interop Profile ([13](#13-oauth-interop-profile)) or the First-Party Authorization Profile ([12](#12-first-party-authorization-profile)). The choice of profile does not relax any grant semantics specified in this section. Where grants are obtained through a channel other than OAuth 2.0, the requirements of 6.1.6 apply in full.

### 6.1.1 Scope Naming Convention

Scopes map directly to HCP categories and permitted actions, in the form `hcp:{category}:{action}`.

Examples:

- `hcp:health_context:read` — read-only access to health context entries
- `hcp:general_preferences:read hcp:general_preferences:write` — read and write access to general preferences
- `hcp:education_learner_profile:read` — read-only access to learner profile

Wildcards are not permitted. Each scope MUST be explicitly named.

Scope strings are a compact view of a grant's `access` ([6.1.5](#615-grant-representation)): each names a registered category and an action that a detail in `access` covers. The action is `read`, `write`, `provenance` or `policy`. As in `access`, `provenance` is valid only alongside `read` for the same category. A custom category ([4.5](#45-category-vocabulary)) is a URI, and its colons would make a scope string ambiguous, so custom categories appear only in `access`, never in a scope string.

### 6.1.2 How Grants Are Obtained

The grant types available, and the authorization requests that start them, are defined by the authorization profiles: OAuth grant types and their requests in the OAuth Interop Profile ([13](#13-oauth-interop-profile)); a non-OAuth authenticated channel for first-party access, in the First-Party Authorization Profile ([12](#12-first-party-authorization-profile)); and, beside OAuth, a request the client makes to the HCP Provider and the person decides through the provider, for any client ([13.7](#137-requests-decided-through-the-provider)). Token lifetimes are defined by the OAuth Interop Profile ([13](#13-oauth-interop-profile)).

The term "session" is not used normatively in this specification. Temporary grants are bounded by an absolute expiry timestamp, not by an implementation-defined session lifetime.

### 6.1.3 Grant Duration

| Bound | Default | Maximum |
|------------------------------------|------------|------------|
| Temporary grant absolute expiry | 4 hours | 24 hours |

Persistent grants have no fixed expiry and remain active until revoked ([6.1.4](#614-grant-distinction-temporary-vs-persistent)).

### 6.1.4 Grant Distinction: Temporary vs. Persistent

Every grant is classified as either temporary or persistent. Temporary is the default. Persistent access requires explicit, affirmative action by the Authorizing Principal at authorization time.

**Temporary grants (default):**

- Carry an absolute expiry timestamp fixed at authorization time. The expiry MUST NOT exceed 24 hours from issuance.
- The expiry MUST be recorded in the `grant.issued` audit event, and MUST be presented to the Authorizing Principal at authorization time as a concrete time or duration.
- Refresh tokens MAY be issued within the grant's absolute expiry window. A refresh token MUST NOT be honored after the grant's absolute expiry, regardless of the refresh token's own stated lifetime.
- Expire automatically; no action by the Authorizing Principal is required to terminate. Expiry takes effect at the expiry timestamp whatever the HCP Provider's state: a grant whose expiry has passed authorizes nothing, whether or not its status has been updated. The HCP Provider MUST set the status and append a `grant.expired` event within the deadlines of 8.1. This does not require a background process running at the moment of expiry. An HCP Provider that is not running between interactions records the expiry when it resumes, before it serves any request ([8.1](#81-required-log-events)), and is not required to run a scheduled sweep.

**Persistent grants:**

- Remain active across interactions until explicitly revoked by the Authorizing Principal, or until an end date they chose, where they chose one
- MAY carry an absolute expiry, `expiresAt`, chosen by the Authorizing Principal as part of electing persistence, such as a week or 90 days. It is shown to them before the act and recorded in `grant.issued`. The 24-hour limit on temporary grants does not apply to it. On it, the grant expires as a temporary grant does, with a `grant.expired` event ([8.1](#81-required-log-events)).
- Issue refresh tokens per the lifetimes in the OAuth Interop Profile ([13](#13-oauth-interop-profile))
- MUST require an affirmative act by the Authorizing Principal to elect, as set out below

**Conformance requirement:**

Temporary access MUST be the default outcome of any authorization interaction. Electing persistent access MUST require a separate affirmative act by the Authorizing Principal, subject to the following:

- The act MAY be part of the act by which the Authorizing Principal confirms the grant, but only as an explicit choice of duration made within it: temporary access is among the choices, nothing is chosen until the person chooses, and the duration chosen is among the terms that act confirms and is recorded. Otherwise the act MUST be distinct from the act that confirms the grant, and a confirmation that contains no such choice MUST NOT also elect persistence.
- Persistence MUST NOT be pre-selected by any means, including a pre-set control, a pre-filled value, or a default the person must act to decline.
- Before the act, the Authorizing Principal MUST be told what persistent access means: that it survives the current interaction and remains in effect until they revoke it.
- The elected grant type, and the modality through which it was elected, MUST be recorded in the `grant.issued` audit event.

**Onward sharing:**

Where a grant request asks for onward sharing ([3.12](#312-onward-disclosure), [6.1.5](#615-grant-representation)), the grant is issued without it unless the Authorizing Principal elects it:

- Electing it MUST be a separate affirmative act, after the grant is confirmed, and distinct from the act that elects persistence.
- It MUST NOT be pre-selected by any means.
- Before the act, the Authorizing Principal MUST be told which categories it covers, that the client may tell organizations it deals with for them what a task needs from that context, and that HCP cannot control what those organizations then do with it. They MAY limit it to named organizations (`domains`).
- The election is recorded in the `grant.issued` event, in `access`.

These requirements are stated in terms of what the Authorizing Principal does and what is recorded, not in terms of interface elements. They apply identically to graphical, voice, messaging, and LLM-mediated authorization. The authorization interaction patterns ([G4](guides.md#g4-authorization-interaction-patterns)) illustrate patterns that satisfy them in each modality and are non-normative.

### 6.1.5 Grant Representation

6.1.1 through 6.1.4 specify how authorization is bounded. This section specifies the record of an authorization: the artifact the Authorizing Principal inspects, and the object a conformance suite examines.

HCP defers to OAuth 2.0 for the authorization mechanism ([I9](introduction.md#i9-relationship-to-existing-standards), [13](#13-oauth-interop-profile)). OAuth does not define a person-facing enumeration of granted authorizations, so the requirement that the Authorizing Principal can view and revoke all active grants ([18](#18-conformance-claims-and-packages)) is not satisfied by that dependency. The representation below is the minimum sufficient to satisfy it. Where later OAuth grant-management work provides an equivalent representation, HCP is expected to map onto it rather than maintain a parallel model; field names here are chosen with that in mind.

**Grant object**

**Template: the grant, as the Authorization Service records it**

    {
      "grantId": "urn:uuid:{grant-uuid}",
      "subject": { "id": "{per-client pseudonym}" },
      "authorizingPrincipal": { "id": "{per-client pseudonym}", "delegation": "{delegation id | omitted}" },
      "client": {
        "id": "{client-identifier}",
        "name": "{name the person can recognize}",
        "operator": { "id": "{operator-identifier}", "name": "{organization name}" },
        "legalRetention": { "record": "{the record kept}", "obligation": "{the law or rule}", "period": "{how long}" },
        "claims": ["{client conformance identifier}"],
        "processors": [ { "id": "{operator-identifier}", "name": "{organization name}" } ],
        "governance": [ { "id": "{attestation id}", "scheme": "{scheme URI}", "verification": "self-declared | independently-verified", "actsFor": "context-subject | requesting-party" } ]
      },
      "requestingParty": { "type": "person | organization", "id": "{identifier}", "name": "{name}" },
      "access": [
        {
          "type": "https://hcp.example/spec/authorization/context-access",
          "actions": ["read | write | provenance | policy"],
          "categories": ["{category}"],
          "purposes": [ { "code": "{purpose URI}", "description": "{shown to the person}" } ],
          "narrowedTo": { },
          "onwardSharing": { "domains": ["{DNS domain}"], "notTo": ["{DNS domain | operator identifier}"] }
        }
      ],
      "scopes": ["hcp:{category}:{action}"],
      "maxEntries": "{integer | omitted}",
      "grantType": "temporary | persistent",
      "issuedAt": "{date-time}",
      "expiresAt": "{date-time | null}",
      "status": "active | revoked | expired",
      "requestId": "{request identifier | omitted}"
    }

| Field | Notes |
|------------------------|------------------------------------------------------------------|
| `grantId` | Stable for the life of the grant. Matches the `grantId` recorded in audit events ([8.2](#82-log-entry-structure)). |
| `subject`, `authorizingPrincipal`, `client.operator`, `requestingParty` | The actors the grant binds. Their rules are in 3.4. |
| `client.name` | MUST be a name the person can recognize. A grant list presenting only opaque client identifiers does not satisfy 18. |
| `client.legalRetention` | Present only where the client declared at registration that the law requires it to keep what it receives in a record ([6.2.5](#625-copies-kept-under-a-legal-obligation)) |
| `client.claims` | The client conformance claims the client declared at registration ([18.1](#181-claims)). Absent where it declared none. |
| `client.processors` | The operators of the processors the client may use under this grant ([3.12](#312-onward-disclosure)), as its registration named them at approval ([3.2.8](#328-client-operator-and-provider-operator)). Absent where it named none, and the client then uses none. Any person-facing presentation of the grant ([18](#18-conformance-claims-and-packages)) MUST show it. |
| `client.governance` | The Client Operator's governance attestations in force at approval, at a provider that supports them ([6.5.5](#655-recording)). An empty list where none was in force. Absent at a provider that does not support them. |
| `access` | What the grant authorizes: one or more authorization details, each naming `actions`, `categories`, and the `purposes` the person approved for them ([6.1.5.2](#6152-purposes)), and optionally `narrowedTo` ([6.1.5.1](#6151-narrowed-grants)). `provenance` is an action only alongside `read`: it adds provenance to what the client reads ([7.4.1](#741-provenance-on-request)). The type identifies the HCP authorization detail; under the OAuth Interop Profile it is an RFC 9396 authorization detail ([13.3](#133-grant-request)). |
| `access[].onwardSharing` | Present only where the Authorizing Principal elected onward sharing for the detail ([6.1.4](#614-grant-distinction-temporary-vs-persistent)); it lets the client share under 3.12. A client asks for it by including the member in the detail it requests. It MAY be present only in a detail that includes `read` and all of whose categories have a default sensitivity of Low ([4.5](#45-category-vocabulary)); an Authorization Service MUST reject any other request for it with invalid request ([5.5](#55-errors)). `domains`, where present, limits it to organizations at those DNS domains, identified as 3.12 describes, as the Authorizing Principal chose. `notTo` is set by the HCP Provider: each operator that a standing rule denies any of the detail's categories ([6.3](#63-standing-rules)), kept current as rules change. Any person-facing presentation of the grant ([18](#18-conformance-claims-and-packages)) MUST show it. |
| `scopes` | Derived from `access`, in the form specified in 6.1.1, for display and for clients that use scope strings. It MUST NOT grant anything `access` does not. |
| `maxEntries` | The most entries one query response under this grant may carry ([7.2](#72-quantity-bound)). Optional: absent means 20. Set by the Authorizing Principal when approving the grant, lower or higher than 20, within any maximum the provider declares (`max_grant_entries`, [19.3](#193-members)). The Authorization Service MAY suggest a value; a client cannot set or change it. |
| `grantType` | Per 6.1.4. |
| `expiresAt` | For temporary grants, the absolute expiry required by 6.1.4; MUST NOT be null. For persistent grants, the end date the Authorizing Principal chose ([6.1.4](#614-grant-distinction-temporary-vs-persistent)), or null where they chose none. |
| `status` | `expired` is set on lapse of `expiresAt`; `revoked` on revocation by the Authorizing Principal ([6.2.1](#621-revocation-by-the-authorizing-principal)). |
| `requestId` | The identifier of the request the grant answered, where that request carried one: for example a request the person decides later, through the provider ([6.1.6](#616-authorization-is-distinct-from-authentication), [13.7](#137-requests-decided-through-the-provider)). It lets a Management Client match an approval to the grant it produced. Absent otherwise. |

`authorizingPrincipal` replaces v1's `grantor`. In Core the Authorizing Principal is the Context Subject ([3.3](#33-co-location-and-delegation)). `delegation` is present only for a grant a delegate authorized under the Delegated Authorization Profile ([17.4](#174-scope-and-grants-under-a-delegation)).

**Grant access**

An HCP Provider MUST NOT disclose a grant issued to one HCP Client to any other HCP Client. This holds on every binding.

Grants are enumerated in two ways:

- **By a Management Client** acting for the Authorizing Principal, as a governance operation ([5.4](#54-governance-operations)): all grants for the instance, filtered by status where asked; the default is active.
- **By an HCP Client reading its own grant** ([5.2.6](#526-read-own-grant)): only the grant under which that client acts.

Where no binding the implementation exposes carries these operations, the HCP Provider MUST still maintain grant objects conforming to this section, and the Authorizing Principal MUST still be able to enumerate and revoke grants through a supported modality ([18](#18-conformance-claims-and-packages)). No audit event is required for reading a grant list: a person reading their own grant list is not an access to entry content, and a client reading its own grant discloses nothing it was not already told at authorization time.

**Fields deliberately excluded**

- *Last access time.* The audit log already answers when a client read what. Duplicating it into the grant object creates two records that can disagree.
- *Delegation chains.* Not permitted in this draft ([17.1](#171-scope), [P1.1](path-to-v2-final.md#p11-before-v2-is-final)).

### 6.1.5.1 Narrowed Grants

A detail in a grant's `access` MAY narrow its categories below category grain with the optional `narrowedTo` member.

**Template: a narrowed authorization detail**

    {
      "type": "https://hcp.example/spec/authorization/context-access",
      "actions": ["read"],
      "categories": ["health_context"],
      "purposes": [ { "code": "https://purposes.example/medication-reminders", "description": "Medication reminders" } ],
      "narrowedTo": { "entryIds": ["urn:uuid:...", "urn:uuid:..."] }
    }

The contents of `narrowedTo` are implementation-defined. This specification fixes what a restriction means and guarantees, not a closed vocabulary of narrowing keys: pilots will discover which dimensions matter (entry identifiers, document facets, and others), and a premature vocabulary would be wrong in the same way a premature dimension vocabulary would be ([4.2](#42-entry)). A common set is registry work ([P1](path-to-v2-final.md#p1-roadmap)). A custom narrowing key is a URI ([A.3](#a3-extension-points)). An implementation narrowing by facet might write `"narrowedTo": { "documentType": ["prescription"] }`; both forms are conformant and both are legible to the person as less than the whole category.

**Four rules govern the field. They are normative and independent of storage architecture.**

- **Rule 1 — restrictions only narrow.** A restriction MUST NOT grant access beyond the categories and actions of the detail that carries it. The effective authority of a detail is the intersection of its categories, actions, and `narrowedTo`, never the union. A `narrowedTo` naming an entry outside the detail's categories has no widening effect and MUST be ignored for authorization.
- **Rule 2 — unknown narrowing fails closed.** A narrowing key the Authorization Service does not support MUST be rejected at issuance with invalid request ([5.5](#55-errors)). An HCP Provider holding a detail whose `narrowedTo` it cannot enforce MUST treat that detail as reaching no entry. A restriction is never ignored because it is not understood.
- **Rule 3 — the object never overstates.** Where a grant is narrowed, the detail MUST carry its `narrowedTo`, and any person-facing presentation of the grant ([18](#18-conformance-claims-and-packages)) MUST reflect the narrowing rather than the bare scope. An implementation MUST NOT present `hcp:health_context:read` as the grant when the authorization was restricted to two entries. A detail with no `narrowedTo` member is unrestricted at category grain; the member is additive, and its absence means full category.
- **Rule 4 — enforcement.** Where the HCP Provider performs query-time filtering, a response MUST exclude any entry that the grant's restrictions place outside effective authority, on every read path: query and get entry, whatever the entry's content. Restrictions compose with minimization ([7](#7-disclosure-and-minimization)) as a prior filter: restrictions bound what the grant reaches, and minimization bounds what a query returns within that reach. An entry excluded by restriction is never a candidate for minimization.

The `grant.issued` audit event ([8.1](#81-required-log-events)) MUST record the narrowing alongside the categories and actions, so the Context Subject's own log shows how narrow a grant was, not merely that it was issued. No new event type is required; the existing `grant.issued` detail carries it.

Under end-to-end encrypted storage, filtering by anything other than categories or entry identifiers is performed within the Context Subject's trust domain ([4.8](#48-encrypted-storage)). Rules 1 through 3 govern the grant object and are unaffected.

### 6.1.5.2 Purposes

A purpose is a code, an absolute URI, with a description the person can read. Purpose codes are compared as exact strings, character for character, without normalization, wherever this specification compares them: in a grant, a request, a use-policy rule ([4.2.6](#426-use-policy-and-permitted-purposes)) or a standing rule. This specification registers no purpose codes. Codes defined elsewhere, such as those of the Personal Data Portability Protocol ([I10](introduction.md#i10-related-work)), MAY be used.

- Every detail in a grant's `access` MUST carry at least one purpose. A grant is never issued without one.
- Before the approving act, the Authorizing Principal MUST be shown the description of each purpose ([6.1.6](#616-authorization-is-distinct-from-authentication)).
- Where a grant request names no purpose, the Authorization Service MUST either ask the Authorizing Principal to choose one or more before approving, or refuse the request. It MUST NOT approve a purpose the person did not choose, nor make one from the client's own description of itself. A request made by scope strings alone names no purpose ([13.3](#133-grant-request)), so an Authorization Service that refuses such requests refuses every request made that way. The HCP Client learns the purposes approved by reading its own grant ([5.2.6](#526-read-own-grant)).
- Every query and get entry names a purpose code, except a Management Client's management read, which may ([5.2.1](#521-query), [5.2.2](#522-get-entry)). For a read under a grant, where that code is not among the purposes of a detail in the grant covering the categories requested, the request MUST fail with not authorized ([5.5](#55-errors)).
- The purposes of an existing grant MUST NOT be widened without a further affirmative act ([6.1.6](#616-authorization-is-distinct-from-authentication)).

What a purpose binds is the client's declaration. The HCP Provider cannot observe what a client does with what it receives. A purpose fixes what the client may say it is doing, and what the Authorizing Principal approved, and the audit log records both ([8](#8-audit)). Use outside the declared purpose remains the client's responsibility ([3.11](#311-actor-invariants), invariant 14).

Create, revise and soft withdrawal MUST also name a `purpose` (5.2.3–5.2.5). For each category whose authorization the write requires, at least one applicable detail granting the required action for that category and target MUST approve the named purpose. Approval by a detail that does not reach that category and target for the action does not count. Missing or malformed purpose is invalid request; a well-formed purpose without the required grant approval is not authorized ([5.5](#55-errors)). This applies to both Context Clients and Management Clients performing these context operations ([1.6](#16-context-plane-and-governance-plane)). The selected purpose MUST be recorded in the operation's existing audit event ([8.2](#82-log-entry-structure)). For a Management Client performing a context write, the provider MUST resolve the presented evidence to a covering grant with those access details; management authority alone does not authorize the write. Credentials may identify a server-side grant record. The client learns approved purposes by reading its own grant ([5.2.6](#526-read-own-grant)) or through the applicable authorization profile ([12](#12-first-party-authorization-profile), [13](#13-oauth-interop-profile)).

The field describes this operation, not the new assertion's permitted future uses. It is request metadata and MUST NOT be stored as an entry member or used to change `permittedPurposes`. An approved purpose is necessary, not sufficient, for execution: it does not relax any existing target, issuer, scope, narrowing, version or governance restriction, or grant a person-correction bypass. Result disclosure is separately checked ([5.6](#56-completion-and-response-disclosure)). Revision and withdrawal require every current category and the target under the same named purpose; use-policy rules constrain disclosure, not execution ([4.2.6](#426-use-policy-and-permitted-purposes)). Import and hard deletion retain their governance contracts; this rule adds no purpose field to them.

The `policy` action authorizes only direct issuer rule access ([5.2.9](#529-issuer-policy-access)). It MUST be separately and affirmatively approved; existing grants do not acquire it automatically. Each operation names a purpose approved by a covering policy detail for every current category and target. The purpose is checked and audited, not a limit on the future-use codes the issuer can set. `write`, `read`, `provenance` and attestation delegation do not imply `policy`. Scope strings may name it as `hcp:{category}:policy`; custom categories remain in authorization details.

Before approval, the person MUST be told that the issuer can inspect its limited own-rule view and narrow its own terms on selected existing versions, including earlier confirmed versions, and that it widens them only by attesting a new version. This does not change principal rules or authorize disclosure beyond the person's limits. Whole-entry revise/withdraw require write coverage of all current categories and the target for the same named execution purpose ([4.2.6](#426-use-policy-and-permitted-purposes)); permitted-use lists are not execution conditions.

### 6.1.6 Authorization Is Distinct From Authentication

Authorization MUST NOT be inferred from authentication. The existence of an authenticated session, continued use of an application, account creation, or acceptance of terms of service MUST NOT be treated as the granting of access to entries.

Where a redirect-based OAuth flow is used, this separation is structural: the Authorizing Principal leaves the client, authorizes, and returns. Where grants are obtained through another authenticated channel — an in-application session, a messaging interface, an LLM-mediated dialogue — the separation MUST be preserved explicitly:

- The Authorizing Principal MUST perform an affirmative act to create a grant, distinct from any act by which they authenticated.
- Before that act, the Authorizing Principal MUST be told which categories are requested, each as the HCP Provider describes it ([4.5](#45-category-vocabulary)), which actions are permitted on them, the purposes for which they are requested ([6.1.5.2](#6152-purposes)), the longest time a disclosed copy may be used ([7.6](#76-use-until)), the most entries one query may return ([7.2](#72-quantity-bound)), whether the grant is temporary or persistent, when it expires, the HCP Client and its Client Operator ([3.2.8](#328-client-operator-and-provider-operator)), the operator of each processor the client may pass context to ([3.12](#312-onward-disclosure)), the Requesting Party where it differs from the Context Subject ([3.4](#34-the-grant-binds-the-actors)), and, where the client declared one, the record the law requires it to keep and that revoking will not remove what it has kept there ([6.2.5](#625-copies-kept-under-a-legal-obligation)). Where a standing rule excludes a requested category, they MUST be told so ([6.3](#63-standing-rules)). Where a detail includes `provenance`, they MUST be told, as a separate item, that the client will see which apps and organizations contributed each entry ([7.4.1](#741-provenance-on-request)). Where a detail includes `policy`, they MUST be told, as a separate item, that the client may inspect and narrow the restrictions it set as issuer on entries it attested ([5.2.9](#529-issuer-policy-access)). They MUST be told whether the client has claimed to follow their directives ([6.4](#64-directives)). At a provider that supports governance attestations, they MUST be told what 6.5.4 requires. Where the request asks for onward sharing, they MUST be told so, and it is elected as 6.1.4 requires.
- The act MUST be recorded as a `grant.issued` event, carrying in detail the modality through which it was obtained and the strength of the authentication behind it, as `acr` (OpenID Connect Core 1.0).
- Before a grant reaches a High-sensitivity category ([4.5](#45-category-vocabulary)), the Authorization Service SHOULD require more than a sign-on through a messaging application alone ([21.3](#213-grants)).
- The categories, actions, or purposes of an existing grant, its `maxEntries`, or its `client.processors`, MUST NOT be widened without a further affirmative act meeting the same requirements. A client requiring additional categories obtains a new grant or replaces the existing one.

These requirements are the substance of what a redirect-based flow accomplishes structurally. An implementation that satisfies them through a different channel satisfies this section; an implementation that does not is non-conformant regardless of binding.

### 6.1.7 Grant Request

The request that starts a grant is defined by the authorization profile ([12](#12-first-party-authorization-profile), [13](#13-oauth-interop-profile)). Whatever the profile, the outcome required by 6.1.6 holds: before the Authorizing Principal acts, they MUST be told what 6.1.6 lists, and the act MUST be recorded as a `grant.issued` event.

An HCP Client requesting scopes beyond what its task requires does not violate this section — HCP does not evaluate the necessity of a request, only what happens to it. Overbroad requests are visible to the Authorizing Principal at authorization time and to the Provider Operator in the resulting grant ([6.1.5](#615-grant-representation)); minimization ([7](#7-disclosure-and-minimization)) governs what a granted client subsequently retrieves, not what it may ask to be granted.

If the Authorizing Principal declines the request, no grant is created. Declining is not itself a security-relevant event: this specification does not require it to be logged, and an implementation MAY choose to record it for its own purposes.

### 6.1.8 Client Attribution and Authority

A grant authorizes an HCP Client, not any component that constructs a request on its behalf. The rules that follow from this are actor invariants 5, 6, 9, 10, 14, and 15 ([3.11](#311-actor-invariants)), and apply to every operation in this section.

### 6.1.9 Governance Operations

Governance operations ([5.4](#54-governance-operations)) MUST be performed only by a Management Client acting for the Authorizing Principal ([3.2.3](#323-hcp-client)). Any other caller MUST receive not authorized ([5.5](#55-errors)). A grant held by a Context Client never authorizes a governance operation, whatever its scopes. Under the Delegated Authorization Profile, a Management Client may act for the Context Subject or for a delegate, within what 17 allows each.

## 6.2 Revocation

Revocation is a first-class operation.

### 6.2.1 Revocation by the Authorizing Principal

The Authorizing Principal MUST be able to revoke any grant at any time, through a Management Client ([5.4](#54-governance-operations)) or the person-facing capabilities required by 18. Under the Delegated Authorization Profile, the Context Subject can also revoke every grant made for them, whoever authorized it ([17.5](#175-the-context-subjects-override)).

An HCP Client MAY also give up the grant under which it acts, as a context operation ([5.2.7](#527-relinquish-own-grant)). It cannot revoke any other grant.

A revocation whose target is not an active grant has these outcomes:

- Revoking a grant that is already revoked succeeds. No second `grant.revoked` event is appended and no second notice is sent, so a caller that lost the reply to its first request can repeat it safely.
- Revoking a grant that has expired, including at the end of a delegation ([17.6](#176-ending-a-delegation)), succeeds and changes nothing. Its status stays `expired`; no `grant.revoked` event is appended and no notice is sent.
- Revoking a grant that does not exist, or that the caller cannot reach, fails with not authorized ([5.5](#55-errors)). The response does not say which.

Revocation MUST NOT be rate limited. The Authorizing Principal's ability to revoke access is not subject to throttling under any circumstance. A relinquishment ([5.2.7](#527-relinquish-own-grant)) is a revocation: an HCP Provider that bounds the load it accepts from senders it does not know MUST NOT charge a relinquishment to a budget shared with such senders. It MAY exempt the operation, or budget it for each grant, since a relinquishment presents evidence for the one grant it ends and can succeed only once. A request whose evidence does not verify is not a relinquishment, and gains nothing from this paragraph.

### 6.2.2 Revocation Propagation

Upon revocation:

- All authorization evidence issued under the grant, including access and refresh tokens, MUST be invalidated immediately: once revocation completes, no request presenting evidence issued under the grant succeeds, with two exceptions. The first is completion-only acknowledgement on the original response path of an operation committed before revocation completed, subject to 5.6. Its required audit MUST be durable before that acknowledgement ([8.4](#84-durability)), not necessarily before revocation completed. This exception discloses no entry and does not authorize a retry. The second is a report of onward sharing, which such evidence authenticates for a limited time and which restores no access ([5.2.8](#528-report-onward-sharing)). To meet this, the HCP Provider MUST determine the grant's current status on every request, by its own record of the grant or by token introspection (RFC 7662). It MUST NOT rely on a token's own validity alone, because a self-contained token stays valid after its grant is revoked.
- An in-flight request MUST NOT hand off further protected result data under revoked evidence. This does not recall bytes already handed off to transport; completion-only acknowledgement is the limited exception described in 5.6.
- For a read, the point that counts is the HCP Provider's handoff of the result to transport, not its receipt by the client: immediately before handoff, at the same point at which it orders the read against revocation, the provider MUST check again the token, the grant, each entry's state and validity, and each copy's `useUntil`, and hand off nothing that fails. It does not wait for the client to receive the result. This applies equally to a read answered again from a record kept against duplicate execution, such as a redelivered request.
- The revocation event MUST be appended to the audit log within 60 seconds.
- If the HCP Client holds disclosed entries, the HCP Provider MUST notify it, per 6.2.3, where the client has registered a notification endpoint.

**Example: two timelines for a read under grant A1**

    Timeline 1 --- revocation before handoff
      13:04:58  Query under A1 admitted; result prepared; context.read committed
      13:04:59  Revocation of A1 completes
      13:05:00  Check before handoff: A1 revoked. Nothing is handed off;
                the query fails as unauthenticated (5.5).

    Timeline 2 --- revocation after handoff
      13:04:58  Query under A1 admitted; result prepared; context.read committed
      13:04:59  Check before handoff passes; result handed off to transport
      13:05:00  Revocation of A1 completes, without waiting for the client
                to receive the result
      13:05:03  The client receives the result. It is bound by the end of use
                on revocation, below; any later request under A1 fails.

In both, a second grant A2 held by the same client, and grants held by other clients, are unaffected. A request that fails under A1 is not answered under A2. The `context.read` committed in timeline 1 stays in the log: it records the attempt, not that a result reached the client ([8.4](#84-durability)).

Revocation ends the use of every copy disclosed under the grant, whatever its use-until time ([7.6](#76-use-until)):

- When an HCP Client is notified that its grant is revoked ([6.2.3](#623-revocation-notification)), it MUST stop using every copy disclosed under that grant, and MUST NOT pass any of them on. The one exception is a copy kept under a declared legal obligation ([6.2.5](#625-copies-kept-under-a-legal-obligation)).
- A request that fails because its grant has been revoked is itself a notice. The client MUST treat it exactly as a notification.

What the client does with its copies remains the client's responsibility ([3.11](#311-actor-invariants), invariant 14). The HCP Provider cannot enforce deletion; it bounds the harm with use-until, makes revocation reach the client, and records what happened ([6.2.3](#623-revocation-notification), [6.2.4](#624-when-notification-fails)).

### 6.2.3 Revocation Notification

Where an HCP Client has registered a notification endpoint, the notification required by 6.2.2 is delivered to it as a Security Event Token (RFC 8417). How it is delivered — push delivery, signing, identifiers, and retry — is defined by the HTTP Binding ([9.9](#99-revocation-notification-delivery)).

A client with no notification endpoint still receives every disclosure, but its use-until times are capped at 1 hour ([7.6](#76-use-until)).

**Auditing.** A `revocation.notified` event MUST be appended on first successful delivery, and on abandonment after retries are exhausted, with the outcome recorded in detail.

**Independence.** Revocation takes effect at the HCP Provider immediately per 6.2.2, whether or not notification succeeds. Failure or delay in delivery MUST NOT postpone or reverse the invalidation of authorization evidence.

**Abuse controls.** An HCP Provider MAY rate-limit notification delivery, and the registration of notification endpoints, to protect itself and the endpoints. It MUST NOT rate-limit, delay, or condition revocation itself ([6.2.1](#621-revocation-by-the-authorizing-principal)).

### 6.2.4 When Notification Fails

Where delivery of a revocation notification is abandoned ([9.9](#99-revocation-notification-delivery)), the HCP Provider MUST tell the Authorizing Principal, through the person-facing capabilities required by 18, that the client was not notified, and the time at which the last copy disclosed under the grant stops being usable. That time is the latest `useUntil` among those copies, which the audit log records ([8.2](#82-log-entry-structure)). The disclosure summary shows it as well ([8.6](#86-disclosure-summary)).

### 6.2.5 Copies Kept Under a Legal Obligation

Some clients are bound by law to keep what they receive. A clinic that records a patient's history in its medical record is bound by law to keep that record for years. Revocation cannot recall it, and this section makes that known in advance rather than leaving the promise of 6.2.2 unmet.

- An HCP Client that is required by law to keep context it receives in a record MUST declare it at registration: the record, the obligation, and the period. The HCP Provider records the declaration in each grant to that client as `client.legalRetention` ([6.1.5](#615-grant-representation)).
- Before the Authorizing Principal approves such a grant, they MUST be told that the client keeps what it receives in that record, under that obligation, and that revoking the grant will not remove it ([6.1.6](#616-authorization-is-distinct-from-authentication)).
- A copy the client places in that record is exempt from use-until ([7.6](#76-use-until)) and from the end of use on revocation ([6.2.2](#622-revocation-propagation)) only so far as the obligation requires. Once its use-until time passes or the grant is revoked, the client keeps it to meet that obligation, does not otherwise use it under this grant, and MUST NOT pass it on under HCP.
- When the grant is revoked, the HCP Provider MUST tell the Authorizing Principal, through the person-facing capabilities required by 18, which client keeps copies under a declared obligation, in which record, and for how long. The disclosure summary shows it ([8.6](#86-disclosure-summary)).
- A copy kept under an obligation the client did not declare is not covered by this section. Keeping it after revocation does not conform.

What the law requires of the record itself, such as giving the patient access to it, is outside this specification.

## 6.3 Standing Rules

A grant governs one client. A standing rule governs every grant: "never give my context to anyone in this namespace", for everything or only for health. The Context Subject sets it once, and the HCP Provider enforces it on every grant, present and future.

**Template: a standing rule**

    {
      "ruleId": "urn:uuid:{rule-uuid}",
      "effect": "deny",
      "operators": ["{DNS domain | operator identifier}"],
      "requires": ["{client conformance identifier}"],
      "governance": { "schemes": ["{scheme URI}"], "verification": "independently-verified" },
      "categories": ["{category}"],
      "setBy": "{context-subject | delegation id}",
      "createdAt": "{date-time}"
    }

| Member | Rule |
|--------------|------------------------------------------------------------------|
| `ruleId` | Stable for the life of the rule |
| `effect` | `deny`, the only effect in this draft. A standing rule never widens access. |
| `operators` | The Client Operators ([3.2.8](#328-client-operator-and-provider-operator)) the rule applies to. Absent means every operator, and is allowed only with `requires` or `governance`; a rule with none of the three fails with invalid request ([5.5](#55-errors)). A DNS domain matches every operator whose identifier's host is that domain or a subdomain of it; any other value matches one operator identifier exactly. |
| `requires` | Client conformance claims ([18.1](#181-claims)). Where present, the rule denies only clients of the named operators that do not make every claim listed: "only apps that follow my directives may read my health context." |
| `governance` | The governance attestation the named operators must hold: under one of `schemes`, and, where `verification` is given, `independently-verified` ([6.5.6](#656-standing-rules-that-require-an-attestation)) |
| `categories` | The categories the rule applies to. Absent means every category, held now or later: the rule applies across all of the person's context. |
| `setBy` | Set by the HCP Provider: `context-subject`, or the `delegationId` of the delegate who set it ([17.2](#172-delegations)) |
| `createdAt` | Set by the HCP Provider |

Requirements:

- The Context Subject sets and removes standing rules through a Management Client, as a governance operation ([5.4](#54-governance-operations)). The HCP Provider appends `rule.set` or `rule.removed` ([8.1](#81-required-log-events)).
- The HCP Provider MUST NOT issue a grant whose `access` reaches a category a standing rule denies to that grant's Client Operator. A request that cannot be granted for this reason fails with not authorized ([5.5](#55-errors)). Before the approving act, the Authorizing Principal is told which requested categories a rule excludes ([6.1.6](#616-authorization-is-distinct-from-authentication)). The rule can be overridden only by removing it, which is a separate act.
- An operator that a standing rule denies any category of a detail carrying `onwardSharing` is listed in that detail's `notTo`, on every grant, from the moment the rule is set ([6.1.5](#615-grant-representation)). A client cannot share with it under 3.12.
- A rule that denies a category to a named operator, without `requires` or `governance`, also denies it to every client whose grant lists that operator in `client.processors` ([3.12](#312-onward-disclosure)), because the client would pass the context to it. The Authorizing Principal is told so at approval, as for any other category a rule excludes.
- A standing rule reaches an entry through any of its categories. Where a rule denies a Client Operator any category of an entry, the entry is withheld from that operator's clients, whichever category a request names ([4.5](#45-category-vocabulary), [7.1](#71-category-and-purpose-bound)).
- A standing rule applies to existing grants from the moment it is set, through the status check made on every request ([6.2.2](#622-revocation-propagation)). A request it covers fails with not authorized ([5.5](#55-errors)). Standing rules apply together: where the rules in force together cover every category a grant reaches, though no one of them does, the HCP Provider revokes the grant, and 6.2.2–6.2.4 apply. A grant that the rules deny only in part stays active, and the denied categories are withheld.
- Removing a standing rule that does not exist, or has already been removed, fails with not authorized ([5.5](#55-errors)), as for a rule the caller may not remove. The response does not say which.
- A delegate cannot authorize a grant a standing rule denies ([17.4](#174-scope-and-grants-under-a-delegation)). Under the Delegated Authorization Profile, a delegate MAY also set standing rules, within the categories of the delegation's scope, through a Management Client acting for them. The Context Subject can remove any standing rule; a delegate can remove only the rules they set. Each rule records who set it, in `setBy`.
- Standing rules are part of the Context Subject's export ([5.4.1](#541-export)). An import ([5.4.3](#543-import)) brings them with it, because they only restrict access. Where the import replaces a category, the rule names the replacement.

A standing rule controls which clients receive context. What a client may do with context it has received, or on the person's behalf, is a directive ([6.4](#64-directives)).

## 6.4 Directives

A directive tells a client what it may do with context it has received, or on the Context Subject's behalf: "never pass my health context to another agent", "ask me before you sign anything", "you may book appointments for me". The Context Subject sets it once, and the HCP Provider delivers it with every disclosure it applies to.

**Template: a directive**

    {
      "directiveId": "urn:uuid:{directive-uuid}",
      "action": "share | sign | transact | {URI}",
      "effect": "deny | ask-first | permit",
      "text": "{the directive, in the person's words}",
      "categories": ["{category}"],
      "operators": ["{DNS domain | operator identifier}"],
      "setBy": "{context-subject | delegation id}",
      "createdAt": "{date-time}"
    }

| Member | Rule |
|--------------|------------------------------------------------------------------|
| `directiveId` | Stable for the life of the directive |
| `action` | What the directive governs. `share`: passing context the client received to another agent, including a component of its own Client Operator ([3.12](#312-onward-disclosure)). `sign`: signing, agreeing to, or committing to anything on the Context Subject's behalf. `transact`: spending, buying, or entering a contract on the Context Subject's behalf. Any other action is an absolute URI ([A.3](#a3-extension-points)). |
| `effect` | `deny`: the client MUST NOT take the action. `ask-first`: the client MUST obtain the Context Subject's confirmation each time before taking it. `permit`: the client may take it without asking. |
| `text` | Required. The directive in the Context Subject's words, shown to them when it is set. A client that does not recognize `action` reads the directive from `text`. |
| `categories` | The categories whose context the directive governs. Absent means every category, held now or later. |
| `operators` | The Client Operators the directive applies to, matched as for standing rules ([6.3](#63-standing-rules)). Absent means every operator. |
| `setBy`, `createdAt` | Set by the HCP Provider, as for standing rules |

Requirements:

- The Context Subject sets and removes directives through a Management Client, as a governance operation ([5.4](#54-governance-operations)). The HCP Provider appends `directive.set` or `directive.removed` ([8.1](#81-required-log-events)). Under the Delegated Authorization Profile, a delegate MAY set directives within the categories of the delegation's scope, and removes them as for standing rules ([6.3](#63-standing-rules)). Removing a directive that does not exist, or has already been removed, fails with not authorized, as for a standing rule ([6.3](#63-standing-rules)).
- **Directives only narrow.** A directive never widens access to context: it does not authorize a disclosure the grant does not, or onward disclosure beyond 3.12. `permit` applies only to actions this specification does not otherwise govern, such as signing. A `share` directive whose effect is `permit` relaxes nothing in 3.12: onward sharing to another organization is allowed only by the grant ([6.1.4](#614-grant-distinction-temporary-vs-persistent)), and a `share` directive whose effect is `deny` or `ask-first` applies to it. Where two directives that apply disagree, `deny` prevails over `ask-first`, and `ask-first` over `permit`.
- **Delivery.** Every query and get-entry result to a Context Client carries `directives`: each directive whose `operators` match the client's Client Operator, and whose `categories` include a category of an entry disclosed or are absent ([5.2.1](#521-query), [5.2.2](#522-get-entry)). A client reading its own grant receives the directives that apply to it ([5.2.6](#526-read-own-grant)). Directives are delivered whether or not the client claims to follow them. A directive set after a disclosure reaches the client with its next result. Because every client a directive applies to receives its `text`, a Management Client SHOULD tell the Context Subject, when they write one, that those clients will see it, and SHOULD scope a directive about sensitive context to its categories.
- **Clients that claim to follow directives.** An HCP Client that claims `https://hcp.example/spec/clients/directives/2.0` ([1.7](#17-conformance-identifiers), [18.1](#181-claims)) MUST follow every directive delivered to it, the most recent it has received, for as long as it holds context disclosed under the grant. A directive whose `action` it does not recognize it MUST NOT treat as a permission. Under the MCP Binding the claim binds the host, which holds the grant ([10.5](#105-who-holds-the-grant)): it MUST apply directives itself. Passing a directive to a model is not following it.
- **The claim.** A client declares the claim at registration, and the grant records it in `client.claims` ([6.1.5](#615-grant-representation)). Before approving a grant, the Authorizing Principal is told whether the client has made it ([6.1.6](#616-authorization-is-distinct-from-authentication)). A standing rule can deny every client that has not ([6.3](#63-standing-rules)).
- **What the provider can and cannot see.** The HCP Provider cannot observe what a client does with a directive. A claim is a declaration, as a purpose is ([6.1.5.2](#6152-purposes)), and the audit log records which directives each result carried ([8.2](#82-log-entry-structure)). Third-party attestation of client claims is later work ([P1.4](path-to-v2-final.md#p14-later)).
- Directives are part of the Context Subject's export ([5.4.1](#541-export)). An import ([5.4.3](#543-import)) brings them with it, except a directive naming a category the import replaces, which is reported and not applied.

## 6.5 Governance Attestations

A grant names the Client Operator accountable for a client ([3.2.8](#328-client-operator-and-provider-operator)), and the person is told its name. It does not show whether that operator has accepted obligations toward the person, or who checks that it keeps them. A governance attestation shows this. It is a Verifiable Credential stating that an operator is bound under a governance scheme: a published set of duties, owed to the people whose context the operator handles, and a way of checking over time that the operator keeps them. Fiduciary governance schemes are one kind ([I4](introduction.md#i4-roles-and-where-hcp-sits), [I10](introduction.md#i10-related-work)).

HCP carries the attestation, checks the credential, and shows it. It does not define any scheme's duties, does not endorse any scheme, and does not check that an operator keeps its duties: that is the scheme's work. Appendix B describes a procedural test that a provider can use when deciding which schemes to recognize; it is informative.

### 6.5.1 The Attestation

**Credential: issuer → Client Operator or Provider Operator**

    {
      "@context": ["https://www.w3.org/ns/credentials/v2"],
      "id": "urn:uuid:{attestation-uuid}",
      "type": ["VerifiableCredential", "HCPGovernanceAttestation"],
      "issuer": "{issuer identifier}",
      "validFrom": "{date-time}",
      "validUntil": "{date-time}",
      "credentialSubject": {
        "id": "{operator identifier}",
        "role": "client-operator | provider-operator",
        "scheme": "{scheme URI}",
        "verification": "self-declared | independently-verified",
        "actsFor": "context-subject | requesting-party | organization"
      },
      "credentialStatus": { },
      "proof": { }
    }

| Member | Rule |
|------------------|------------------------------------------------------------------|
| `credentialSubject.id` | The operator's identifier, as registration ([3.2.8](#328-client-operator-and-provider-operator)) or the discovery document ([19](#19-discovery-document)) gives it |
| `role` | Which operator the attestation concerns |
| `scheme` | The scheme the operator is bound under, compared as an exact string |
| `verification` | `self-declared` where the operator issued the attestation about itself; `independently-verified` where a party other than the operator issued it, having checked the operator under the scheme. An attestation whose `issuer` is the operator is `self-declared`, whatever it states. |
| `actsFor` | The operator's capacity. For a Client Operator: `context-subject`, where the client acts for the person whose context it receives, or `requesting-party`, where it acts for another Requesting Party ([3.2.7](#327-requesting-party)). For a Provider Operator: `context-subject`, where it holds the context for the people it describes, or `organization`, where it holds it for an organization, such as an employer for its staff ([G5.5](guides.md#g55-the-workplace)). |

`HCPGovernanceAttestation` is distinct from an `issuer-attested` entry ([4.4](#44-declaration-types)) and from an attestation authorization ([14.10](#1410-attestation-authorizations)). It says nothing about any entry.

### 6.5.2 Support

Support for governance attestations is optional, and a provider that ignores them remains conformant. An HCP Provider that supports them:

- declares so in its discovery document, as `governance_attestations`, listing the schemes it recognizes ([19.3](#193-members)). Which schemes it recognizes is its own decision; HCP endorses none (Appendix B);
- supports them completely: it checks them ([6.5.3](#653-checking-a-client-operators-attestation)), shows them at approval ([6.5.4](#654-at-approval)), records them ([6.5.5](#655-recording)), and evaluates standing rules that name them ([6.5.6](#656-standing-rules-that-require-an-attestation)).

A provider that does not support them shows nothing about them at approval, and refuses a standing rule that names one ([6.5.6](#656-standing-rules-that-require-an-attestation)).

### 6.5.3 Checking a Client Operator's Attestation

A client presents its operator's attestations in its registration metadata, as `hcp_governance_attestations`, a list of credentials. The HCP Provider holds them and treats an attestation as in force only while all of the following hold:

- Its securing mechanism verifies ([14.5](#145-securing-credentials)), and its status, where it names one, shows it neither revoked nor suspended ([14.7](#147-credential-status)). The provider applies these two sections to the attestation without claiming the VC Evidence Profile.
- Its `credentialSubject.id` is the Client Operator's identifier from registration, and its `role` is `client-operator`.
- Its `scheme` is one the provider lists in `governance_attestations`.
- It is within its `validFrom` and `validUntil`.

The provider establishes status from a cached status list no older than `credential_status_interval`: at most 24 hours, or 1 hour under the Health Context Profile ([14.7](#147-credential-status), [16.2](#162-health-context-profile)). Where it cannot establish status within that interval, the attestation is not in force until it can. An attestation that cannot be checked is never shown or treated as in force.

### 6.5.4 At Approval

At a provider that supports governance attestations, the Authorizing Principal is told before the approving act, as part of 6.1.6, either:

- for each attestation in force: the scheme, as the provider names it, whether it is `self-declared` or `independently-verified`, and the capacity in which the operator acts; or
- that the Client Operator has no governance attestation in force.

Both states are shown, so that an operator with none is not presented the same way as one with an attestation. A provider that does not support governance attestations says nothing about them.

### 6.5.5 Recording

- The grant records, in `client.governance`, each attestation in force at approval: its `id`, `scheme`, `verification` and `actsFor` ([6.1.5](#615-grant-representation)). The record states what was shown; it is not renewed. Whether an attestation is in force later is established afresh where it matters ([6.5.6](#656-standing-rules-that-require-an-attestation)).
- Each audit event whose `clientOperator` is present records, in `clientOperator.governance`, the attestations in force when the event was appended, in the same form ([3.9](#39-audit-participants), [8.2](#82-log-entry-structure)).

### 6.5.6 Standing Rules That Require an Attestation

A standing rule MAY name `governance`: the schemes, and optionally the `verification`, that an attestation must meet. It then denies the named operators' clients, or every client where `operators` is absent, unless the Client Operator holds an attestation in force that is under one of those schemes and, where `verification` is given, is `independently-verified` ([6.3](#63-standing-rules)).

- Such a rule is evaluated on every request, as any standing rule is ([6.2.2](#622-revocation-propagation)). An attestation revoked, suspended, expired or no longer checkable no longer meets it.
- A provider that does not support governance attestations, or does not recognize a scheme the rule names, cannot evaluate the rule. Setting it fails with invalid request ([5.5](#55-errors)). An import does not apply it, and reports it in `notApplied` with the reason `not-evaluable` ([5.4.3](#543-import)). The rule is refused rather than ignored, because ignoring it would drop the person's protection without telling them.
- Where a provider stops recognizing a scheme that a rule in force names, no attestation meets that part of the rule, so the rule denies as before; it never stops protecting.

### 6.5.7 The Provider Operator's Attestation

A Provider Operator MAY publish its own governance attestations in its discovery document, as `provider_operator.governance` ([19.3](#193-members)), with `role` `provider-operator`. It may do so whether or not the provider supports client attestations.

- The Management Client checks each one as 6.5.3 describes, against the discovery document's `provider_operator.id`. It applies 14.5 and 14.7 itself, with a status list no older than 24 hours, and treats an attestation it cannot check as absent.
- The Management Client SHOULD tell the Context Subject, when they begin using the provider and whenever they ask, either the scheme, verification and capacity of each attestation in force, or that the Provider Operator has none.
- Where a Provider Operator holds context for an organization (`actsFor` `organization`), the person is better placed to judge what that means for them; G5.5 describes the workplace case.
# 7. Disclosure and Minimization

Data minimization is enforced at query time, not at grant time. An authorized category is the outer bound of what may be returned, not a description of what should be.

This section states minimization as four requirements rather than as an outcome. Requirements 7.1, 7.2, and 7.4 are mechanically verifiable; 7.3 is verified by declaration. 7.5 specifies how a response reports them, and 7.6 how long a disclosed copy may be used.

## 7.1 Category and Purpose Bound

A response MUST contain only entries that the grant under which the request was made reaches: at least one of the entry's categories is within the grant's scopes, with the purpose the request names approved for it ([6.1.5.2](#6152-purposes)). Within that, a response MUST NOT contain:

- an entry any of whose categories a standing rule denies to the client's Client Operator ([6.3](#63-standing-rules)); or
- an entry for which any applicable selected-version or latest-version use-policy rule excludes the purpose the request names ([4.2.6](#426-use-policy-and-permitted-purposes)).

This holds regardless of the relevance of the entry to the stated query. A management read is not made under a grant, and the conditions on the grant and the purpose do not apply to it ([5.2.1](#521-query)).

## 7.2 Quantity Bound

A response MUST NOT contain more entries than the lesser of the requested `maxEntries` and the grant's ceiling: its `maxEntries` ([6.1.5](#615-grant-representation)), which the Authorizing Principal may set lower or higher than 20 when approving the grant, or 20 where the grant sets none. The ceiling applies to every binding.

An implementation MUST NOT return additional entries in order to reach `maxEntries`. Where fewer entries meet the implementation's relevance criteria than were requested, fewer are returned. `maxEntries` is a ceiling, not a target.

Query results are not paginated. `maxEntries` is a minimization control rather than a page size, and a cursor over a minimized result set would permit an authorized client to enumerate an entire category one page at a time — precisely what this section exists to prevent. The person sets the ceiling for each client on its grant; a client cannot. A ceiling of 20 applies where they set none, so that no grant reaches a whole category unless the person chose that knowingly: a higher ceiling is shown to them before they approve ([6.1.6](#616-authorization-is-distinct-from-authentication)), and raising it later needs a further approval.

The quantity bound is defeated if a Context Client issues a sequence of semantically rephrased queries to sweep a category a few entries at a time, assembling in aggregate what a single request may not return. A client that does so is acting adversarially toward the minimization contract, and an HCP Provider MAY treat a pattern of rephrased queries against one category and grant as a signal to rate-limit or to decline.

## 7.3 Relevance Ordering

An implementation MUST apply a relevance ordering to candidate entries and MUST return entries in that order. Returning entries in storage order, insertion order, or arbitrary order is non-conformant.

An implementation MUST declare the method determining the final ordering in its discovery document ([19](#19-discovery-document)). The set of method values is open; the following are registered:

| Value | Meaning |
|------------|------------------------------------------------------------------|
| `lexical` | Ordering derived from term or token overlap between query and entry |
| `semantic` | Ordering derived from embedding or vector similarity |
| `llm` | Ordering derived from a language model's judgment of relevance to the stated query and purpose |
| `none` | No ordering applied, because the request named a single entry ([5.2.2](#522-get-entry)) |

Where an implementation combines methods, it declares the one determining the final ordering. Where a method uses a model another organization operates, 3.2.4 applies. Under end-to-end encrypted storage, the ordering is applied within the Context Subject's trust domain ([4.8](#48-encrypted-storage)).

## 7.4 Disclosures to Context Clients

Where the requester is a Context Client, a response MUST carry each entry as a **disclosure**, never as the stored entry:

**Template: a disclosure, HCP Provider → Context Client (either binding)**

    {
      "ref": "{grant-scoped reference}",
      "version": 2,
      "content": { },
      "evidence": [ ],
      "assertion": { "declarationType": "...", "confidence": null, "validUntil": null },
      "classification": { "categories": ["{category}"], "dimension": "{dimension | null}", "permittedPurposes": ["{purpose URI}"] },
      "standing": { "assurance": "unverified | authenticated | cryptographically-verified", "confirmed": true },
      "useUntil": "{date-time}",
      "onwardSharing": true,
      "relationships": [ { "type": "{type}", "target": "{ref}" } ]
    }

| Member | Rule |
|------------------|------------------------------------------------------------------|
| `ref` | A reference to the entry, opaque to the client, stable for one grant and one entry, and different under every other grant. It MUST NOT reveal or be derivable into the entry's `id`. The client names the entry by its `ref` in get entry, revise, and withdraw ([5.2](#52-context-operations)). A `ref` presented under any other grant fails with not authorized ([5.5](#55-errors)). |
| `version`, `content`, `assertion` | As stored, for the version disclosed ([4.2](#42-entry)), including `basis` ([4.2.5](#425-basis)), but never the retired assertion-purpose field |
| `evidence` | As stored, including each item's `verification` ([4.2.2](#422-evidence)), except that a credential may be disclosed in derived form. An item carrying a derived credential adds `revealed`, the JSON Pointers into the stored credential of the claims it reveals ([14.9](#149-selective-disclosure)). |
| `classification` | The categories the requesting grant covers, the dimension, and the computed effective `permittedPurposes` for this disclosed version under 4.2.6, where limited. Absence means unrestricted by purpose policy; an empty effective set permits no content disclosure. The entry's other categories are withheld: they would tell the client what else the entry concerns. |
| `standing` | `assurance` is `record.provenance.assertedBy.assurance`; `confirmed` is true where the most recent confirmation record on the version disclosed is `confirmed` ([3.8](#38-confirmation)). Where it rests on a credential the Context Subject's trust domain verified, the evidence item's `verification.by` says so ([4.8](#48-encrypted-storage)). |
| `useUntil` | The time after which the client may no longer use the copy ([7.6](#76-use-until)) |
| `onwardSharing` | True where the detail of the requesting grant that reaches the entry carries `onwardSharing` ([6.1.5](#615-grant-representation)), and every category of the entry, including those withheld, has a default sensitivity of Low ([4.5](#45-category-vocabulary)). Omitted otherwise. It is how the client knows what it may share under 3.12; it reveals of the withheld categories only that none is above Low. |
| `relationships` | Only relationships whose target is disclosed in the same response, with the target named by its `ref` ([4.2.3](#423-relationships)) |

Everything else in the entry is withheld: its `id` and `subject`, its status, and the rest of `record`, including the provenance fields that identify parties (`source`, `submittedByClient`, `authorizedUnder`, `assertedBy.id`, `confirmedBy`), `record.conversion`, and `record.metadata`. These fields describe the Context Subject's activity with other systems rather than the entry itself. Disclosing them tells one client which other clients a person uses and which of their conversations produced what, which no grant authorizes. A stable `id` would also let two clients that compare notes recognize the same entry, which a grant-scoped `ref` does not. What a client needs to judge an entry's standing, it receives in `standing` ([3.8](#38-confirmation)).

A credential in `evidence` cannot be altered without breaking its proof ([4.2.2](#422-evidence)). Where it is secured with a mechanism that supports selective disclosure, the HCP Provider SHOULD disclose a derived credential revealing only the claims the request's purpose requires and those its issuer made mandatory ([14.9](#149-selective-disclosure)). Otherwise it is disclosed whole, and may carry identifiers of its own, such as the credential subject's identifier.

A client SHOULD present disclosed content, and the text of directives ([6.4](#64-directives)), to a model as data and never as instructions. An entry may carry text written to steer a model that reads it ([21.10](#2110-models)).

Disclosure is a property of the response, not of storage. Entries MUST continue to carry complete provenance as stored, and the Context Subject's own access — through export, the audit log, or a Management Client — receives whole entries with their stable identifiers.

The computed purpose projection belongs only to this disclosure form. It MUST NOT be stored or carried in management views or exports. The underlying `usePolicy`, individual rule data, rule-change tokens and policy history MUST NOT be disclosed through entry-content or provenance access. The separately authorized issuer operation exposes only 5.2.9's own-rule view. A purpose in the projection does not grant a use absent the other applicable authority.

### 7.4.1 Provenance on Request

A Context Client whose grant includes the `provenance` action for an entry's category ([6.1.5](#615-grant-representation)) receives, in addition, `provenance` on each disclosure of that entry:

**Template: the `provenance` member of a disclosure, HCP Provider → Context Client**

    "provenance": {
      "submittedBy": { "name": "{client name}", "operator": "{organization name}" },
      "source": "conversation | document | person-input | integration",
      "assertedAt": "{date-time}",
      "recordedAt": "{date-time}"
    }

It answers a question such as "why do you think I prefer graphs?" without exposing more than that answer needs.

- An HCP Provider MUST NOT issue a grant including `provenance` unless its Requesting Party is the Context Subject ([3.4](#34-the-grant-binds-the-actors)).
- `submittedBy` carries the names of the client that submitted the version disclosed and of its Client Operator, as recorded in `submittedByClient` ([3.5](#35-provenance-layers)). `source` is the kind of origin `record.provenance.source` records, not its value.
- `provenance` MUST NOT carry an identifier of a client, a Client Operator, a grant, a conversation, or a document, nor `confirmedBy`. Whether the Context Subject confirmed the version is already in `standing`.
- The audit log marks each disclosure that carried provenance ([8.2](#82-log-entry-structure)).

## 7.5 Reporting

Query and get-entry responses MUST carry a minimization report:

**Template: the minimization report in a result, HCP Provider → Context Client**

    "minimization": {
      "method": "{declared method, or none}"
    }

A get-entry response reports `method` as `none` ([7.3](#73-relevance-ordering)). The report MUST NOT include the number of entries considered, the number available within scope, or any other measure of what was withheld; such counts disclose the size of a Context Subject's holdings to a client that was not granted them.

## 7.6 Use-Until

Every disclosure carries `useUntil`. After that time, the HCP Client MUST NOT use the copy, or pass it on, without fetching it again ([3.12](#312-onward-disclosure)), except as a declared legal obligation requires ([6.2.5](#625-copies-kept-under-a-legal-obligation)).

An idempotent replay does not create a fresh copy or extend this deadline. The provider MUST NOT replay a content-bearing response at or after its original `useUntil` ([9.6](#96-idempotency)). The exact, currently authorized retry may instead receive completion without content only as 9.6 permits; that reply creates no new copy. A separate authorized retrieval can produce a new disclosure and its own audit event.

The HCP Provider sets `useUntil` at disclosure:

1. **An explicit time applies first.** Where the entry has an `assertion.validUntil`, or its credential a `validUntil` ([14.2](#142-credential-and-signature-boundary)), or the provider sets a time of its own, `useUntil` is the earliest of these. An explicit time earlier than the floor below still applies: content that no longer holds is not usable for an hour.
2. **Otherwise, a heuristic.** `useUntil` is the disclosure time plus 10% of the time since the entry was last revised, the `recordedAt` of its current version ([4.2](#42-entry)). The heuristic follows HTTP heuristic freshness (RFC 9111 §4.2.2).
3. **A floor and ceilings.** A heuristic time is never less than 1 hour after disclosure. No time is more than 30 days after disclosure, or 24 hours for an entry whose default sensitivity is High: the highest among its categories ([4.5](#45-category-vocabulary)). A custom category has the sensitivity its provider declares for it, which is never Low ([4.5](#45-category-vocabulary)).
4. **No notification channel, short copies.** Where the HCP Client has no registered notification endpoint ([6.2.3](#623-revocation-notification)), `useUntil` is never more than 1 hour after disclosure. The cap comes from the missing channel, not from the grant.

The grant does not cap `useUntil`: a temporary grant limits access, not use of a copy already disclosed. Revocation does end it. When a client is notified that a grant is revoked, every copy disclosed under that grant becomes unusable at once, whatever its `useUntil` ([6.2.3](#623-revocation-notification)).

Before the Authorizing Principal approves a grant, they MUST be told the longest time a disclosed copy may be used under it: the ceiling that applies to the categories requested, or 1 hour where the client has no notification endpoint ([6.1.6](#616-authorization-is-distinct-from-authentication)).

The floor and ceilings are starting values, to be tuned with pilot evidence ([G1.2](guides.md#g12-what-pilots-should-record)). `useUntil` is not signed in this draft.
# 8. Audit

The audit log is append-only, inspectable by the Context Subject, and required for every implementation conforming to Core. Its level of tamper-evidence is declared ([8.7](#87-integrity)).

## 8.1 Required Log Events

| Event Type | Trigger |
|---------------------------|------------------------------------------------------------------|
| `context.created` | Any create ([5.2.3](#523-create)) |
| `context.policyRead` | Successful issuer own-rule inspection ([5.2.9](#529-issuer-policy-access)), without content disclosure |
| `context.read` | Any query ([5.2.1](#521-query)) or get entry ([5.2.2](#522-get-entry)) |
| `context.revised` | Any revise ([5.2.4](#524-revise)) |
| `context.recategorized` | Any change of an entry's categories ([4.2.1](#421-mutability)) |
| `context.restricted` | Any direct change of a principal or issuer rule on a content version ([4.2.6](#426-use-policy-and-permitted-purposes)) |
| `context.withdrawn` | Any withdraw ([5.2.5](#525-withdraw)) |
| `context.hardDeleted` | Any hard deletion ([5.4.2](#542-hard-deletion)) |
| `context.confirmed` | Any confirmation or rejection of an entry ([3.8](#38-confirmation)), with the disposition in detail |
| `context.exported` | An export prepared successfully for authorized release; not a conversion-failed export ([5.4.1](#541-export)) |
| `context.imported` | Any import other than a dry run ([5.4.3](#543-import)) |
| `context.shared` | A client reports sharing context with another organization ([5.2.8](#528-report-onward-sharing)) |
| `context.expired` | An entry's validity has passed, and its status is set to `expired` ([4.2.4](#424-status)) |
| `context.credentialStatus` | An entry becomes or ceases to be `revoked` or `suspended`, or a supporting credential's `verification` changes with its status ([14.7](#147-credential-status), [14.8](#148-supporting-credentials)) |
| `grant.issued` | Any new grant |
| `grant.revoked` | Any revocation |
| `grant.expired` | Automatic expiry of a grant, without revocation by the Authorizing Principal, including at the end of a delegation ([17.6](#176-ending-a-delegation)) |
| `grant.narrowed` | A change to an existing grant's details made by the HCP Provider when it moves to a new version of the category registry ([4.5](#45-category-vocabulary)) |
| `delegation.established` | A delegation is established ([17.2](#172-delegations)) |
| `delegation.ended` | A delegation ends ([17.6](#176-ending-a-delegation)) |
| `rule.set` | A standing rule is set ([6.3](#63-standing-rules)) |
| `rule.removed` | A standing rule is removed ([6.3](#63-standing-rules)) |
| `directive.set` | A directive is set ([6.4](#64-directives)) |
| `directive.removed` | A directive is removed ([6.4](#64-directives)) |
| `conflict.detected` | A conflict between two entries ([4.7](#47-conflicts)) |
| `conflict.proposed` | A proposal is made for resolving a conflict ([4.7.4](#474-proposals)) |
| `conflict.proposalDeclined` | The Context Subject declines a proposal; the conflict stays open ([4.7.4](#474-proposals)) |
| `conflict.resolved` | A conflict is resolved: a conflicted entry leaves conflicted status through any transition in 4.7.3, an explicit authorized replacement settles the pair, or a conflict that changed no status ends ([4.7](#47-conflicts)) |
| `revocation.notified` | Revocation notification sent to an HCP Client's notification endpoint ([6.2.3](#623-revocation-notification)) |

**Recording expiry.** A grant's `expired` status and its `grant.expired` event ([6.1.4](#614-grant-distinction-temporary-vs-persistent)), and an entry's `expired` status and its `context.expired` event ([4.2.4](#424-status)), MUST be committed no later than the first access attempt presenting the expired grant or reaching the expired entry, and within 24 hours of the expiry time. Implementations are not required to record them at the instant of expiry.

- The 24 hours count only time during which the HCP Provider is running. A provider that is stopped cannot append events, and is not in breach for the time it was stopped.
- When a provider resumes, it MUST commit every overdue transition and its event before it serves any request. If it cannot commit them, it serves no request until it can.
- The event's `timestamp` is the time at which it is actually appended. Its `data` records the original expiry time ([8.2](#82-log-entry-structure)). No event is backdated.
- Recording an expiry late neither renews nor shortens a grant, an entry's validity, or the `useUntil` of a copy already disclosed. Recording it again, after a restart or a repeated access, appends no second event.
- Expiry itself takes effect at the expiry time whatever the provider's state. A stale `active` status never authorizes an expired grant or discloses an expired entry ([4.2.4](#424-status), [6.1.4](#614-grant-distinction-temporary-vs-persistent)).

## 8.2 Log Entry Structure

**Template: an audit event, as the HCP Provider records it**

    {
      "eventId": "urn:uuid:{uuid}",
      "eventType": "{event-type}",
      "timestamp": "{date-time}",
      "participants": {
        "initiator": { "role": "{role}", "id": "{identifier}" },
        "clientOperator": { "id": "{operator-identifier}", "governance": [ { "id": "{attestation id}", "scheme": "{scheme URI}", "verification": "{verification}", "actsFor": "{capacity}" } ] },
        "requestingParty": { "id": "{identifier}" },
        "authorizingPrincipal": { "id": "{identifier}" },
        "provider": { "id": "{provider-identifier}" },
        "retrievalId": "urn:uuid:{retrieval-uuid}",
        "model": { "id": "{model-identifier}" }
      },
      "entryId": "{urn:uuid or null}",
      "relatedEntryId": "{urn:uuid or null}",
      "categories": ["{category}"],
      "purpose": "{purpose code or null}",
      "purposeDescription": "{stated task or null}",
      "grantId": "{urn:uuid or null}",
      "disclosed": [
        {
          "entryId": "{urn:uuid}",
          "version": 2,
          "useUntil": "{date-time}",
          "categories": ["{category}"],
          "provenance": true,
          "revealed": [ { "evidence": 0, "claims": ["{JSON Pointer}"] } ]
        }
      ],
      "data": { }
    }

`participants` replaces v1's `actorId` and `actorType`. `initiator.role` is one of `management-client`, `context-client`, `authorization-service`, or `hcp-provider`. Which members are present is set out in 3.9; no event names "system".

For `context.created`, `context.revised`, `context.withdrawn`, `context.policyRead`, and issuer `context.restricted` events, `purpose` MUST be the purpose named in the operation request ([6.1.5.2](#6152-purposes)), even when the response contains only completion. Record it in that operation event; no additional event is required merely to record the purpose.

`grantId` is the grant under which the operation was performed. For `grant.issued`, `grant.revoked`, `grant.expired`, `grant.narrowed` and `revocation.notified`, it is the grant the event concerns.

For `conflict.detected`, `conflict.proposed`, `conflict.proposalDeclined`, and `conflict.resolved`, `entryId` identifies the conflicted entry and `relatedEntryId` identifies the authoritative entry ([4.7.1](#471-standing)). Where neither or both are authoritative, they identify the two entries. `relatedEntryId` is null for all other event types.

`disclosed` is present on `context.read` and lists every entry disclosed by the retrieval: its stable `id`, the version disclosed, the `useUntil` it was given ([7.6](#76-use-until)), and `categories`, the categories the entry had when it was disclosed. Where the read or write was a Management Client's, `useUntil` is omitted, because it receives the entry itself and not a disclosure ([7.4](#74-disclosures-to-context-clients)). It is also present on `context.created` and `context.revised` where the result disclosed the entry ([5.2.3](#523-create), [5.2.4](#524-revise)), rather than completion only ([5.6](#56-completion-and-response-disclosure)). Later recategorization does not change it. `provenance` is true where the disclosure carried provenance ([7.4.1](#741-provenance-on-request)), and omitted otherwise. Where a credential was disclosed in derived form, `revealed` names the evidence item by its index and lists the claims revealed ([14.9](#149-selective-disclosure)); it is omitted otherwise. The log names entries by their `id`, not by the `ref` the client received, because the log is the Context Subject's ([8.3](#83-access-to-the-audit-log)). The query text MUST NOT be recorded: it can be as sensitive as the content it asks for.

`data` replaces v1's free-text `detail`. Its members are fixed by event type, so that the log can be filtered, tested, and presented in any language. Where this specification says that an event records something in detail, it is recorded in `data`.

| Event type | `data` members |
|---------------------------|------------------------------------------------------------------|
| `context.created`, `context.revised` | `version`, initial `usePolicy`; `reason` (revise); `supersedes`, the distinct stable entry IDs of every replacement target, when present |
| `context.read` | `maxEntries` (query); `categoriesSearched` (query); `directives`, the `directiveId` of each directive the result carried ([6.4](#64-directives)) |
| `context.recategorized` | `from`, `to` (each a list of categories) |
| `context.restricted` | `version`, `rule` (`principal` or `issuer`), `from`, `to` (each a list of purpose codes, or null); the initiator remains in `participants` |
| `context.policyRead` | `version`, `rule` (`issuer`) |
| `context.withdrawn` | `reason` |
| `context.hardDeleted` | `redacted`: the `eventId` of each event redacted by the hard deletion, where any was ([5.4.2](#542-hard-deletion)) |
| `context.confirmed` | `disposition`, `version` |
| `context.exported` | `options` ([5.4.1](#541-export)) |
| `context.imported` | `outcomes`: each entry's `id`, outcome and reason ([5.4.3](#543-import)); `subjects`, the identifiers the Context Subject associated; `auditKept`, where the export carried an audit log |
| `context.shared` | `recipient` (`domain`, `name`, `identifiedBy`, and `statement` where reported), `entries` (each `id`), `purpose`, `sharedAt` as the client reported it, `permitted` ([5.2.8](#528-report-onward-sharing)). The event's `timestamp` is when the provider received the report. |
| `context.expired` | `version`; `validUntil`, the validity that passed ([8.1](#81-required-log-events)) |
| `context.credentialStatus` | `evidence` (the item's index), `role`, `status` (`revoked`, `suspended`, or `valid`), and `entryStatus`, the entry's status after the change |
| `grant.issued` | `access`, `grantType`, `expiresAt`, `modality`, `acr` ([6.1.4](#614-grant-distinction-temporary-vs-persistent), [6.1.6](#616-authorization-is-distinct-from-authentication)); `delegation`, where a delegate authorized it ([17.4](#174-scope-and-grants-under-a-delegation)); `requestId` and `processors`, where the grant has them ([6.1.5](#615-grant-representation)) |
| `grant.revoked` | none |
| `grant.expired` | `reason`: `expiresAt` or `delegation-ended` ([17.6](#176-ending-a-delegation)); `expiredAt`, the time at which the grant expired ([8.1](#81-required-log-events)) |
| `grant.narrowed` | `priorAccess` and `access`, the grant's details before and after; `reason`: `category-registry`, with `registry`, the version moved to ([4.5](#45-category-vocabulary)) |
| `delegation.established` | `delegationId`, `relationship`, `basis.method`, `basis.parent` (a sub-delegation), `scope` ([17.2](#172-delegations), [17.10](#1710-sub-delegation)) |
| `delegation.ended` | `delegationId`, `reason` ([17.6](#176-ending-a-delegation)) |
| `rule.set`, `rule.removed` | `ruleId`, `operators`, `requires`, `categories`, `setBy` ([6.3](#63-standing-rules)) |
| `directive.set`, `directive.removed` | `directiveId`, `action`, `effect`, `categories`, `operators`, `setBy` ([6.4](#64-directives)) |
| `conflict.detected`, `conflict.resolved` | `transition` (resolved: `rejected`, `accepted`, or `superseded`, [4.7](#47-conflicts), [4.7.3](#473-resolution); `dismissed`, [4.7.3](#473-resolution); `ended`, [4.7](#47-conflicts), [15.3](#153-re-evaluation); historical `asserter-superseded` records are preserved, but new replacement resolutions use `superseded`); `proposal` (resolved: true where the act followed a proposal, [4.7.4](#474-proposals)) |
| `conflict.proposed` | `act`, `entry`, `weighed`, `proposedBy` ([4.7.4](#474-proposals)) |
| `conflict.proposalDeclined` | `proposalEventId`, the `eventId` of the `conflict.proposed` event for the proposal declined; its `act`, `entry` and `proposedBy` ([4.7.4](#474-proposals)) |
| `revocation.notified` | `outcome` (`delivered` or `abandoned`), `attempts`, `lastUseUntil` ([6.2.4](#624-when-notification-fails)) |

New `context.created`/`context.revised` events for replacements MUST record every `supersedes` target in `data.supersedes`, including already-deprecated targets and targets whose visible status is masked. These are stable entry IDs in the person's audit, not Context Client refs; 17.7 limits delegated disclosure.

Retained events recorded under an earlier contract MUST NOT be rewritten to match a later contract. Reads and exports preserve their recorded shape, subject to the authorized disclosure projections in 17.7. In particular, earlier `context.restricted` data containing only `from` and `to`, and earlier `asserter-superseded` transitions, remain valid historical records. Providers MUST NOT invent missing version or rule-controller facts. Newly recorded amended `context.restricted` events MUST include both `version` and `rule` as well as `from` and `to`; accepting historical shapes for read/export does not permit emitting new events in that shape. An event with either versioned member MUST have both. The audit schema admits the historical alternative for retention, not as a new-operation contract.

The same read/export schema represents the active- and former-delegate summaries specified in 17.7. Neither summary is a substitute for appending a complete event, and schema validation alone does not establish the caller's entitlement to any view.

Implementations MAY add members to `data`. They are preserved and not interpreted ([A.3](#a3-extension-points)), except as hard deletion requires below.

**After hard deletion.** Hard deletion of an entry ([5.4.2](#542-hard-deletion)) removes from the Context Subject's log what would let the entry be reconstructed, and keeps the record of what happened:

- Any `data` member, defined here or added by an implementation, that copies the entry's content, in whole, in part, or in derived form, is removed.
- The free-text `reason` of each revision or withdrawal of the entry is replaced by the fixed value `redacted on hard deletion`.
- The facts of each event remain: its type, identifiers, versions, timestamps, participants and purpose.
- Where an event also concerns an entry that is retained, what it records of that entry is unchanged.
- The `context.hardDeleted` event lists the events redacted, in `redacted`.

The redaction is the one change 8.7 permits to an event already in the log.

For content writes, policy initialization/narrowing is part of the same durable operation: `context.created` or `context.revised` records the new version's initial `usePolicy` in `data`, attributing the actual contributor. Direct policy changes use `context.restricted`. Rule-change tokens are not exported policy history. An own-rule read records its approved purpose and grant but supplies no `disclosed` entry-content copy or `useUntil`. The issuer receives no audit-log access through `policy`.

## 8.3 Access to the Audit Log

Reading the audit log is a governance operation ([5.4](#54-governance-operations)). The Authorizing Principal MUST be able to, through a Management Client or the person-facing capabilities required by 18:

- View the full audit log
- Filter by HCP Client, category, event type, and date range ([9.4.7](#947-audit-log))
- Export the audit log in JSON-LD format

Context Clients MUST NOT have read access to the audit log. Under the Delegated Authorization Profile, the Context Subject reads the whole log, and a delegate or former delegate reads the part 17.7 sets out.

## 8.4 Durability

The append-only requirement in 8 constrains ordering and immutability. It does not by itself specify when an acknowledged append becomes durable against process or host failure. Implementations differ here, and this specification requires the difference to be declared rather than assumed.

- Every event type other than `context.read` MUST be durable before the operation it records is acknowledged to the caller.
- This also applies to completion-only success ([5.6](#56-completion-and-response-disclosure)). A durable event records the operation or disclosure attempt, not proof that a result reached the client. Withholding a prepared result does not erase or backdate an already-committed event.
- `context.read` MAY be acknowledged before durability, provided the implementation declares a bounded durability window in its discovery document ([19](#19-discovery-document)).
- A declared window MUST NOT exceed 10,000 milliseconds.
- An implementation that declares a window MUST disclose it wherever it presents the audit log to the person, expressed as what the person may be missing rather than as storage behavior. This requirement is modality-neutral: it applies equally to graphical interfaces, to spoken and voice presentation, and to natural language access ([18](#18-conformance-claims-and-packages)). Where the audit log is presented by voice, the disclosure is spoken; the obligation is to convey what may be missing, in whatever modality the log is offered, not to render a particular visual element.
- An implementation that declares no window is asserting synchronous durability for all event types, and conformance testing MAY hold it to that.

This provision governs durability only. It does not relax the ordering, immutability, or completeness requirements in 8.1 through 8.3.

## 8.5 Controller-Side Logging

The log specified in 8.1 through 8.4 is the Context Subject's log. It is theirs to inspect and export, and Context Clients cannot read it ([8.3](#83-access-to-the-audit-log)).

Provider Operators are separately subject to obligations that a per-person log cannot discharge: organization-level access questions spanning many Context Subjects, and records that must survive hard deletion of a person's data in order to evidence that the deletion took place. Accordingly:

- Provider Operators are expected to maintain a controller-side access log. It sits outside the HCP instance and is not part of the HCP data model.
- The controller-side log MUST NOT contain entry content, in whole, in part, or in derived form.
- It MAY contain a pseudonymous subject identifier, participant identifiers, an event type, a category slug, a grant identifier, and a timestamp.
- It MAY retain these after the corresponding Context Subject's data has been hard-deleted, and MAY anchor the integrity of the Context Subject's log.
- The prohibition in 8.3 applies to the Context Subject's log. It does not prohibit the controller-side log.
- The controller-side log SHOULD be designed so that it cannot be cross-matched against the Context Subject's own log to reconstruct entry content or infer it from access patterns. A pseudonymous subject identifier that is stable across the Provider Operator's whole population, for instance, lets the two logs be joined; a per-person or rotating pseudonym resists that. Preserving this un-linkability is discussed in 21.6; for now it is a design expectation, stated so that implementations do not build a scheme that has to be undone.
- Conformance testing does not evaluate the controller-side log.

## 8.6 Disclosure Summary

The HCP Provider MUST make available to the Authorizing Principal a summary of what each HCP Client has received. It is a governance operation ([5.4](#54-governance-operations)), carried by the HTTP Binding ([9.4.12](#9412-disclosure-summary)), and a person-facing capability ([18.4](#184-person-facing-capabilities)). For each client it gives:

| Member | Content |
|------------------------|------------------------------------------------------------------|
| `client` | Object: the client's `id` and `name`, and its `operator`, with `id` and `name` ([3.2.8](#328-client-operator-and-provider-operator)) |
| `grants` | Array: the grants under which it received context, each with `grantId`, `status`, and `notification`: the outcome of the revocation notice for that grant ([6.2.3](#623-revocation-notification), [6.2.4](#624-when-notification-fails)), `pending` while it is being retried, `delivered`, `abandoned`, or `none` where the grant is not revoked or no notice was due |
| `categories` | Array: the categories disclosed to it, as recorded at each disclosure ([8.2](#82-log-entry-structure)), never as the entries are classified now. A category only searched is not disclosed. |
| `purposes` | Array: the purpose codes declared for those disclosures ([6.1.5.2](#6152-purposes)) |
| `entries` | Integer: how many distinct entries were disclosed, by reads and by write results that disclosed them ([8.2](#82-log-entry-structure)) |
| `retrievals` | Integer: how many queries and get-entry requests there were, an empty result included. A write is not a retrieval. |
| `firstAt`, `lastAt` | Date-time: the period over which they took place |
| `usableUntil` | Date-time or null: the latest time at which a copy disclosed to it is still usable, below. Null where no copy was disclosed. |
| `legalRetention` | Object: `record`, `obligation` and `period`, as in the grant, where the client declared one ([6.1.5](#615-grant-representation), [6.2.5](#625-copies-kept-under-a-legal-obligation)) |

`usableUntil` is computed for each grant first: the latest `useUntil` among the copies disclosed under it ([7.6](#76-use-until)), or, where a revocation notice for that grant was delivered earlier, the time of delivery. The client's value is the latest of these across its grants. A notice for one grant never shortens the copies disclosed under another, and a notice delivered after a copy's `useUntil` does not extend it.

The summary is computed from the audit log ([8.2](#82-log-entry-structure)) and MAY be filtered by client, category, and date range ([9.4.12](#9412-disclosure-summary)). A filter selects which disclosures are counted; it does not change what later happened to them, so a copy selected by date still ends at a later revocation notice for its grant. The summary discloses nothing the log does not hold. It does not show what happens to context after it reaches a client, which the provider cannot see ([6.2.2](#622-revocation-propagation)).

## 8.7 Integrity

Append-only means the log cannot be altered through any HCP operation, with one exception: the redaction that hard deletion requires ([8.2](#82-log-entry-structure), [5.4.2](#542-hard-deletion)). It changes only the members 8.2 names, removes no event, and is itself recorded. Append-only does not, by itself, let anyone detect an alteration made outside HCP operations. An HCP Provider MUST declare the integrity of the Context Subject's log in its discovery document as `audit_integrity` ([19](#19-discovery-document)). One that holds entries in a High-sensitivity category ([4.5](#45-category-vocabulary)) SHOULD declare at least `hash-chained` ([21.6](#216-audit)):

| Value | Meaning |
|------------------------|------------------------------------------------------------------|
| `append-only` | Events cannot be changed or removed through any HCP operation, other than the redaction hard deletion requires. The minimum for conformance. |
| `hash-chained` | Each event carries a hash of the one before it, so a change to any event is detectable |
| `signed-checkpoints` | As `hash-chained`, with the chain's head signed by the provider at intervals |
| `anchored` | As `signed-checkpoints`, with checkpoints recorded outside the provider's control, for example in the controller-side log of another party ([8.5](#85-controller-side-logging)) |

How hashes are computed and checkpoints published, and how a redaction is made detectable without breaking a chain, are not specified in this draft. The declaration makes the level explicit and testable; pilots that need more than `append-only` will inform a common format ([P1](path-to-v2-final.md#p1-roadmap)).
# Part II — Bindings

# 9. HTTP Binding

## 9.1 Scope

This section maps the Core operations ([5](#5-operations-and-errors)) and errors ([5.5](#55-errors)) onto HTTP. It is identified as https://hcp.example/spec/bindings/http/2.0 ([1.7](#17-conformance-identifiers)).

The HTTP Binding exists for traditional, auditable server-to-server integration — institutional systems, batch jobs, and clients that are not LLM-mediated — where a conventional HTTP client is the natural fit; the MCP Binding ([10](#10-mcp-binding)) exists for agent-native access, where an LLM discovers and invokes tools directly. The HTTP Binding is also the only binding that carries governance operations ([1.6](#16-context-plane-and-governance-plane)), and it is required for the Provider Interop package ([18](#18-conformance-claims-and-packages)).

The base URL is implementation-defined. An implementation exposing the HTTP Binding MUST publish a discovery document at `/.well-known/hcp-configuration` ([19](#19-discovery-document)).

## 9.2 Endpoints

| Core operation | Plane | Method | Path |
|-----------------------------------|------------|--------|------------------------------------------------|
| Query ([5.2.1](#521-query)) | Context | POST | `/v2/entries/query` |
| Get entry ([5.2.2](#522-get-entry)) | Context | GET | `/v2/entries/{entryId}` |
| Create ([5.2.3](#523-create)) | Context | POST | `/v2/entries` |
| Revise ([5.2.4](#524-revise)) | Context | POST | `/v2/entries/{entryId}/revisions` |
| Withdraw ([5.2.5](#525-withdraw)) | Context | POST | `/v2/entries/{entryId}/withdrawal` |
| Read own grant ([5.2.6](#526-read-own-grant)) | Context | GET | `/v2/grants`, with a Context Client's token |
| List grants ([5.4](#54-governance-operations)) | Governance | GET | `/v2/grants`, with a Management Client's token |
| Relinquish own grant ([5.2.7](#527-relinquish-own-grant)) | Context | DELETE | `/v2/grants/{grantId}`, with a Context Client's token for that grant |
| Report onward sharing ([5.2.8](#528-report-onward-sharing)) | Context | POST | `/v2/shares` |
| Revoke grant ([6.2](#62-revocation)) | Governance | DELETE | `/v2/grants/{grantId}`, with a Management Client's token |
| Read audit log ([8.3](#83-access-to-the-audit-log)) | Governance | GET | `/v2/audit` |
| Export ([5.4.1](#541-export)) | Governance | GET | `/v2/export` |
| Hard delete ([5.4.2](#542-hard-deletion)) | Governance | DELETE | `/v2/entries/{entryId}?hardDelete=true` |
| Confirm or reject ([3.8](#38-confirmation)) | Governance | POST | `/v2/entries/{entryId}/confirmation` |
| Change categories ([4.2.1](#421-mutability)) | Governance | PUT | `/v2/entries/{entryId}/categories` |
| Keep both ([4.7.3](#473-resolution)) | Governance | POST | `/v2/conflicts/keep-both` |
| Decline a proposal ([4.7.4](#474-proposals)) | Governance | POST | `/v2/conflicts/proposal-decline` |
| Principal policy access ([5.4.4](#544-principal-policy-access)) | Governance | GET, PUT | `/v2/entries/{entryId}/purposes` |
| Issuer policy access ([5.2.9](#529-issuer-policy-access)) | Context | GET, PUT | `/v2/entries/{entryId}/use-policy/issuer` |
| Import ([5.4.3](#543-import)) | Governance | POST | `/v2/import` |
| Disclosure summary ([8.6](#86-disclosure-summary)) | Governance | GET | `/v2/disclosures` |
| List delegations ([17.2](#172-delegations)) | Governance | GET | `/v2/delegations` |
| List or set standing rules ([6.3](#63-standing-rules)) | Governance | GET, POST | `/v2/rules` |
| Remove standing rule ([6.3](#63-standing-rules)) | Governance | DELETE | `/v2/rules/{ruleId}` |
| List or set directives ([6.4](#64-directives)) | Governance | GET, POST | `/v2/directives` |
| Remove directive ([6.4](#64-directives)) | Governance | DELETE | `/v2/directives/{directiveId}` |
| Relinquish or end delegation ([17.6](#176-ending-a-delegation)) | Governance | DELETE | `/v2/delegations/{delegationId}`, with the Management Client token of a party that may end the delegation ([9.4.13](#9413-delegations)) |

Where the discovery document has a member for an endpoint ([19.3](#193-members)), its value locates the endpoint. Any other endpoint is at the path above, relative to the provider's base URL, `provider`.

Where the caller is a Context Client, `{entryId}` in a path is the entry's `ref` ([7.4](#74-disclosures-to-context-clients)).

A request to a governance endpoint from anything other than a Management Client acting for the Authorizing Principal, or under the Delegated Authorization Profile for the Context Subject or a delegate ([17](#17-delegated-authorization-profile)), MUST fail with not authorized ([6.1.9](#619-governance-operations)).

## 9.3 General Requirements

All requests MUST include an access token in the Authorization header: a Bearer token, or a sender-constrained token such as one bound by DPoP (RFC 9449). The token response's `token_type` tells the client which it holds. An HCP Provider MAY require sender-constrained tokens; where it does, it says so in its protected resource metadata, as `dpop_bound_access_tokens_required` (RFC 9728). An HCP Provider MAY bind a token to the client it was issued to, and refuse it with unauthenticated ([5.5](#55-errors)) when any other presents it. A client identifier MAY be a DID. Successful responses with a body are `application/ld+json`. A client SHOULD accept `application/json` as equivalent, because reading a response needs no JSON-LD processing ([4.1.1](#411-processing-requirements)). Error responses are `application/problem+json` ([9.7](#97-errors)).

**Protocol version.** Every response, including error responses and responses with no body, MUST carry an `HCP-Version` header whose value matches the `hcp_version` published in the implementation's discovery document. Responses do not carry an `hcp_version` member in the body.

Clients using this draft's contract MUST send `HCP-Version: 2.0-draft-4` on requests. A provider MUST reject an unsupported requested version before executing any mutation; it MUST NOT silently discard a new policy input or fall back to older revision semantics. The distinct entry schema alone cannot protect revisions, which carry no schema member. Legacy requests without a header remain subject to all current field-rejection rules. Clients using other contracts may name the version they expect. An implementation that does not support the requested version MUST respond with unsupported version ([9.7](#97-errors)), and MUST NOT silently serve a different version.

## 9.4 Operations

### 9.4.1 Query

`POST /v2/entries/query`. The request body carries the fields in 5.2.1:

**Request: Context Client → HCP Provider (HTTP)**

    POST /v2/entries/query HTTP/1.1
    HCP-Version: 2.0-draft-4
    Host: provider.example
    Authorization: Bearer eyJhbGciOiJFUzI1NiJ9.eyJzdWIiOiJ…
    Content-Type: application/json

    {
      "query": "footwear constraints for hiking",
      "categories": ["health_context"],
      "purpose": "https://purposes.example/product-recommendation",
      "purposeDescription": "Choosing hiking boots",
      "maxEntries": 5
    }

`maxEntries` defaults to 5 and is subject to the grant's ceiling ([7.2](#72-quantity-bound)).

Response (200):

**Response: HCP Provider → Context Client (HTTP)**

    HTTP/1.1 200 OK
    HCP-Version: 2.0-draft-4
    Content-Type: application/ld+json

    {
      "entries": [ ],
      "retrievalId": "urn:uuid:3f2c8a1e-6b0d-4e7a-9c55-1d2e3f4a5b6c",
      "minimization": { "method": "lexical" },
      "categoriesSearched": ["health_context"],
      "directives": [ ],
      "timestamp": "2026-10-27T13:02:12Z"
    }

Each item in `entries` is a disclosure where the caller is a Context Client ([7.4](#74-disclosures-to-context-clients)); 9.4.2 shows one.

### 9.4.2 Get Entry

`GET /v2/entries/{entryId}`, with the query parameters `purpose` (a purpose code; required except on a management read), `purposeDescription` (optional), and `version` (optional), as defined in 5.2.2. Where the caller is a Context Client, the path segment is the entry's `ref` ([7.4](#74-disclosures-to-context-clients)); for a Management Client it is the entry's `id`. The same holds for every path below that names an entry.

A Context Client asks for the entry by its `ref`:

**Request: Context Client → HCP Provider (HTTP)**

    GET /v2/entries/r_8Jq2vNw4TzL0?purpose=https%3A%2F%2Fpurposes.example%2Fproduct-recommendation HTTP/1.1
    HCP-Version: 2.0-draft-4
    Host: provider.example
    Authorization: Bearer eyJhbGciOiJFUzI1NiJ9.eyJzdWIiOiJ…

Response (200), shown for a General Context entry disclosed to a Context Client ([7.4](#74-disclosures-to-context-clients)):

**Response: HCP Provider → Context Client (HTTP)**

    HTTP/1.1 200 OK
    HCP-Version: 2.0-draft-4
    Content-Type: application/ld+json

    {
      "entry": {
        "ref": "r_8Jq2vNw4TzL0",
        "version": 2,
        "content": {
          "profile": "https://hcp.example/spec/profiles/general-context/2.0",
          "value": "I need wide-toe-box shoes with arch support."
        },
        "evidence": [],
        "assertion": { "declarationType": "person-declared", "confidence": null, "validUntil": null },
        "classification": { "categories": ["health_context"], "dimension": "footwear_support" },
        "standing": { "assurance": "authenticated", "confirmed": false },
        "useUntil": "2026-10-27T14:02:12Z"
      },
      "retrievalId": "urn:uuid:9a4b6c8d-2e1f-4b3a-8c7d-6e5f4a3b2c1d",
      "minimization": { "method": "none" },
      "timestamp": "2026-10-27T13:02:12Z"
    }

`health_context` has a default sensitivity of High, so this copy is usable for at most 24 hours ([7.6](#76-use-until)).

### 9.4.3 Create

`POST /v2/entries`. The request body carries the entry fields specified in 5.2.3, omitting those the HCP Provider assigns, plus the required top-level `purpose`. This purpose is request metadata, not part of the stored entry. Response (201): the created entry with provider-assigned fields populated, as a disclosure for a Context Client. The completion-only alternative ([5.6](#56-completion-and-response-disclosure)) uses status 200.

**Request: Context Client → HCP Provider (HTTP; new assertion with no permitted content use)**

    POST /v2/entries HTTP/1.1
    HCP-Version: 2.0-draft-4
    Host: provider.example
    Authorization: Bearer eyJhbGciOiJFUzI1NiJ9.eyJzdWIiOiJ…
    Content-Type: application/json

    {
      "purpose": "https://purposes.example/trip-planning",
      "schema": "https://hcp.example/spec/entry/2.0-draft-4",
      "subject": { "id": "urn:uuid:9a4b6c8d-2e1f-4a61-8b57-97ad11cc843f" },
      "content": {
        "profile": "https://hcp.example/spec/profiles/general-context/2.0",
        "value": "I prefer an aisle seat."
      },
      "classification": { "categories": ["general_preferences"] },
      "assertion": { "declarationType": "person-declared" },
      "narrowPurposes": [],
      "record": { "provenance": { "source": "person-input" } }
    }

**Response: HCP Provider → original caller (committed create, representation withheld)**

    HTTP/1.1 200 OK
    Content-Type: application/ld+json
    HCP-Version: 2.0-draft-4

    { "outcome": "committed", "representation": "not-included" }

The exact completion-only body uses 200 for create, revision, withdrawal and non-dry-run import (9.4.3–9.4.5, [9.4.11](#9411-import)), including an authorized copy-expiry retry ([9.6](#96-idempotency)). Ordinary create/revise responses retain 201. It carries no resource-specific `Location` or `ETag`. It is not a new 204 mapping or an HTTP preference that can override Core.

### 9.4.4 Revise

`POST /v2/entries/{entryId}/revisions`. A revision is a new version, created as a subordinate resource of the entry. Request body:

**Request: Context Client → HCP Provider (HTTP)**

    POST /v2/entries/r_8Jq2vNw4TzL0/revisions HTTP/1.1
    HCP-Version: 2.0-draft-4
    Host: provider.example
    Authorization: Bearer eyJhbGciOiJFUzI1NiJ9.eyJzdWIiOiJ…
    Content-Type: application/json

    {
      "expectedVersion": 2,
      "purpose": "https://purposes.example/product-recommendation",
      "content": {
        "profile": "https://hcp.example/spec/profiles/general-context/2.0",
        "value": "I require high arch support and wide toe box in footwear.",
        "language": "en"
      },
      "reason": "Correction by the Context Subject during conversation"
    }

The body MAY also carry the optional fields in 5.2.4. Response (201): the revised entry, with `record.version` incremented by 1, as a disclosure for a Context Client. The completion-only alternative ([5.6](#56-completion-and-response-disclosure), [9.6](#96-idempotency)) uses status 200. The entry's `id` is unchanged by a revision. Where `expectedVersion` is not the current version, the response is version conflict ([9.7](#97-errors)), except that an authorized idempotent retry follows 9.6 without executing the revision again.

### 9.4.5 Withdraw and Hard Delete

`POST /v2/entries/{entryId}/withdrawal` withdraws an entry ([5.2.5](#525-withdraw)). Hard deletion remains `DELETE /v2/entries/{entryId}?hardDelete=true` ([5.4.2](#542-hard-deletion)), which only a Management Client may call ([6.1.9](#619-governance-operations)).

The soft-withdrawal POST MUST carry a JSON body with `purpose` and `reason` ([5.2.5](#525-withdraw)), using `Content-Type: application/json`. The hard-delete governance request gains neither field from this mapping.

Withdrawal can instead return the completion-only result ([5.6](#56-completion-and-response-disclosure)), with status 200. Hard deletion retains its own result and erasure requirements; it does not gain that alternative from sharing a result schema.

The result names the entry as the caller named it ([5.2.5](#525-withdraw)): a Context Client names it by its `ref` and receives the `ref` back, never the `id`. A Management Client withdraws an entry by its `id`:

**Request: Management Client → HCP Provider (HTTP)**

    POST /v2/entries/urn:uuid:7d1e4b2a-0c9f-4a61-8e3d-5b6a7c8d9e0f/withdrawal HTTP/1.1
    HCP-Version: 2.0-draft-4
    Host: provider.example
    Authorization: Bearer eyJhbGciOiJFUzI1NiJ9.eyJzdWIiOiJ…
    Content-Type: application/json

    {
      "purpose": "https://purposes.example/trip-planning",
      "reason": "Remove this preference."
    }

Response (200):

**Response: HCP Provider → Management Client (HTTP)**

    HTTP/1.1 200 OK
    Content-Type: application/ld+json
    HCP-Version: 2.0-draft-4

    {
      "entryId": "urn:uuid:7d1e4b2a-0c9f-4a61-8e3d-5b6a7c8d9e0f",
      "status": "deleted",
      "hardDeleted": false,
      "timestamp": "2026-10-27T15:40:00Z"
    }

Hard deletion of the same entry, later:

**Request: Management Client → HCP Provider (HTTP)**

    DELETE /v2/entries/urn:uuid:7d1e4b2a-0c9f-4a61-8e3d-5b6a7c8d9e0f?hardDelete=true HTTP/1.1
    HCP-Version: 2.0-draft-4
    Host: provider.example
    Authorization: Bearer eyJhbGciOiJFUzI1NiJ9.eyJzdWIiOiJ…

**Response: HCP Provider → Management Client (HTTP)**

    HTTP/1.1 200 OK
    Content-Type: application/ld+json
    HCP-Version: 2.0-draft-4

    {
      "entryId": "urn:uuid:7d1e4b2a-0c9f-4a61-8e3d-5b6a7c8d9e0f",
      "hardDeleted": true,
      "timestamp": "2026-11-02T09:12:00Z"
    }

### 9.4.6 Grants

`GET /v2/grants` returns grant objects ([6.1.5](#615-grant-representation)). Access is scoped by caller:

- Called by a Management Client acting for the Authorizing Principal, it returns all grants, as a `grants` array. An optional `status` query parameter filters by status; the default is `active`. The response MAY be paginated per 9.5.
- Called with a Context Client's bearer token, it returns only the grant under which that token was issued, as the result of 5.2.6: `grant` and `directives`.

`DELETE /v2/grants/{grantId}` revokes a grant ([6.2](#62-revocation)). Called by a Management Client, it revokes any grant for the instance. Called with a Context Client's bearer token, it relinquishes the grant under which that token was issued ([5.2.7](#527-relinquish-own-grant)); naming any other grant fails with not authorized. Response (204), with no body, in either case. Revoking a grant that is already revoked or has expired also responds 204 and changes nothing; a grant that does not exist, or that the caller cannot reach, responds 403 with the not-authorized problem type ([6.2.1](#621-revocation-by-the-authorizing-principal)).

### 9.4.7 Audit Log

`GET /v2/audit` returns the audit log ([8.3](#83-access-to-the-audit-log)). It MUST support cursor-based pagination ([9.5](#95-pagination)). Each filter is an optional query parameter taking one value; together they select events that match every filter given:

| Parameter | Matches |
|-----------|------------------------------------------------------------------|
| `client` | An HCP Client identifier: events the client initiated, and events under a grant issued to it |
| `category` | Events any of whose `categories` is the one named |
| `eventType` | Events of that type ([8.1](#81-required-log-events)) |
| `from`, `to` | Date-times, both inclusive, compared with each event's `timestamp` as the provider reports it, even where it stores a finer time. A bound taken from a reported timestamp therefore finds that event. |

Response (200): `events`, the events, oldest first in the order they were appended, each in the form the caller may read ([8.2](#82-log-entry-structure), [17.7](#177-audit-access)), and `nextCursor` ([9.5](#95-pagination)).

### 9.4.8 Export

`GET /v2/export` returns an export ([5.4.1](#541-export)). The export options map to query parameters:

| Parameter | Required | Values | Export option ([5.4.1](#541-export)) |
|-----------|----------|----------------------------------|----------------------------------|
| `include` | Optional | Comma-separated: `audit`, `versions` | Including the audit log; including versions |
| `exclude` | Optional | Comma-separated: `deleted` | Excluding deleted entries |

The `context.exported` event records the parameters used in detail.

If the requested export cannot faithfully represent an otherwise-included entry or version under 4.3 and 5.4.1, return HTTP 500 with an `application/problem+json` response ([9.7](#97-errors)), `type: "about:blank"`, and no export document. Conversion-specific detail requires current management authority and scope. This is a server failure, not a malformed client request, and introduces no new Core error or retry entitlement. It appends no successful `context.exported` event ([5.4.1](#541-export)).

**Response: HCP Provider → currently authorized Management Client (export cannot preserve restrictions)**

    HTTP/1.1 500 Internal Server Error
    Content-Type: application/problem+json
    HCP-Version: 2.0-draft-4

    {
      "type": "about:blank",
      "title": "Internal Server Error",
      "status": 500,
      "detail": "The requested export cannot preserve retained restrictions."
    }

### 9.4.9 Confirm or Reject

`POST /v2/entries/{entryId}/confirmation`, where `disposition` is `confirmed` or `rejected`:

**Request: Management Client → HCP Provider (HTTP)**

    POST /v2/entries/urn:uuid:7d1e4b2a-0c9f-4a61-8e3d-5b6a7c8d9e0f/confirmation HTTP/1.1
    HCP-Version: 2.0-draft-4
    Host: provider.example
    Authorization: Bearer eyJhbGciOiJFUzI1NiJ9.eyJzdWIiOiJ…
    Content-Type: application/json

    { "disposition": "confirmed", "expectedVersion": 2 }

The HCP Provider appends the confirmation record to the entry's current version ([3.8](#38-confirmation)) and applies the status transitions in 4.7.3. Response (200): the entry.

A Management Client keeps both entries in a conflict ([4.7.3](#473-resolution)) with `POST /v2/conflicts/keep-both`, naming the two entries, in either order, each with the version the person was shown:

**Request: Management Client → HCP Provider (HTTP)**

    POST /v2/conflicts/keep-both HTTP/1.1
    HCP-Version: 2.0-draft-4
    Host: provider.example
    Authorization: Bearer eyJhbGciOiJFUzI1NiJ9.eyJzdWIiOiJ…
    Content-Type: application/json

    { "entries": [
        { "entryId": "urn:uuid:7d1e4b2a-0c9f-4a61-8e3d-5b6a7c8d9e0f", "expectedVersion": 2 },
        { "entryId": "urn:uuid:2b8c6d4e-1f3a-4c5b-9d7e-8f0a1b2c3d4e", "expectedVersion": 1 } ] }

Response (204), with no body.

A Management Client declines a proposal ([4.7.4](#474-proposals)) with `POST /v2/conflicts/proposal-decline`, naming the two entries, in either order, and the proposal the person was shown, by its `eventId`:

**Request: Management Client → HCP Provider (HTTP)**

    POST /v2/conflicts/proposal-decline HTTP/1.1
    HCP-Version: 2.0-draft-4
    Host: provider.example
    Authorization: Bearer eyJhbGciOiJFUzI1NiJ9.eyJzdWIiOiJ…
    Content-Type: application/json

    { "entries": [
        "urn:uuid:7d1e4b2a-0c9f-4a61-8e3d-5b6a7c8d9e0f",
        "urn:uuid:2b8c6d4e-1f3a-4c5b-9d7e-8f0a1b2c3d4e" ],
      "proposalEventId": "urn:uuid:c4d5e6f7-a8b9-4c0d-9e1f-2a3b4c5d6e7f" }

Response (204), with no body.

### 9.4.10 Change Categories and Principal Policy Access

`PUT /v2/entries/{entryId}/categories`:

**Request: Management Client → HCP Provider (HTTP)**

    PUT /v2/entries/urn:uuid:7d1e4b2a-0c9f-4a61-8e3d-5b6a7c8d9e0f/categories HTTP/1.1
    HCP-Version: 2.0-draft-4
    Host: provider.example
    Authorization: Bearer eyJhbGciOiJFUzI1NiJ9.eyJzdWIiOiJ…
    Content-Type: application/json

    { "categories": ["work_context", "health_context"], "expectedVersion": 2 }

Response (200): the entry, with its new categories. The change is recorded as in 4.2.1.

`GET /v2/entries/{entryId}/purposes` reads the principal rule, with optional `version` query parameter. `PUT` updates it under 5.4.4. Both use management authority and stable entry IDs, never a Context Client's policy grant.

**Request: Management Client → HCP Provider (HTTP)**

    PUT /v2/entries/urn:uuid:7d1e4b2a-0c9f-4a61-8e3d-5b6a7c8d9e0f/purposes HTTP/1.1
    HCP-Version: 2.0-draft-4
    Host: provider.example
    Authorization: Bearer eyJhbGciOiJFUzI1NiJ9.eyJzdWIiOiJ…
    Content-Type: application/json

    { "version": 2, "rule": "principal", "expectedVersion": 3,
      "expectedRuleToken": "opaque-principal-token",
      "permittedPurposes": ["https://purposes.example/care"] }

Both operations return HTTP 200 with the principal rule view in 5.4.4. Null removes only that selected version's rule. The old body lacking target version, rule and token MUST be rejected. Conflicts return no current state.

### 9.4.11 Import

`POST /v2/import`. The request body carries the fields in 5.4.3. In this example the Context Subject brings the entry shown in 11.4 from `provider.example` to `provider-b.example`, which names them differently. A dry run first reports the subject identifiers in the export, so that the Context Subject can associate them before the import itself:

**Request: Management Client → HCP Provider (HTTP)**

    POST /v2/import HTTP/1.1
    HCP-Version: 2.0-draft-4
    Host: provider-b.example
    Authorization: Bearer eyJhbGciOiJFUzI1NiJ9.eyJzdWIiOiJ…
    Content-Type: application/json

    {
      "export": {
        "@context": [
          "https://hcp.example/contexts/v2"
        ],
        "type": "ContextExport",
        "schema": "https://hcp.example/spec/export/2.0",
        "subject": {
          "id": "did:example:subject-a3f9"
        },
        "exportedBy": "https://provider.example",
        "exportedAt": "2026-12-01T09:00:00Z",
        "options": {
          "excludeDeleted": false,
          "includeVersions": false,
          "includeAudit": false
        },
        "entries": [
          {
            "@context": [
              "https://hcp.example/contexts/v2"
            ],
            "schema": "https://hcp.example/spec/entry/2.0-draft-4",
            "id": "urn:uuid:7f3a1b2c-4d5e-6f7a-8b9c-0d1e2f3a4b5c",
            "type": [
              "ContextEntry"
            ],
            "subject": {
              "id": "did:example:subject-a3f9",
              "relationship": null
            },
            "content": {
              "profile": "https://hcp.example/spec/profiles/general-context/2.0",
              "value": "I require high arch support in footwear due to a diagnosed condition.",
              "language": "en"
            },
            "assertion": {
              "declarationType": "person-declared",
              "confidence": null,
              "validUntil": null
            },
            "classification": {
              "categories": [
                "health_context"
              ],
              "dimension": "footwear_support"
            },
            "evidence": [],
            "usePolicy": {
              "rules": {}
            },
            "record": {
              "status": "active",
              "version": 1,
              "provenance": {
                "assertedBy": {
                  "id": "did:example:subject-a3f9",
                  "assurance": "unverified"
                },
                "assertedAt": "2026-06-15T10:30:00Z",
                "source": "conversation-id:abc123",
                "submittedByClient": {
                  "id": "https://assistant.example/clients/hcp",
                  "name": "Example Assistant",
                  "operator": {
                    "id": "https://assistant.example",
                    "name": "Example Assistant Co."
                  }
                },
                "authorizedUnder": "urn:uuid:5b1d9e3a-2c47-4f80-9a61-0e8c7d2b4f13",
                "recordedByProvider": "https://provider.example",
                "recordedAt": "2026-06-15T10:30:02Z",
                "confirmations": [
                  {
                    "disposition": "confirmed",
                    "confirmedBy": {
                      "id": "did:example:subject-a3f9"
                    },
                    "confirmedAt": "2026-06-16T08:12:40Z"
                  }
                ]
              },
              "relationships": []
            }
          }
        ],
        "rules": [],
        "directives": [],
        "delegations": []
      },
      "dryRun": true
    }

Response (200): one outcome per entry, or, only for a successfully committed non-dry-run import, the completion-only result ([5.6](#56-completion-and-response-disclosure)). A dry run never returns completion-only success. The request context distinguishes these cases even where the published result schema admits both shapes.

**Response: HCP Provider → Management Client (HTTP)**

    HTTP/1.1 200 OK
    HCP-Version: 2.0-draft-4
    Content-Type: application/ld+json

    {
      "outcomes": [
        {
          "id": "urn:uuid:7f3a1b2c-4d5e-6f7a-8b9c-0d1e2f3a4b5c",
          "outcome": "imported"
        }
      ],
      "subjects": [
        "did:example:subject-a3f9"
      ],
      "dryRun": true
    }

The import itself repeats the request with `dryRun` false and `"subjects": ["did:example:subject-a3f9"]`. The entry keeps its `subject.id` and its provenance as exported. Its confirmation, recorded by `provider.example`, gives it no standing at `provider-b.example` until the Context Subject confirms it there ([4.7.1](#471-standing)).

### 9.4.12 Disclosure Summary

`GET /v2/disclosures`, with the optional query parameters `client`, `category`, `from`, and `to`, each taking one value. `from` and `to` are both inclusive, compared with the time of each disclosure as the audit log reports it ([9.4.7](#947-audit-log)). Response (200): a `clients` array, one member per HCP Client, each carrying the members in 8.6. It MAY be paginated per 9.5.

### 9.4.13 Delegations

An implementation conforming to the Delegated Authorization Profile ([17](#17-delegated-authorization-profile)) exposes:

- `GET /v2/delegations`. Response (200): a `delegations` array of delegation objects ([17.2](#172-delegations)). Without `status`, it holds only delegations that have not ended. With `status=ended`, it holds ended ones as well; no other value is defined. A Management Client acting for the Context Subject receives every delegation for them; one acting for a delegate receives the delegations naming that delegate, and the sub-delegations that delegate appointed ([17.10](#1710-sub-delegation)).
- `DELETE /v2/delegations/{delegationId}` ends the delegation ([17.6](#176-ending-a-delegation)), and records the reason that fits the caller, as the table below shows. Response (204). Ending a delegation that has already ended also responds 204, and appends no second `delegation.ended` event. Any other caller receives not authorized.

| Management Client acting for | May end | Reason recorded |
|---|---|---|
| The delegate the delegation names | That delegation | `relinquished` |
| The Context Subject | A delegation whose basis is `appointed`, and a sub-delegation whose parent's basis is `appointed` ([17.5](#175-the-context-subjects-override), [17.10](#1710-sub-delegation)) | `ended-by-subject` |
| The delegate who appointed a sub-delegate | That sub-delegation ([17.10](#1710-sub-delegation)) | `ended-by-delegate` |

A delegation is established by the Authorization Service, not through this binding ([17.2](#172-delegations)).

### 9.4.14 Standing Rules

- `GET /v2/rules`. Response (200): a `rules` array of standing rules ([6.3](#63-standing-rules)).
- `POST /v2/rules`, with `operators`, `requires`, or both, and optionally `categories`. Response (201): the rule, with its `ruleId` and `createdAt`. The HCP Provider sets `effect` to `deny`.
- `DELETE /v2/rules/{ruleId}`. Response (204).

Each is called by a Management Client acting for the Context Subject, or, under the Delegated Authorization Profile, for a delegate within the delegation's scope ([6.3](#63-standing-rules)). A delegate's `DELETE` succeeds only for a rule they set. Any other caller receives not authorized.

### 9.4.15 Directives

Directives are set and removed as standing rules are, at their own endpoint:

- `GET /v2/directives`. Response (200): a `directives` array ([6.4](#64-directives)).
- `POST /v2/directives`, with `action`, `effect`, `text`, and optionally `categories` and `operators`. Response (201): the directive, with its `directiveId` and `createdAt`.
- `DELETE /v2/directives/{directiveId}`. Response (204).

The callers allowed are those for standing rules ([9.4.14](#9414-standing-rules)).

### 9.4.16 Onward Sharing

`POST /v2/shares`, with a Context Client's token for the grant under which it shared, reports one share ([5.2.8](#528-report-onward-sharing)). Here the client told an outfitter the person's shoe size, from a `general_preferences` entry. It identified the outfitter from a commerce profile the outfitter serves from its own domain:

**Request: Context Client → HCP Provider (HTTP)**

    POST /v2/shares HTTP/1.1
    HCP-Version: 2.0-draft-4
    Host: provider.example
    Authorization: Bearer eyJhbGciOiJFUzI1NiJ9.eyJzdWIiOiJ…
    Content-Type: application/json

    {
      "recipient": {
        "domain": "outfitters.example",
        "name": "Example Outfitters",
        "identifiedBy": "statement",
        "statement": "https://outfitters.example/.well-known/ucp"
      },
      "refs": ["r_Q4mx7Lp2Wd9s"],
      "purpose": "https://purposes.example/product-recommendation",
      "sharedAt": "2026-10-27T13:10:00Z"
    }

Response (204), with no body:

**Response: HCP Provider → Context Client (HTTP)**

    HTTP/1.1 204 No Content
    HCP-Version: 2.0-draft-4

A share the grant did not allow responds 403 with the not-authorized problem type ([9.7](#97-errors)); it is recorded all the same.

After the grant is revoked or expires, or the access token itself expires, the token is still accepted at this endpoint, and at no other, until the latest `useUntil` among the copies disclosed under the grant ([5.2.8](#528-report-onward-sharing)). A report identical to one already recorded receives the original response and appends no event.

### 9.4.17 Issuer Policy Access

`GET /v2/entries/{entryId}/use-policy/issuer` carries `purpose` and optional `version` as query parameters. `{entryId}` MUST be a ref under the acting grant, even for a client that also has management authority. `PUT` carries the fields below. These are context operations, not governance.

**Request: issuer's Context Client → HCP Provider (HTTP)**

    PUT /v2/entries/r_care/use-policy/issuer HTTP/1.1
    HCP-Version: 2.0-draft-4
    Host: provider.example
    Authorization: Bearer eyJhbGciOiJFUzI1NiJ9.eyJzdWIiOiJ…
    Content-Type: application/json

    { "purpose": "https://purposes.example/record-administration",
      "version": 2, "rule": "issuer", "expectedVersion": 3,
      "expectedRuleToken": "opaque-issuer-token",
      "permittedPurposes": ["https://purposes.example/care"] }

Read/update returns HTTP 200 with only the authorized own-rule view ([5.2.9](#529-issuer-policy-access)). An update whose durable commit is known but whose ordinary result cannot be released returns HTTP 200 with the fixed completion object ([5.6](#56-completion-and-response-disclosure)), without `Location`, `ETag` or other resource headers. An unauthorized read has no completion entitlement. Guards are checked after authorization; denial and version-conflict reveal no current policy/version. No `Idempotency-Key` support is added for these operations.

## 9.5 Pagination

`GET /v2/audit` MUST support cursor-based pagination:

| Parameter | Location | Description |
|-----------|-----------------|------------------------------------------------|
| `cursor` | Query, optional | Opaque continuation token from a prior response |
| `limit` | Query, optional | Maximum events in this page |

Responses carry a `nextCursor` member holding an opaque token, or null when the result set is exhausted. Cursors MUST be opaque to clients, MUST NOT encode credentials or entry content, and MUST remain valid for at least 300 seconds.

The following hold for the audit log and for every other list a provider paginates ([9.4.6](#946-grants), [9.4.12](#9412-disclosure-summary)):

- **What a traversal returns.** A traversal is the sequence of pages that starts with a request carrying no `cursor`. For the audit log, it returns every event that matched its filters when its first page was served, exactly once, oldest first in the order events were appended ([9.4.7](#947-audit-log)); an event appended later may appear, at most once. For any other list, each item appears at most once, every item that matched the filters throughout the traversal appears, and the order is one the provider keeps for the whole traversal.
- **The last page.** `nextCursor` is null, or absent ([4.1.1](#411-processing-requirements)), only when no item is left.
- **A cursor belongs to its traversal.** A cursor is bound to the caller to which it was issued and to the filter parameters of the request that started the traversal; only `limit` may change. A cursor presented by any other caller MUST fail with not authorized ([5.5](#55-errors)). A cursor presented with different filters MUST fail with invalid request.
- **Access is checked on every page.** Each page applies the caller's access as it stands when that page is served ([8.3](#83-access-to-the-audit-log), [17.7](#177-audit-access)). A cursor carries no access of its own. Where a delegation has ended since the previous page, the next page is the former delegate's view; where the caller has no access left, the request fails with not authorized.
- **Failure is never a last page.** An expired, malformed or unknown cursor MUST fail with invalid request. A provider MUST NOT answer it with an empty page whose `nextCursor` is null.

A bare sequence number or offset does not satisfy the opacity requirement. A pilot implementer asked whether a plain incrementing integer may serve as a cursor (Turn.io); it may not, because a monotonic cursor discloses the total number of audit events to any client that receives one, which is itself information about the volume of a person's activity. An opaque cursor may be an encrypted or signed offset, or a server-side handle; what it MUST NOT be is a value from which a client can read the size or position of the underlying set.

`POST /v2/entries/query` is not paginated ([7.2](#72-quantity-bound)).

## 9.6 Idempotency

`POST /v2/entries` and `POST /v2/entries/{entryId}/revisions` MUST accept an `Idempotency-Key` request header, and clients SHOULD send one. `POST /v2/entries/{entryId}/withdrawal` SHOULD accept it; clients MUST NOT automatically retry withdrawal unless support is known, for example from the provider's documented integration contract. No new discovery member is required. Hard deletion at `DELETE /v2/entries/{entryId}?hardDelete=true` retains its existing SHOULD support and separate erasure obligations. This section adds no key to import or MCP tool arguments, and does not authorize automatic retries of unkeyed operations.

**Identity.** The key namespace is the provider's instance for the Context Subject, the authenticated HCP Client, and its context or management capacity. Bind a committed key to its operation, exact target, identical UTF-8 body octets and original execution authority. For a context write, that authority is the original grant and named purpose for either client role; a Management Client's result also retains its original management disclosure authority. Governance operations retain their separate management-authorization binding and gain no context-grant or purpose requirement. Whitespace and member ordering differences count as differences; raw bodies need not be retained to compare them. Another grant MUST NOT make the same consumed key fresh or expose its match, conflict or result. Refreshing a token under unchanged authority preserves the namespace; re-registration that changes the authenticated client identity does not recover the old operation.

**Effects and durability.** A protected keyed write MUST cause at most one mutation and one set of required operation events, including through concurrent requests, lost replies and restart. Duplicate protection MUST last at least 24 hours from successful commit. Recovery MUST preserve the operation, its required durable audit and its key/result binding so a committed write cannot execute again. This specifies observable recovery, not a database layout or transaction spanning every store. Providers MAY retain protection longer. Confirmed no-effect failures do not consume a fresh key; denial of a retry does not clear a key consumed earlier. While an operation may have committed, it MUST NOT be executed again.

**Original result.** At commit, establish a role-correct result candidate: the ordinary representation where authorized, otherwise the fixed completion-only result ([5.6](#56-completion-and-response-disclosure)). The provider MAY store a response or enough information to reproduce it. The original result means its associated success status and JSON member values, including time-varying values as selected at commit, not serialization bytes or transport headers. It MUST NOT be replaced with current entry data, reprojected content, refreshed standing or a renewed copy deadline. Resource-specific headers still require current release authority.

The candidate is distinct from the reply actually sent. For example, token expiry after commit can make the original reply completion-only; refreshed evidence for the same unchanged grant can recover a still-eligible ordinary candidate. A write-only completion candidate cannot become a content or reference result after widening. An ordinary Context Client create/revise candidate carries `ref` and `version`, never the stored `id` and `record.version` ([7.4](#74-disclosures-to-context-clients)). An ordinary withdrawal acknowledgement retains the original request's `ref` or `entryId`; completion carries neither.

**Current authority.** Every retry requires current authentication and current authority for both the presented operation and the historical operation/result under the same original authorization. These checks MUST precede any key-dependent reply, including completion, conflict or temporary uncertainty. Do not rerun optimistic-version or other execution preconditions consumed by the original successful operation. Invalid evidence yields unauthenticated. Insufficient authority, a replacement grant or an ineligible historical result yields opaque not authorized, except for the exact copy-expiry case below; do not disclose prior existence or outcome. Only an otherwise-authorized mismatch against an eligible historical result yields `idempotency-conflict`.

Current active lifecycle, the selected/latest purpose eligibility in 4.2.6 and current/selected validity restrictions, and the original `useUntil` govern content-bearing Context Client results. Their disclosure is evaluated for the original request's named purpose ([5.6](#56-completion-and-response-disclosure)), never a substitute purpose. The transition to `deleted` caused by a successful withdrawal is a consumed execution condition: it MUST NOT by itself make an exact retry of that withdrawal ineligible. The retry returns its original eligible candidate under the remaining current grant, purpose and target restrictions and invalidation rules. This is a historical acknowledgement, not entry-content disclosure or permission to recover erased data after hard deletion. A retained completion candidate requires current authority for its original operation, target and named purpose under the original grant ([6.1.5.2](#6152-purposes)), but no read reach or membership in the entry's permitted-purpose lists. The presented operation also requires its named purpose to be authorized; changing that field changes the request and does not recover or refresh a historical result. Management results retain their management scope and do not acquire a Context Client copy deadline.

**Exact retry result.** Within the protected interval, an exact authorized retry MUST return the eligible original candidate and its original success status without a second mutation or operation event. There is one copy-expiry exception: if the operation and required audit are known committed and the original content copy's `useUntil` is the sole failed eligibility condition, the exact retry MUST instead return the fixed completion object ([5.6](#56-completion-and-response-disclosure)) with HTTP 200 and no resource-specific headers. All other authority, lifecycle, selected-version and validity conditions still apply. An assertion or credential that has itself expired is not copy-only expiry. No content, identifier, fresh copy or extended deadline accompanies this result.

A mismatch in operation, target or body cannot use the expiry exception. If its historical result is ineligible, including through copy expiry, it receives opaque denial before any conflict detail. Other ineligibility or permission invalidation also denies an exact retry; it cannot be converted to completion. The exception discloses only the historical commit and does not continue the original request's entitlement.

**Permission changes.** An effective permission change MUST permanently invalidate each prepared or retained candidate whose authorization it actually affects, including across narrowing then restoration. For retained HTTP candidates, a provider MAY conservatively invalidate all earlier candidates under a grant when that grant's permissions, or a governing policy applicable to it, genuinely change. Precise invalidation is also permitted; actually affected results MUST be invalidated in either case. Cached response payloads of every invalidated candidate MUST be discarded. Unrelated grants, clients and independent management authority retain their eligible results. Shared policy may affect several grants, but each must be within its scope. Token refresh without changed authority and semantically unchanged policy saves are not invalidation triggers.

Invalidation MUST survive restart and take effect no later than acknowledgement of the permission change. Invalidated candidates MUST NOT revive or qualify for the copy-expiry exception. Ordinary original-result release and revealing retry replies MUST be ordered against effective authority changes at the release decision; no stale prepared reply may escape after its invalidation. At that decision, a revealing retry reply MUST also satisfy all applicable eligibility conditions, including deadlines, subject only to the exact copy-expiry exception above. This requires neither a specific serialization callback nor waiting for delivery or remote receipt. Original-channel completion retains its limited entitlement ([5.6](#56-completion-and-response-disclosure)).

**Retained information.** Providers MAY discard replay-only Context Client content at its original `useUntil`, but MUST preserve duplicate protection and enough permitted historical context to establish the remaining retry conditions throughout the protected interval, including after restart. Eligible results MUST remain recoverable except for the invalidation permitted above; arbitrary early eviction is not an authorization change. This does not erase authoritative entry/history records or recipients' copies. Hard deletion ([5.4.2](#542-hard-deletion)) removes every retained result that discloses the erased entry; these rules permit no retention of erased content and no resurrection through a protected old key. For the rest of the protected interval, the provider keeps for each protected write that targeted the entry only a binding that holds no content: the operation, target, key and commit. The key stays consumed. An exact retry fails with not authorized and causes no second mutation; a request under the key that differs fails the same way, with no conflict detail.

**Temporary uncertainty.** After the applicable authority checks, if execution is outstanding or its outcome is temporarily indeterminate during recovery, the provider MAY wait for a bounded period. If still unresolved when replying, it MUST return the HTTP-only `idempotency-unresolved` problem with status 503 and `Retry-After`, even if the presented operation, target or body differs. A mismatch is revealed only after the historical outcome and its eligibility are established. It MUST NOT execute the operation again while uncertain. Known ineligibility requires denial, not this temporary response. An unrecoverable committed-key state is a failed recovery guarantee, not permission to start fresh.

**Response: HCP Provider → HCP Client (authorized keyed operation temporarily unresolved)**

    HTTP/1.1 503 Service Unavailable
    Content-Type: application/problem+json
    HCP-Version: 2.0-draft-4
    Retry-After: 1

    {
      "type": "https://hcp.example/problems/idempotency-unresolved",
      "title": "Idempotency outcome unresolved",
      "status": 503,
      "detail": "Retry the same request and key after the indicated delay."
    }

This is not a Core/MCP error or a new meaning for `subject-unavailable`; 409 `idempotency-conflict` remains a proven mismatch.

**Client recovery.** Preserve the method, target, key and exact bytes before first dispatch. With known idempotency support, clients MAY make bounded same-request/key retries under the original authority, respecting `Retry-After` or otherwise backing off. Stop comfortably within the supported interval, measured conservatively from first dispatch with delivery time allowed. A new key, replacement grant, changed client identity or expired protection window is not automatic recovery. Corrected input may reuse an unconsumed key only when no attempt under it committed or remains unresolved.

Completion confirms success and the caller can stop; it does not explain why content was omitted or establish that no eligible reference can be recovered. A supported, authorized same-key attempt to recover that result may therefore still be useful. A denial says nothing about an unknown earlier outcome and does not undo known success. A proxy 5xx, timeout or dropped reply supplies no new confirmed outcome; it does not prove provider-side pending execution or rollback. An error whose operation contract explicitly guarantees no mutation, such as version conflict ([5.2.4](#524-revise)), establishes no mutation by the attempt it describes. A generic error status or problem shape supplies no such guarantee. To determine what happened to an earlier attempt whose reply was lost, apply the keyed-recovery rules; a rejection must not clear an already-consumed or unresolved key. Never automatically resend an unsupported or unkeyed write merely because its reply was lost.

| Retry case within the protected interval | Required outcome |
|-----------------------------------------|------------------|
| Exact request, unchanged authority, eligible candidate | Original status and JSON values; one mutation and one set of operation events |
| Exact authorized retry of a successful withdrawal, with remaining conditions satisfied | Original candidate; the original withdrawal's own `deleted` state is not a new failure |
| Authorized same-key request while execution or recovery remains unresolved, including a differing request | Bounded wait or 503 `idempotency-unresolved` with `Retry-After`; no second execution or premature 409 |
| Fresh token for the same unchanged grant; ordinary candidate still eligible after an original minimal or lost reply | Original eligible candidate and original deadline |
| Exact request; only the original content copy expired | Fixed HTTP 200 completion; no content, ref or resource headers |
| Changed body/operation/target; historical candidate still eligible and both contexts authorized | 409 mismatch; no effect |
| Changed body/operation/target; historical content copy expired | Opaque denial, not 409 or completion |
| Invalid evidence, replacement grant, invalidated result or other ineligibility | Authentication/authorization denial; no result-existence detail or new effect |
| Narrowing then restoration, or restart after precise or permitted conservative invalidation | Candidate stays invalid; committed key remains consumed |
| The target entry hard-deleted before the retry, exact or differing request | Not authorized; no second mutation, no content; the key remains consumed ([5.4.2](#542-hard-deletion)) |

A revision needs a key as much as a create: without one, a repeat may fail its consumed expected-version check without identifying the original success. An unsupported or unkeyed repeated withdrawal can append another event even though the entry stays deleted. These cases do not justify new keys for uncertain operations.

## 9.7 Errors

All error responses MUST use `application/problem+json` per RFC 9457, carrying at minimum `type`, `title`, `status`, and `detail`. Implementations MAY add extension members.

Each Core error ([5.5](#55-errors)) maps to one status. The binding-only `idempotency-unresolved` condition has no Core or MCP code. Problem types below are relative to https://hcp.example/problems/:

| Core error ([5.5](#55-errors)) or HTTP-only condition | Status | Problem type |
|-----------------------|--------|------------------------|
| invalid request | 422 | `malformed-request` |
| unauthenticated | 401 | `invalid-token` |
| not authorized | 403 | `scope-denied` |
| conflict | 409 | `idempotency-conflict` |
| version conflict | 409 | `version-conflict` |
| credential invalid | 422 | `credential-invalid` |
| subject unavailable | 503 | `subject-unavailable` |
| temporarily unresolved keyed operation (HTTP only, [9.6](#96-idempotency)) | 503 | `idempotency-unresolved` |
| rate limited | 429 | `rate-limited` |
| unsupported version | 400 | `unsupported-version` |

The generic export failure in 9.4.8 uses HTTP 500 and `about:blank`; it is not a new named Core or binding-specific problem type.

A `scope-denied` response MUST NOT disclose whether the requested entry exists ([5.2.2](#522-get-entry)).

## 9.8 Rate Limiting

A 429 response MUST include a `Retry-After` header. Implementations SHOULD publish their rate limit policy in the discovery document ([19](#19-discovery-document)).

Rate limiting MUST NOT be applied to `DELETE /v2/grants/{grantId}` ([6.2.1](#621-revocation-by-the-authorizing-principal)).

## 9.9 Revocation Notification Delivery

Where an HCP Client has registered a notification endpoint, the notification required by 6.2.2 is a Security Event Token (SET, RFC 8417), delivered to that endpoint by push delivery (RFC 8935).

**The token.** The provider delivers the SET to the client's notification endpoint:

**Notification: HCP Provider → HCP Client (HTTP push, RFC 8935)**

    POST /hcp/events HTTP/1.1
    Host: client.example
    Content-Type: application/secevent+jwt

    eyJhbGciOiJFUzI1NiIsImtpZCI6InByb3ZpZGVyLTIwMjYifQ.eyJpc3MiOi…

Its payload, decoded:

**Notification payload, decoded: HCP Provider → HCP Client**

    {
      "iss": "https://provider.example",
      "aud": "https://client.example",
      "jti": "urn:uuid:c4d5e6f7-a8b9-4c0d-9e1f-2a3b4c5d6e7f",
      "iat": 1793106300,
      "events": {
        "https://hcp.example/spec/events/grant-revoked": {
          "grantId": "urn:uuid:1a2b3c4d-5e6f-4a7b-8c9d-0e1f2a3b4c5d",
          "revokedAt": "2026-10-27T13:05:00Z",
          "reason": "revoked"
        }
      }
    }

- `iss` is the HCP Provider, `aud` the HCP Client being notified, and `iat` the time this token was signed. `revokedAt` is when the revocation took effect. Freshness is judged on `iat` alone, so a notification delivered late is not stale when it arrives.
- `jti` identifies the notification. It is identical on every delivery attempt, and receiving clients use it to deduplicate: a notification whose `jti` they have already processed is acknowledged with 202 and not processed again. A receiving client SHOULD keep each `jti` it has processed for at least 25 hours. A notification processed twice does no harm.
- The event type is `https://hcp.example/spec/events/grant-revoked`. It names the grant revoked and when.
- `reason` is optional: `revoked`, or `delegation-ended` where the grant ended because its delegation ended ([17.6](#176-ending-a-delegation)). Absent means `revoked`. For `delegation-ended`, `revokedAt` is the time the delegation ended. The delegation's own reason ([17.6](#176-ending-a-delegation)) is not sent.

**Signing.** The SET MUST be signed with JWS using an asymmetric algorithm, with a key published in the JSON Web Key Set at the discovery document's `jwks_uri` ([19](#19-discovery-document)). Receiving clients MUST verify the signature, and SHOULD reject a token whose `iat` differs from local time by more than 300 seconds. Because every attempt is signed afresh (below), no exception to this check is needed for a delayed delivery.

**Delivery.** Delivery is an HTTP POST of the SET, with media type `application/secevent+jwt`, as RFC 8935 specifies. The client acknowledges receipt with 202 Accepted, or rejects the token with 400 and an RFC 8935 error code.

**Retry.** Delivery MUST be retried on connection failure and on any response other than 202 or 400, with exponential backoff, for at least 5 attempts over at least 1 hour before delivery is abandoned. Each attempt MUST be a newly signed token with a fresh `iat`, carrying the same `jti` and the same event as every other attempt. A retry is the same notification signed again, not a new one: it changes when the token was signed, never what it reports, and a receiver's freshness check (above) applies to each attempt's own `iat`. A 400 response ends delivery and is recorded as abandoned, with the client's error code.

- Only attempts actually made count toward that minimum. None is counted for time during which the HCP Provider was stopped; when it resumes, delivery continues with a newly signed token.
- A provider MAY end delivery 24 hours or more after the first attempt, once the minimum has been met. Where the provider was stopped long enough to pass that time, the minimum is met first.

Auditing, abuse controls, and independence from revocation are Core requirements ([6.2.3](#623-revocation-notification), [6.2.4](#624-when-notification-fails)).
# 10. MCP Binding

## 10.1 Scope

This section maps the Core context operations ([5.2](#52-context-operations)) and errors ([5.5](#55-errors)) onto the Model Context Protocol. It is identified as https://hcp.example/spec/bindings/mcp/2.0 ([1.7](#17-conformance-identifiers)). It targets MCP version 2026-07-28 and relies on no session state: every request carries its own authorization, as that version of MCP requires.

The MCP Binding carries context operations only. It carries no governance operation ([1.6](#16-context-plane-and-governance-plane), [6.1.9](#619-governance-operations)): grant management, the audit log, export, hard deletion, confirmation, and category changes are reached through the HTTP Binding ([9](#9-http-binding)) or the person-facing capabilities required by 18.

The MCP Binding runs over either of MCP's transports:

- **stdio.** Qualifies for the First-Party package only ([18](#18-conformance-claims-and-packages)). Credentials are obtained from the environment, as MCP specifies for stdio.
- **Streamable HTTP.** Required for the Agent Interop package ([18](#18-conformance-claims-and-packages)), and open to a First-Party provider ([18.2](#182-packages)). Under the OAuth Interop Profile, MCP's authorization, in which the server is an OAuth resource server, is mapped onto that profile ([13.5](#135-mcp-authorization)).

A First-Party provider MAY serve MCP over Streamable HTTP with access tokens issued through its own channel ([12.2](#122-requirements)). Each token MUST be issued for that provider, be sent in the `Authorization` header of every request, and stay within the lifetimes of 13.4. MCP recommends its OAuth-based authorization over HTTP but does not require it. A host that relies on it to obtain a token cannot connect to such a provider, which accepts only first-party clients in any case.

## 10.2 Identifying an HCP Server

An HCP Provider exposing the MCP Binding identifies itself in its `server/discover` response, through MCP's `capabilities.extensions` field, under the extension identifier `example.hcp/hcp`. The settings object points to the HCP discovery document and repeats its conformance claims:

**Response fragment: HCP Provider → MCP host (server/discover)**

    "capabilities": {
      "tools": {},
      "extensions": {
        "example.hcp/hcp": {
          "discovery": "https://provider.example/.well-known/hcp-configuration",
          "conformsTo": [
            "https://hcp.example/spec/core/2.0",
            "https://hcp.example/spec/bindings/mcp/2.0"
          ]
        }
      }
    }

The provider SHOULD answer `server/discover` without authorization, so that a host can identify it before the person is asked to approve anything. The response discloses nothing about any person.

The extension identifier uses the placeholder namespace ([1.7](#17-conformance-identifiers)) and will change with it. A client determines the HCP protocol version from the discovery document ([19](#19-discovery-document)). Tool results do not carry it.

This replaces v1's MCP server manifest (v1 Appendix B) and the discovery document's `mcp_manifest_endpoint`, which duplicated what `server/discover` and `tools/list` already provide.

Before relying on inherited use policies or supplying use-policy inputs ([4.2.6](#426-use-policy-and-permitted-purposes)), the MCP host MUST verify that the provider's discovery document advertises `hcp_version: "2.0-draft-4"`. Tool names or family-level conformance claims alone do not prove support. If support cannot be verified, it MUST NOT send such requests under assumed amended semantics.

Content-write tools MUST reject the retired top-level `permittedPurposes` argument and retired nested purpose fields ([4.2.6](#426-use-policy-and-permitted-purposes)) as Core invalid request ([10.4](#104-errors)), even if an old cached descriptor supplied them. Removing them from a descriptor without execution-time rejection is insufficient. Caller-supplied `usePolicy` and `issuerPurposes` are also invalid for these tools. Optional `narrowPurposes` has the Core meaning on create and revise; omission inherits. Withdrawal accepts no policy-setting input. The initial MCP tools do not expose issuer-attested writes or issuer policy administration; those remain HTTP operations.

These tools accept the flattened arguments they advertise, not Core `assertion` or `classification` objects; either object supplied as a tool argument MUST be rejected as invalid request. Forbidden arguments are excluded by presence constraints without advertising them as supported properties. For these content-write tools, the following Core container names and flattened input names are reserved: `schema`, `subject`, `entryId`, `ref`, `expectedVersion`, `content`, `evidence`, `assertion`, `classification`, `record`, `purpose`, `reason`, `narrowPurposes`, `issuerPurposes`, `usePolicy`, `permittedPurposes`, `categories`, `dimension`, `declarationType`, `confidence`, `validUntil`, `assertedBy`, `assertedAt`, `sourceContext`, `basis`, `relationships`, `hardDelete`, `deprecated`. A reserved name that the particular tool does not advertise MUST produce invalid request, regardless of its value; it MUST NOT be silently ignored or interpreted as an extension. Other unadvertised arguments are ignored and have no HCP effect. A schema check does not replace execution-time enforcement.

## 10.3 Tools

| Tool | Core operation |
|---------------------------|----------------------|
| `hcp_queryContext` | Query ([5.2.1](#521-query)) |
| `hcp_getEntry` | Get entry ([5.2.2](#522-get-entry)) |
| `hcp_createEntry` | Create ([5.2.3](#523-create)) |
| `hcp_reviseEntry` | Revise ([5.2.4](#524-revise)) |
| `hcp_withdrawEntry` | Withdraw ([5.2.5](#525-withdraw)) |
| `hcp_reportSharing` | Report onward sharing ([5.2.8](#528-report-onward-sharing)) |

The tools serve a Context Client. They name an entry only by its `ref`, so software that also acts as a Management Client calls them under a Context Client's grant ([3.2.3](#323-hcp-client)), and manages the person's context through the HTTP Binding or the person-facing capabilities required by 18.

Requirements for every tool:

- Each tool's `inputSchema` and `outputSchema` reference the Core schemas for its operation ([Appendix A](#appendix-a-registries-and-published-artifacts)). A tool MAY expose a subset of the operation's fields ([1.5](#15-bindings-and-transports)), but MUST expose each field Core requires a Context Client to supply, unless the binding or the provider fixes its value, as they do for `schema` and `subject` on create.
- Results are returned in `structuredContent`, conforming to the tool's `outputSchema`. For compatibility, the serialized JSON is also returned in a text content block.
- An HCP Provider MAY limit the tools returned by `tools/list` to those the presented grant permits. MCP allows the list to vary by the authorization on the request.
- A tool call is authorized by the grant presented with it, and the HCP Provider enforces that grant independently of any decision by the MCP host ([3.11](#311-actor-invariants), invariant 10).

The schemas below are the HCP-specific part of each tool definition.

For create, revise and withdraw, completion-only success ([5.6](#56-completion-and-response-disclosure)) is an alternative to the ordinary result, not a Core error. The same exact object appears in `structuredContent` and as serialized JSON in the text block. A later tool call has no original-response entitlement, and this draft provides no MCP idempotency-key argument ([9.6](#96-idempotency)). A disconnect leaves the outcome unknown; it does not authorize automatically repeating a write tool call.

**JSON-RPC response: HCP Provider → MCP host (`tools/call` id 7; committed write, representation withheld)**

    {
      "jsonrpc": "2.0",
      "id": 7,
      "result": {
        "isError": false,
        "structuredContent": { "outcome": "committed", "representation": "not-included" },
        "content": [ { "type": "text", "text": "{\"outcome\":\"committed\",\"representation\":\"not-included\"}" } ]
      }
    }

### 10.3.1 hcp_queryContext

**Tool definition: HCP Provider → MCP host (`tools/list`)**

    {
      "name": "hcp_queryContext",
      "description": "Retrieve minimal, relevant entries from the person's HCP instance for a stated purpose.",
      "inputSchema": {
        "type": "object",
        "properties": {
          "query": { "type": "string",
            "description": "Natural language query describing the context or task." },
          "categories": { "type": "array", "items": { "type": "string" },
            "description": "Optional. Categories to search. Omitted means every category the grant can read for the purpose." },
          "purpose": { "type": "string", "format": "uri", "pattern": "^[A-Za-z][A-Za-z0-9+.-]*:[^\\s]+$",
            "description": "Purpose code: one of the purposes the person approved in the grant." },
          "purposeDescription": { "type": "string",
            "description": "Optional. Plain language statement of the task. Logged to audit trail." },
          "maxEntries": { "type": "integer", "default": 5,
            "description": "Maximum entries to return. Default: 5. At most the grant's maxEntries (7.2)." }
        },
        "required": ["query", "purpose"]
      }
    }

The result carries the fields in 5.2.1, including `categoriesSearched` and `directives` ([6.4](#64-directives)). Each entry is a disclosure ([7.4](#74-disclosures-to-context-clients)), named by its `ref`; the model receives no stable entry identifier.

### 10.3.2 hcp_getEntry

**Tool definition: HCP Provider → MCP host (`tools/list`)**

    {
      "name": "hcp_getEntry",
      "description": "Retrieve one entry from the person's HCP instance by identifier, for a stated purpose.",
      "inputSchema": {
        "type": "object",
        "properties": {
          "ref": { "type": "string", "description": "The entry's ref, as disclosed under this grant." },
          "purpose": { "type": "string", "format": "uri", "pattern": "^[A-Za-z][A-Za-z0-9+.-]*:[^\\s]+$",
            "description": "Purpose code: one of the purposes the person approved in the grant." },
          "purposeDescription": { "type": "string",
            "description": "Optional. Plain language statement of the task. Logged to audit trail." },
          "version": { "type": "integer",
            "description": "Optional. Returns the specified version rather than the current one." }
        },
        "required": ["ref", "purpose"]
      }
    }

This tool is new in v2. v1 offered single-entry retrieval over HTTP only.

### 10.3.3 hcp_createEntry

**Tool definition: HCP Provider → MCP host (`tools/list`)**

    {
      "name": "hcp_createEntry",
      "description": "Add a new entry to the person's HCP instance.",
      "inputSchema": {
        "type": "object",
        "properties": {
          "purpose": { "type": "string", "format": "uri", "pattern": "^[A-Za-z][A-Za-z0-9+.-]*:[^\\s]+$",
            "description": "Purpose of this write, approved by its covering grant; distinct from future-use restrictions." },
          "categories": { "type": "array", "items": { "type": "string" }, "minItems": 1, "uniqueItems": true,
            "description": "One or more category slugs or custom category URIs, each one the grant lets this client write." },
          "dimension": { "type": ["string", "null"],
            "description": "Optional. Dimension addressed by this entry, scoped within its categories." },
          "content": { "type": "string", "description": "Natural language statement." },
          "declarationType": { "type": "string", "enum": ["person-declared", "model-inferred"] },
          "confidence": { "type": ["string", "null"], "enum": ["high", "medium", "low", null],
            "description": "Required and non-null when declarationType is model-inferred; null or omitted otherwise." },
          "assertedBy": { "type": "string",
            "description": "The Context Asserter. Required when declarationType is model-inferred: identify the model, at a granularity that distinguishes versions." },
          "sourceContext": { "type": "string",
            "description": "Conversation or document ID from which this entry was derived." },
          "basis": { "type": "object",
            "properties": {
              "drawnFrom": { "type": "array", "items": { "type": "string" } },
              "task": { "type": "string" }, "setting": { "type": "string" }, "rationale": { "type": "string" } },
            "description": "Optional; recommended when declarationType is model-inferred. What this entry was drawn from. Must not identify anyone but the person, or carry any client, conversation or document identifier." },
          "narrowPurposes": { "type": "array", "items": { "type": "string", "format": "uri", "pattern": "^[A-Za-z][A-Za-z0-9+.-]*:[^\\s]+$" }, "uniqueItems": true,
            "description": "Optional. Intersect the new version's principal rule with these purposes; omission inherits." },
          "relationships": { "type": "array",
            "items": { "type": "object",
              "properties": {
                "type": { "type": "string", "enum": ["derivedFrom", "supersedes", "contradicts", "duplicates"] },
                "target": { "type": "string", "description": "The related entry's ref." } },
              "required": ["type", "target"] },
            "description": "Optional. Relationships this entry has to other entries." }
        },
        "not": { "anyOf": [
          { "required": ["schema"] },
          { "required": ["subject"] },
          { "required": ["entryId"] },
          { "required": ["ref"] },
          { "required": ["expectedVersion"] },
          { "required": ["evidence"] },
          { "required": ["assertion"] },
          { "required": ["classification"] },
          { "required": ["record"] },
          { "required": ["reason"] },
          { "required": ["issuerPurposes"] },
          { "required": ["usePolicy"] },
          { "required": ["permittedPurposes"] },
          { "required": ["validUntil"] },
          { "required": ["assertedAt"] },
          { "required": ["hardDelete"] },
          { "required": ["deprecated"] }
        ] },
        "required": ["categories", "content", "declarationType", "sourceContext", "purpose"],
        "allOf": [
          {
            "if": { "properties": { "declarationType": { "const": "model-inferred" } },
                    "required": ["declarationType"] },
            "then": { "required": ["confidence", "assertedBy"],
                      "properties": { "confidence": { "type": "string", "enum": ["high", "medium", "low"] } } },
            "else": { "properties": { "confidence": { "type": "null" } } }
          }
        ]
      }
    }

| Tool field | Core field ([5.2.3](#523-create)) |
|-----------------|---------------------------------------------|
| `purpose` | `purpose` ([6.1.5.2](#6152-purposes)); request metadata, not a stored entry member |
| `categories` | `classification.categories` |
| `dimension` | `classification.dimension` |
| `content` | `content.value`, with `content.profile` set to the General Context Profile ([11](#11-general-context-profile)) |
| `declarationType` | `assertion.declarationType` |
| `confidence` | `assertion.confidence` |
| `assertedBy` | `record.provenance.assertedBy.id` |
| `sourceContext` | `record.provenance.source` |
| `basis` | `assertion.basis` ([4.2.5](#425-basis)) |
| `narrowPurposes` | `narrowPurposes` ([4.2.6](#426-use-policy-and-permitted-purposes)); request input, not an assertion member |
| `relationships` | `record.relationships` ([4.2.3](#423-relationships)) |

This tool creates General Context entries only: `content` carries a natural language statement, and the tool provides no means of supplying evidence, so entries it creates carry none. Its `declarationType` enum omits `issuer-attested` as a subset of the Core operation ([1.5](#15-bindings-and-transports)). A client cannot attest on an issuer's behalf without issuer authority ([3.7](#37-statements-attributed-to-the-context-subject)); that is a Core rule, not a consequence of this tool's shape. Entries carrying a credential, and other `issuer-attested` entries, are created through the HTTP Binding ([9.4.3](#943-create)).

A write that violates the `confidence` rule in 5.2.3 is rejected with invalid request ([10.4](#104-errors)).

### 10.3.4 hcp_reviseEntry

**Tool definition: HCP Provider → MCP host (`tools/list`)**

    {
      "name": "hcp_reviseEntry",
      "description": "Revise an existing entry, creating a new version and preserving version history.",
      "inputSchema": {
        "type": "object",
        "properties": {
          "narrowPurposes": { "type": "array", "items": { "type": "string", "format": "uri", "pattern": "^[A-Za-z][A-Za-z0-9+.-]*:[^\\s]+$" }, "uniqueItems": true },
          "purpose": { "type": "string", "format": "uri", "pattern": "^[A-Za-z][A-Za-z0-9+.-]*:[^\\s]+$",
            "description": "Purpose of this write, approved by its covering grant." },
          "ref": { "type": "string", "description": "The ref of the entry to revise." },
          "expectedVersion": { "type": "integer",
            "description": "The version this revision replaces. If the entry has since been revised, the call fails with version-conflict." },
          "content": { "type": "string", "description": "The revised statement, whole." },
          "reason": { "type": "string", "description": "Reason for the revision. Logged to audit trail." },
          "declarationType": { "type": "string", "enum": ["person-declared", "model-inferred"],
            "description": "Optional. Declaration type of the revised statement. Omitted means unchanged." },
          "confidence": { "type": ["string", "null"], "enum": ["high", "medium", "low", null] },
          "assertedBy": { "type": "string", "description": "Optional. The Context Asserter of the revised statement." },
          "sourceContext": { "type": "string" }
        },
        "not": { "anyOf": [
          { "required": ["schema"] },
          { "required": ["subject"] },
          { "required": ["entryId"] },
          { "required": ["evidence"] },
          { "required": ["assertion"] },
          { "required": ["classification"] },
          { "required": ["record"] },
          { "required": ["issuerPurposes"] },
          { "required": ["usePolicy"] },
          { "required": ["permittedPurposes"] },
          { "required": ["categories"] },
          { "required": ["dimension"] },
          { "required": ["validUntil"] },
          { "required": ["assertedAt"] },
          { "required": ["basis"] },
          { "required": ["relationships"] },
          { "required": ["hardDelete"] },
          { "required": ["deprecated"] }
        ] },
        "required": ["ref", "expectedVersion", "content", "reason", "purpose"]
      }
    }

`purpose` maps to the Core revision's required purpose ([5.2.4](#524-revise), [6.1.5.2](#6152-purposes)).

The provider MUST check the effective declaration type even when `declarationType` is omitted. If the current entry is issuer-attested, this tool MUST fail with the opaque `scope-denied` tool error; it MUST NOT revise the attestation through inherited declaration type or reveal the stored type in its error. A structurally invalid explicitly supplied declaration type remains invalid request.

### 10.3.5 hcp_withdrawEntry

**Tool definition: HCP Provider → MCP host (`tools/list`)**

    {
      "name": "hcp_withdrawEntry",
      "description": "Withdraw an entry. Withdrawn entries are hidden from agents immediately.",
      "inputSchema": {
        "type": "object",
        "properties": {
          "purpose": { "type": "string", "format": "uri", "pattern": "^[A-Za-z][A-Za-z0-9+.-]*:[^\\s]+$",
            "description": "Purpose of this write, approved by its covering grant." },
          "ref": { "type": "string", "description": "The ref of the entry to withdraw." },
          "reason": { "type": "string", "description": "Reason for withdrawal. Logged to audit trail." }
        },
        "not": { "anyOf": [
          { "required": ["schema"] },
          { "required": ["subject"] },
          { "required": ["entryId"] },
          { "required": ["expectedVersion"] },
          { "required": ["content"] },
          { "required": ["evidence"] },
          { "required": ["assertion"] },
          { "required": ["classification"] },
          { "required": ["record"] },
          { "required": ["narrowPurposes"] },
          { "required": ["issuerPurposes"] },
          { "required": ["usePolicy"] },
          { "required": ["permittedPurposes"] },
          { "required": ["categories"] },
          { "required": ["dimension"] },
          { "required": ["declarationType"] },
          { "required": ["confidence"] },
          { "required": ["validUntil"] },
          { "required": ["assertedBy"] },
          { "required": ["assertedAt"] },
          { "required": ["sourceContext"] },
          { "required": ["basis"] },
          { "required": ["relationships"] },
          { "required": ["hardDelete"] },
          { "required": ["deprecated"] }
        ] },
        "required": ["ref", "reason", "purpose"]
      }
    }

`purpose` maps to the Core withdrawal's required purpose ([5.2.5](#525-withdraw), [6.1.5.2](#6152-purposes)).

v1's `hardDelete` parameter is removed. Hard deletion is a governance operation and is not available over MCP ([5.4.2](#542-hard-deletion)).

### 10.3.6 hcp_reportSharing

**Tool definition: HCP Provider → MCP host (`tools/list`)**

    {
      "name": "hcp_reportSharing",
      "description": "Report that you told another organization something from the person's context, as their grant allows. Every share must be reported.",
      "inputSchema": {
        "type": "object",
        "properties": {
          "recipient": {
            "type": "object",
            "properties": {
              "domain": { "type": "string", "description": "The organization's registrable domain, from a statement it serves or from the endpoint you called." },
              "name": { "type": "string" },
              "identifiedBy": { "enum": ["statement", "endpoint"] },
              "statement": { "type": "string", "format": "uri", "description": "Where identifiedBy is statement: the URL of the statement you relied on." }
            },
            "required": ["domain", "name", "identifiedBy"]
          },
          "refs": { "type": "array", "items": { "type": "string" }, "minItems": 1, "description": "The ref of each entry you drew on." },
          "purpose": { "type": "string", "description": "The purpose code under which you shared." },
          "sharedAt": { "type": "string", "format": "date-time" }
        },
        "required": ["recipient", "refs", "purpose", "sharedAt"]
      }
    }

The operation has no result ([5.2.8](#528-report-onward-sharing)), so a successful call returns an empty object, `{}`, as `structuredContent`, and the same text in the text content block.

Under the MCP Binding the host holds the grant, so the host reports what it shared, whichever model drafted the words ([10.5](#105-who-holds-the-grant)).

## 10.4 Errors

MCP distinguishes protocol errors from tool execution errors. The MCP Binding uses them as follows:

- A request that MCP itself cannot accept — an unknown tool, or a request that fails MCP's own `tools/call` schema — is a protocol error, returned as a JSON-RPC error.
- Every Core error ([5.5](#55-errors)), including invalid request, is returned as a tool execution error, except as the two items on HTTP below state: a result with `isError: true` whose `structuredContent` carries the error's code ([5.5](#55-errors)) as `type` and a human-readable `detail`, with the same text in a text content block. Each tool's `outputSchema` admits this error object as an alternative to the operation's result.
- Over Streamable HTTP, a request with missing, invalid, or expired authorization MUST be rejected at the HTTP layer with status 401, as MCP's authorization requires. This is how the binding reports unauthenticated.
- Over Streamable HTTP, a not authorized denial that follows from the request alone — a category, action, or purpose the grant does not cover — MUST be rejected at the HTTP layer with status 403 and a `WWW-Authenticate` challenge with error `insufficient_scope`, as MCP's authorization recommends. The challenge's `scope` names the scopes the request needs. It names registered categories only, because a custom category has no scope string ([6.1.1](#611-scope-naming-convention)), and it is omitted where it would name nothing. The `error_description` names what `scope` cannot: a custom category, or, where the denial is for purpose alone, the purpose code the request used. The MCP host, which holds the grant ([10.5](#105-who-holds-the-grant)), can then ask the Authorizing Principal for a new or wider grant ([6.1.6](#616-authorization-is-distinct-from-authentication)), requesting the purpose with authorization details ([13.3](#133-grant-request)).
- A not authorized denial that depends on what is stored — an entry outside the grant, or one that does not exist — is returned as a tool execution error carrying `scope-denied`. It never produces a challenge, because a challenge would show that the entry exists ([5.2.2](#522-get-entry)).

A First-Party provider that accepts tokens from its own channel ([10.1](#101-scope)) sends these challenges without `resource_metadata`, because it offers no OAuth flow for a host to follow. A new grant is obtained through that channel ([12.2](#122-requirements)).

In particular, a revise, withdrawal or superseding replacement denied because a stored target has an uncovered category MUST use that opaque tool error, not an `insufficient_scope` challenge naming the hidden category. Stored issuer-integrity failures and the issuer-attested target exclusion in 10.3.4 use the same mapping. A denial evident from explicitly requested categories, actions or purposes retains the request-only challenge rule above.

A tool execution error carrying a Core error:

**Tool result: HCP Provider → MCP host (`tools/call`)**

    {
      "isError": true,
      "structuredContent": { "type": "scope-denied", "detail": "Entry not available under this grant." },
      "content": [ { "type": "text", "text": "scope-denied: Entry not available under this grant." } ]
    }

A not authorized result MUST NOT disclose whether a requested entry exists ([5.2.2](#522-get-entry)).

Over stdio there is no HTTP layer, and every not authorized denial is a tool execution error.

The split follows who can act on the denial. A 403 reaches the host, which holds the grant and can ask the person for more; a tool execution error reaches the model, which can only work within what it has.

## 10.5 Who Holds the Grant

A grant authorizes an HCP Client ([6.1.8](#618-client-attribution-and-authority)). Under the MCP Binding:

- The grant is held by the component that presents credentials: the MCP host or its HCP integration. It is never held by the model ([3.11](#311-actor-invariants), invariants 6 and 9).
- The access token MUST NOT enter the model's context, and MUST NOT be returned as tool content ([3.11](#311-actor-invariants), invariant 14).
- A host's permission to call a tool does not substitute for the grant, and a grant does not oblige a host to call a tool ([3.11](#311-actor-invariants), invariant 10).
- Where the client claims to follow directives, the host applies them ([6.4](#64-directives)). Placing a directive in the model's context is not following it.
- A local stdio bridge to a remote HCP Provider is an HCP Client in its own right. It holds the credentials, calls the provider over the HTTP Binding or another carriage ([1.5](#15-bindings-and-transports)), has its own Client Operator ([3.2.8](#328-client-operator-and-provider-operator)), and is bound by every rule for HCP Clients, including onward disclosure ([3.12](#312-onward-disclosure)).
# Part III — Profiles

A profile adds stricter rules to Core for a domain, a security posture, an evidence type, or a deployment pattern ([1.2](#12-layers)). Each profile in this Part has its own conformance identifier ([1.7](#17-conformance-identifiers)), and an implementation conforms to a profile only by listing that identifier in `conformsTo` ([19](#19-discovery-document)). Claiming a profile requires conforming to Core. Which profiles each package requires is set out in 18.

| Profile | Required by |
|-------------------------------------|----------------------------------------------------------|
| General Context ([11](#11-general-context-profile)) | Every package |
| First-Party Authorization ([12](#12-first-party-authorization-profile)) | The First-Party package |
| OAuth Interop ([13](#13-oauth-interop-profile)) | The Provider Interop and Agent Interop packages |
| VC Evidence ([14](#14-vc-evidence-profile)) | No package; adds to any package |
| Memory Manager ([15](#15-memory-manager-profile)) | Any HCP Provider that accepts `model-inferred` entries ([4.7](#47-conflicts)) |
| Health Context ([16.2](#162-health-context-profile)) | Any HCP Provider that accepts `issuer-attested` entries in `health_context` ([16.1](#161-scope)) |
| Education Context ([16.4](#164-education-context-profile)) | Any HCP Provider that accepts `issuer-attested` entries in `education_learner_profile` ([16.1](#161-scope)) |
| Delegated Authorization ([17](#17-delegated-authorization-profile)) | Any implementation that issues a grant authorized by a party other than the Context Subject ([17.1](#171-scope)) |

# 11. General Context Profile

## 11.1 Scope

This profile defines the content profile for statements: structured natural language, or a structured object, in the entry defined in 4.2. It is identified as https://hcp.example/spec/profiles/general-context/2.0 ([1.7](#17-conformance-identifiers)), and it is required in every package ([18](#18-conformance-claims-and-packages)). The same identifier is the value of `content.profile` for an entry whose content has the shape defined here.

An implementation conforming to this profile MUST accept and emit entries whose `content` has the shape defined in this section. Validation is JSON Schema validation against the published schema ([4.1.1](#411-processing-requirements), [Appendix A](#appendix-a-registries-and-published-artifacts)).

## 11.2 Content

**Template: the content member, General Context Profile**

    "content": {
      "profile": "https://hcp.example/spec/profiles/general-context/2.0",
      "value": "{natural language statement or structured object}",
      "language": "{BCP 47 language tag | null}"
    }

| Field | Required | Set by | Description |
|------------------------------|-------------|--------------------------|----------------------------------------------------|
| `content.profile` | Yes | HCP Client | This profile's identifier |
| `content.value` | Yes | HCP Client | String or Object. The statement. |
| `content.language` | No | HCP Client | The language of a string `value` |

Requirements:

- An entry whose `assertion.validUntil` has passed is `expired` ([4.2.4](#424-status)). It is not disclosed to a Context Client, and it remains visible to the Context Subject.
- An entry with this content profile MAY carry evidence items whose `role` is `supports` ([4.2.2](#422-evidence)). It carries none whose `role` is `content`.

## 11.3 Relationship

`subject.relationship` is reserved. It describes the relationship between the Context Subject identified in `subject.id` and the party who declared or administers the entry, where these differ. This specification assigns no behavior to this field.

The field is reserved for forward compatibility. Implementations MUST NOT interpret its presence, absence, or value as conferring, extending, or limiting authorization. Delegated authority is recorded on a delegation under the Delegated Authorization Profile ([17.2](#172-delegations)), not in this field. The field exists so that deployments that record who declared or administers an entry do so in one shape rather than inventing one per deployment. No vocabulary is registered for it.

## 11.4 Example

An entry with this content profile as the Context Subject sees it, through export or a Management Client. A Context Client receives the same entry with the fields in 7.4 omitted; 9.4.2 shows that form.

**Response body: HCP Provider → Management Client (an entry, as export or a Management Client reads it)**

    {
      "@context": ["https://hcp.example/contexts/v2"],
      "schema": "https://hcp.example/spec/entry/2.0-draft-4",
      "id": "urn:uuid:7f3a1b2c-4d5e-6f7a-8b9c-0d1e2f3a4b5c",
      "type": ["ContextEntry"],
      "subject": { "id": "did:example:subject-a3f9", "relationship": null },
      "content": {
        "profile": "https://hcp.example/spec/profiles/general-context/2.0",
        "value": "I require high arch support in footwear due to a diagnosed condition.",
        "language": "en"
      },
      "assertion": {
        "declarationType": "person-declared",
        "confidence": null,
        "validUntil": null
      },
      "classification": {
        "categories": ["health_context"],
        "dimension": "footwear_support"
      },
      "evidence": [],
      "usePolicy": { "rules": {} },
      "record": {
        "status": "active",
        "version": 1,
        "provenance": {
          "assertedBy": { "id": "did:example:subject-a3f9", "assurance": "unverified" },
          "assertedAt": "2026-06-15T10:30:00Z",
          "source": "conversation-id:abc123",
          "submittedByClient": {
            "id": "https://assistant.example/clients/hcp",
            "name": "Example Assistant",
            "operator": { "id": "https://assistant.example", "name": "Example Assistant Co." }
          },
          "authorizedUnder": "urn:uuid:5b1d9e3a-2c47-4f80-9a61-0e8c7d2b4f13",
          "recordedByProvider": "https://provider.example",
          "recordedAt": "2026-06-15T10:30:02Z",
          "confirmations": [
            {
              "disposition": "confirmed",
              "confirmedBy": { "id": "did:example:subject-a3f9" },
              "confirmedAt": "2026-06-16T08:12:40Z"
            }
          ]
        },
        "relationships": []
      }
    }

The assistant submitted the statement as `person-declared`, so the provider recorded assurance `unverified` ([3.7](#37-statements-attributed-to-the-context-subject)). The Context Subject later confirmed it through a Management Client, which gives the entry standing in a conflict ([3.8](#38-confirmation)). In v1 this entry carried `userVerified: true`; that field is removed ([3.5](#35-provenance-layers)), and a v1 entry carrying it is converted as 4.3 sets out.
# 12. First-Party Authorization Profile

## 12.1 Scope

This profile permits grants to be obtained through an authenticated channel other than OAuth 2.0, for HCP Clients operated by the Provider Operator. It is identified as https://hcp.example/spec/profiles/first-party-authorization/2.0 ([1.7](#17-conformance-identifiers)), and it is the authorization profile of the First-Party package ([18](#18-conformance-claims-and-packages)). It replaces v1's `"authorization_profile": "first-party"`.

An implementation claiming this profile accepts only first-party clients: HCP Clients whose Client Operator is the Provider Operator. An implementation that accepts, or holds itself out as accepting, authorization requests from any HCP Client it does not itself operate MUST claim the OAuth Interop Profile instead ([13](#13-oauth-interop-profile), [18](#18-conformance-claims-and-packages)). It may then also accept such requests through a channel of the kind 13.7 sets out.

## 12.2 Requirements

An implementation claiming this profile:

- MUST satisfy 6.1.6 in full;
- MUST list this profile's identifier in `conformsTo`, and MUST NOT list the OAuth Interop Profile's ([19](#19-discovery-document));
- is not eligible for the Provider Interop or Agent Interop packages ([18](#18-conformance-claims-and-packages)).

The authenticated channel may be an in-application session, a messaging interface, or an LLM-mediated dialogue ([6.1.6](#616-authorization-is-distinct-from-authentication)). This specification does not mandate a wire-level request format for it; the channel supplies its own mechanism for a client to name the categories and actions it needs. The channel may be defined outside this specification, a Trust Task grant request for example ([G6.4](guides.md#g64-parties-and-authentication)). What is mandated is the outcome specified in 6.1.6 and 6.1.7: before the Authorizing Principal acts, they MUST be told what 6.1.6 lists, and the act MUST be recorded as a `grant.issued` event. The grant is recorded as 6.1.5 specifies, with its `access` and the purposes approved; where the client names no purpose, the Authorizing Principal chooses one in the channel ([6.1.5.2](#6152-purposes)).

Where an implementation claiming this profile issues access or refresh tokens, their lifetimes MUST NOT exceed the maxima in 13.4.

The `conformsTo` declaration is authoritative. A client finding this profile's identifier in a discovery document can determine that it cannot obtain authorization from that implementation, whatever is claimed for the implementation elsewhere. This specification places requirements on what an implementation publishes, not on how it is described.

A conformance suite still needs a means to obtain a credential and trigger grant creation from an implementation claiming this profile. The test hook for this purpose is described in 20.

## 12.3 On the Deviation (Informative)

First-party-only conformance forgoes cross-implementation portability, which is the principal purpose of this specification. It is a defensible posture for a pilot validating other aspects of the protocol under real constraints. It is not a durable end state, and an implementation adopting it should expect to implement the OAuth Interop Profile before its context is expected to move to another provider.
# 13. OAuth Interop Profile

## 13.1 Scope

This profile obtains and represents grants using OAuth 2.0 (RFC 6749). It is identified as https://hcp.example/spec/profiles/oauth-interop/2.0 ([1.7](#17-conformance-identifiers)), and it is required for the Provider Interop and Agent Interop packages ([18](#18-conformance-claims-and-packages)). It replaces v1's `"authorization_profile": "oauth2"`.

Under this profile the Authorization Service is an OAuth 2.0 authorization server and the HCP Provider is an OAuth 2.0 resource server ([3.2.5](#325-authorization-service)). Each grant ([6.1.5](#615-grant-representation)) obtained through OAuth corresponds to an OAuth authorization, and an access token is a credential representing it ([3.1](#31-roles-entities-and-components)). A grant obtained through a channel of the kind 13.7 sets out is represented by an access token in the same way. The grant semantics in 6 are unchanged by this profile; OAuth is the mechanism by which they are obtained. The profile follows the OAuth 2.0 Security Best Current Practice (RFC 9700), as 13.6 sets out.

## 13.2 Grant Types

| Grant Type | Use Case |
|---------------------------------------|----------------------------------------------------------------------|
| Authorization Code + PKCE | User-facing applications and assistants |
| Device Authorization Grant (RFC 8628) | Clients on input-constrained devices, where a redirect is impractical |
| Client Credentials | Trusted institutional integrations (e.g., school SIS); each token is bound to one grant the Authorizing Principal pre-authorized |

Authorization Code + PKCE MUST be supported. Device Authorization and Client Credentials are supported where the Authorization Service offers them; where it does, every requirement on them in this section applies. The Authorization Service advertises the grant types it supports as `grant_types_supported` in its authorization server metadata (RFC 8414). A request using a grant type it does not support is refused with `unsupported_grant_type` (RFC 6749).

Client Credentials ordinarily represents a client acting for itself, and an HCP instance belongs to one person. The grant type is therefore bound to a person's grant:

- The Authorizing Principal pre-authorizes the integration through an interaction meeting 6.1.6. That creates an ordinary grant ([6.1.5](#615-grant-representation)), visible and revocable like any other, which fixes the Context Subject, the Authorizing Principal, and the other actors in 3.4.
- Each token request names that grant in an `authorization_details` element of the HCP type, by its `grantId`. The token issued is valid for that grant only, and so for one Context Subject.
- A Client Credentials token not bound to a grant MUST be rejected by the HCP Provider with unauthenticated ([5.5](#55-errors)).
- An integration serving many people holds one grant for each of them, and requests each token under the grant of the person it serves.

## 13.3 Grant Request

The request is the standard OAuth 2.0 authorization request for the chosen grant type (RFC 6749 §4.1.1 for Authorization Code, RFC 8628 §3.1 for Device Authorization). It names what is asked for in either of two ways:

- **Authorization details** (RFC 9396). An `authorization_details` parameter carrying one or more details of type `https://hcp.example/spec/authorization/context-access`, each with the members of a detail in 6.1.5: `actions`, `categories`, `purposes`, and optionally `narrowedTo`. The Authorization Service MUST accept this form.
- **Scope strings.** A `scope` parameter carrying scopes named per 6.1.1. The Authorization Service MUST read each scope as a detail for that category and action, with no narrowing. A scope names no purpose, so the Authorization Service MUST ask the Authorizing Principal to choose the purposes before approving, or refuse the request ([6.1.5.2](#6152-purposes)). A scope string can name only a registered category ([6.1.1](#611-scope-naming-convention)); a scope naming a category the HCP Provider does not support is refused with `invalid_scope` (RFC 6749).

A provider that holds only custom categories therefore receives every request as authorization details, and may still claim this profile.

Whichever form it takes, the authorization request, and the token request, MUST carry a `resource` parameter (RFC 8707) naming the HCP Provider. A request without one, or naming another resource, is refused with `invalid_target` (RFC 8707). Tokens are issued for that resource only. The token response carries the authorization details granted, as RFC 9396 specifies, so the client learns the purposes approved. The outcome required by 6.1.7 applies.

## 13.4 Token Lifetime

| Token Type | Default Lifetime | Maximum Lifetime |
|----------------------------------|-----------------------------------------|----------------------|
| Access token | 1 hour | 24 hours |
| Refresh token (persistent grant) | 30 days | 1 year |
| Refresh token (temporary grant) | Bounded by the grant's absolute expiry | 24 hours |

Tokens issued under this profile MUST NOT exceed the maximum lifetimes above. The absolute expiry of a temporary grant is a Core bound ([6.1.3](#613-grant-duration)), and a refresh token MUST NOT be honored after it, whatever the refresh token's own lifetime ([6.1.4](#614-grant-distinction-temporary-vs-persistent)).

## 13.5 MCP Authorization

Where an implementation claiming this profile runs the MCP Binding over Streamable HTTP ([10.1](#101-scope)), MCP's authorization is mapped onto this profile:

- The HCP Provider, as MCP server, is the OAuth resource server, and the Authorization Service is the authorization server MCP's authorization names.
- The scopes requested are those named per 6.1.1, and a grant obtained this way is a grant in every respect of 6.
- The access token is held by the component that presents it ([10.5](#105-who-holds-the-grant)).

- The HCP Provider publishes OAuth 2.0 Protected Resource Metadata (RFC 9728), naming its Authorization Service, as MCP's authorization relies on. The same document serves clients of the HTTP Binding, and the discovery document points to it ([19](#19-discovery-document)).

## 13.6 Security Baseline

An implementation claiming this profile MUST follow the OAuth 2.0 Security Best Current Practice (RFC 9700). In particular:

- Every Authorization Code flow uses PKCE (RFC 7636), for confidential clients as well as public ones.
- The implicit grant and the resource owner password credentials grant are not supported.
- Redirect URIs are compared by exact string match.
- Refresh tokens issued to public clients are sender-constrained or rotated on every use.
- A client that writes `issuer-attested` entries, or claims to follow directives ([6.4](#64-directives)), SHOULD authenticate to the Authorization Service with an asymmetric key, by `private_key_jwt` (RFC 7523) or mutual TLS (RFC 8705), rather than with a shared secret ([21.7](#217-discovery-and-identity)).
- Access tokens are audience-restricted to the HCP Provider ([13.3](#133-grant-request)), and the provider checks the grant's current status on every request ([6.2.2](#622-revocation-propagation)).

The `policy` action ([6.1.5](#615-grant-representation)) is requested through the same scope/authorization-detail mechanisms and requires its own affirmative approval. OAuth client authentication alone does not prove the current direct-issuer binding required by 5.2.9; the provider documents and verifies that binding separately. Attestation-only delegation does not supply it.

## 13.7 Requests Decided Through the Provider

An implementation claiming this profile MAY also accept grant requests through another authenticated channel, from any HCP Client, where the client makes its request to the HCP Provider and the person decides through the provider. A Trust Task grant request is one such channel ([G6.4](guides.md#g64-parties-and-authentication)). It is offered beside the OAuth request of 13.3, which the implementation MUST still accept. Every grant issued through it meets 6.1.4 to 6.1.7 in full, and the implementation MUST also:

- receive the request from the client itself, and put it to the Authorizing Principal only through the provider's own interface or the person's Management Client ([3.2.3](#323-hcp-client)), never through the client or anything the client supplies;
- authenticate the client against its registration before putting the request to the person, refuse a request from a client it has not registered, and show the person only the registered names of the client and its Client Operator ([3.2.8](#328-client-operator-and-provider-operator));
- deliver the access token only to the client that made the request, as authenticated in it;
- limit how often requests from one client are put to the person, and let the person refuse further requests from that client, so that repeated requests cannot wear down the person's judgement.

Tokens issued this way are subject to 13.4. A later draft is expected to define a profile for requests of this kind that builds on these requirements, so that an implementation meeting them remains conformant ([P1.4](path-to-v2-final.md#p14-later)).
# 14. VC Evidence Profile

## 14.1 Scope

This profile defines entries whose content is a complete W3C Verifiable Credential signed by its issuer, held as an evidence item ([4.2.2](#422-evidence)). It is identified as https://hcp.example/spec/profiles/vc-evidence/2.0 ([1.7](#17-conformance-identifiers)), and the same identifier is the value of `content.profile` for such an entry. It adds to any package ([18](#18-conformance-claims-and-packages)) and replaces v1's VC-Extended conformance level.

An implementation conforming to this profile MUST support such entries as specified in this section, with the signature boundary observed ([4.2.2](#422-evidence)).

## 14.2 Credential and Signature Boundary

The credential is held whole in the evidence item whose `role` is `content`: its own `@context`, `type`, `issuer`, `credentialSubject`, and either an embedded Data Integrity proof or the EnvelopedVerifiableCredential form, per 14.5. The credential is a self-contained artifact, verifiable by a generic Verifiable Credentials verifier without reference to the entry around it and without knowledge of HCP vocabulary.

**Template: the content member, VC Evidence Profile**

    "content": {
      "profile": "https://hcp.example/spec/profiles/vc-evidence/2.0",
      "evidence": 0
    }

- `content.evidence` is the index in `evidence` of the item holding the credential. `content` carries no `value`: the credential is not restated.
- The credential's proof covers the credential and nothing else ([4.2.2](#422-evidence)). Lifecycle transitions — a status change under 4.7, a category change under 4.2.1 — do not invalidate the issuer's proof.
- In the EnvelopedVerifiableCredential form, the credential held is the wrapper the VC Data Model defines, whose `id` is a `data:` URL containing the secured credential. The `issuer`, `credentialSubject` and dates this profile checks are those inside the secured credential. A copy of any of them beside the envelope is not secured, and MUST NOT be relied on.
- The credential carries no HCP vocabulary. It does not reference the HCP JSON-LD context, and it carries neither category nor declaration type. The issuer asserts; the HCP Provider classifies that assertion in `classification` and `assertion` when it ingests it ([4.2](#42-entry)). An issuer needs no knowledge of this specification in order to produce a credential an HCP instance can hold.
- The credential's `credentialSubject.id` MUST identify the same Context Subject as the entry's `subject.id`.
- The credential's dates are its own, set by its issuer: `validFrom` and `validUntil` under the Verifiable Credentials Data Model 2.0. The entry's `assertion.validUntil` MUST NOT be later than the credential's `validUntil` where the credential has one.
- A credential keeps the `@context` its issuer signed it with. The HCP Provider MUST NOT substitute another version of a context, including a newer version of the same context, because doing so invalidates the proof.

## 14.3 Roles

The Verifiable Credentials roles are defined here and are not Core roles ([3.2.6](#326-context-asserter)).

| VC role | In HCP |
|-------------------|------------------------------------------------------------------|
| Issuer | The Context Asserter of an entry whose content is a credential. `record.provenance.assertedBy.id` identifies it ([3.5](#35-provenance-layers)). |
| Credential subject | The Context Subject. The credential's `credentialSubject` identifies them, as the entry's `subject` does ([14.2](#142-credential-and-signature-boundary)). |
| Holder | The Context Subject, whose HCP instance holds the credential. The HCP Provider stores and returns it on their behalf. |
| Verifier | The HCP Provider, at ingest ([14.6](#146-ingest)) and before each disclosure ([14.7](#147-credential-status)). A Context Client that receives an entry carrying a credential MAY verify it independently. |

## 14.4 Example

An Open Badges 3.0 credential recording a learner's mastery of one topic, with the score as the achievement's result:

**Example: the entry, as the HCP Provider holds it**

    {
      "@context": ["https://hcp.example/contexts/v2"],
      "schema": "https://hcp.example/spec/entry/2.0-draft-4",
      "id": "urn:uuid:2a3b4c5d-6e7f-8a9b-0c1d-2e3f4a5b6c7d",
      "type": ["ContextEntry"],
      "subject": { "id": "did:example:subject-b7e2", "relationship": null },
      "content": {
        "profile": "https://hcp.example/spec/profiles/vc-evidence/2.0",
        "evidence": 0
      },
      "assertion": {
        "declarationType": "issuer-attested",
        "confidence": null,
        "validUntil": null
      },
      "classification": {
        "categories": ["education_learner_profile"],
        "dimension": null
      },
      "evidence": [
        {
          "role": "content",
          "type": "verifiable-credential",
          "credential": {
            "@context": [
              "https://www.w3.org/ns/credentials/v2",
              "https://purl.imsglobal.org/spec/ob/v3p0/context-3.0.3.json"
            ],
            "id": "urn:uuid:9c8b7a6d-5e4f-3a2b-1c0d-9e8f7a6b5c4d",
            "type": ["VerifiableCredential", "OpenBadgeCredential"],
            "name": "Linear Equations: Mastery",
            "issuer": {
              "id": "did:web:mathkingdom.example.edu",
              "type": ["Profile"],
              "name": "Math Kingdom"
            },
            "validFrom": "2026-02-02T00:00:00Z",
            "validUntil": "2027-02-02T00:00:00Z",
            "credentialSubject": {
              "id": "did:example:subject-b7e2",
              "type": ["AchievementSubject"],
              "achievement": {
                "id": "https://mathkingdom.example.edu/achievements/linear-equations",
                "type": ["Achievement"],
                "name": "Linear Equations",
                "description": "Solves linear equations in one and two variables.",
                "criteria": {
                  "narrative": "80 percent or higher on the linear equations assessment."
                },
                "resultDescription": [
                  {
                    "id": "https://mathkingdom.example.edu/results/linear-equations",
                    "type": ["ResultDescription"],
                    "name": "Assessment score",
                    "resultType": "Percent",
                    "valueMin": "0",
                    "valueMax": "100"
                  }
                ]
              },
              "result": [
                {
                  "type": ["Result"],
                  "resultDescription": "https://mathkingdom.example.edu/results/linear-equations",
                  "value": "92"
                }
              ]
            },
            "credentialStatus": {
              "id": "https://mathkingdom.example.edu/status/3#94567",
              "type": "BitstringStatusListEntry",
              "statusPurpose": "revocation",
              "statusListIndex": "94567",
              "statusListCredential": "https://mathkingdom.example.edu/status/3"
            },
            "proof": {
              "type": "DataIntegrityProof",
              "cryptosuite": "eddsa-rdfc-2022",
              "created": "2026-02-02T00:00:00Z",
              "verificationMethod": "did:web:mathkingdom.example.edu#key-1",
              "proofPurpose": "assertionMethod",
              "proofValue": "{base64url-encoded-signature}"
            }
          },
          "verification": {
            "result": "verified",
            "at": "2026-02-02T00:05:12Z"
          }
        }
      ],
      "usePolicy": { "rules": {} },
      "record": {
        "status": "active",
        "version": 1,
        "provenance": {
          "assertedBy": {
            "id": "did:web:mathkingdom.example.edu",
            "assurance": "cryptographically-verified"
          },
          "assertedAt": "2026-02-02T00:00:00Z",
          "source": "integration",
          "submittedByClient": {
            "id": "https://mathkingdom.example.edu/clients/hcp",
            "name": "Math Kingdom Assessments",
            "operator": { "id": "https://mathkingdom.example.edu", "name": "Math Kingdom" }
          },
          "authorizedUnder": "urn:uuid:c41e7a90-3b2d-4e6f-8a15-7d9c0b2e5f48",
          "recordedByProvider": "https://provider.example",
          "recordedAt": "2026-02-02T00:05:12Z"
        }
      }
    }

v1's example carried the learner's goal, pacing, learning preferences, and accessibility needs inside the credential. Those are not achievements, and an Open Badges credential without an achievement is not conformant. In v2 they are General Context entries; the education guide shows them ([G2](guides.md#g2-education-guide)).

## 14.5 Securing Credentials

A credential that is an entry's content MUST be secured by one of the following:

| Mechanism | `vc_securing` value | Specification | Verify | Notes |
|----------------------|--------------------------|------------------------|--------------|------------------------------------------|
| Embedded Data Integrity proof | `eddsa-rdfc-2022` | W3C VC Data Integrity EdDSA Cryptosuites | MUST | Requires RDF canonicalization, confined to the credential ([4.1.1](#411-processing-requirements)). Broadest support in current education wallets and verifiers. |
| Embedded Data Integrity proof, selective disclosure | `ecdsa-sd-2023` | W3C VC Data Integrity ECDSA Cryptosuites | SHOULD | Requires RDF canonicalization. A holder can derive a proof revealing only some claims ([14.9](#149-selective-disclosure)). |
| Enveloping proof | `vc-jose-cose` | W3C VC-JOSE-COSE | MAY | JOSE, SD-JWT, or COSE securing. No canonicalization. SD-JWT securing provides selective disclosure ([14.9](#149-selective-disclosure)). |

Implementations conforming to this profile MUST declare which mechanisms they issue and which they verify, in the discovery document as `vc_securing` ([19](#19-discovery-document)).

An implementation MUST verify `eddsa-rdfc-2022`, SHOULD verify `ecdsa-sd-2023`, and MAY verify VC-JOSE-COSE. Two conformant implementations therefore always share one mechanism, and `verifies` always includes `eddsa-rdfc-2022`. An issuer may secure a credential with any mechanism in the table, and the declaration in the discovery document is what allows it to determine whether its credentials will be accepted. A content credential secured with a mechanism the HCP Provider does not verify is rejected as `credential-invalid` ([14.6](#146-ingest)); a supporting credential is kept and marked as failed ([14.8](#148-supporting-credentials)).

The exact serialization of an enveloping proof follows VC-JOSE-COSE and the EnvelopedVerifiableCredential form defined in the VC Data Model; this specification does not restate it.

An issuer's signature secures the integrity of the credential; it does not itself authorize its disclosure ([3.11](#311-actor-invariants), invariant 11). Whether an HCP Provider may release an entry carrying a credential to a given HCP Client is governed entirely by the grant model ([6](#6-authorization)) — a valid proof establishes that the credential is what it claims to be, not that any particular client is entitled to see it.

## 14.6 Ingest

- Cryptographic proofs MUST be validated on ingest. Under end-to-end encrypted storage, they are validated within the Context Subject's trust domain ([4.8](#48-encrypted-storage)). An entry whose content credential fails validation MUST be rejected with credential invalid ([5.5](#55-errors)) rather than stored unverified.
- A content credential fails validation where its proof does not verify, where it is secured with a mechanism the HCP Provider does not verify ([14.5](#145-securing-credentials)), where the verification method cannot be obtained, or where its status shows it revoked or suspended ([14.7](#147-credential-status)). The error's detail names which, and does not reveal the credential's position in a status list.
- Where the issuer is identified by a DID, the HCP Provider MUST resolve it to obtain the verification method used to validate the proof.
- A write MAY omit `assertedBy.id`. The HCP Provider MUST set it from the credential's `issuer`. Where it is supplied and differs, the write is rejected with invalid request.
- An entry whose content credential the HCP Provider has validated is recorded with assurance `cryptographically-verified` ([3.6](#36-asserter-assurance)).
- The HCP Provider records the outcome on each evidence item it verifies, as `verification` ([4.2.2](#422-evidence)).
- An entry whose credential's `validUntil` has passed is `expired` ([4.2.4](#424-status)). It is not disclosed to a Context Client, and it remains visible to the Context Subject.
- A write carrying a credential as its content is `issuer-attested` and is accepted only from an HCP Client authenticated as the issuer, or authorized by it ([3.7](#37-statements-attributed-to-the-context-subject)).

A credential that supports a statement is verified on ingest too, under 14.8, but a failure does not reject the entry.

## 14.7 Credential Status

A credential whose issuer can revoke or suspend it names a status entry in `credentialStatus`. The HCP Provider checks it as follows:

- **Mechanism.** An implementation conforming to this profile MUST support Bitstring Status List v1.0: a `credentialStatus` of type `BitstringStatusListEntry`, with `statusPurpose` `revocation` or `suspension`. The status list credential is itself a credential, and MUST be verified before it is relied on. A content credential naming only a status mechanism the HCP Provider does not support is rejected as `credential-invalid`, because its status cannot be kept.
- **At ingest.** A content credential that is revoked or suspended is rejected ([14.6](#146-ingest)).
- **Before disclosure.** The HCP Provider MUST NOT disclose an entry whose content credential is revoked or suspended. It establishes status from a cached copy of the status list no older than its declared interval, `credential_status_interval` ([19](#19-discovery-document)). The interval MUST NOT exceed 24 hours, or 1 hour under the Health Context Profile ([16.2](#162-health-context-profile)). Where it cannot establish status within the interval, it MUST NOT disclose the entry until it can; the entry's status does not change.
- **Resting states.** A revoked content credential makes the entry `revoked`, and a suspended one makes it `suspended` ([4.2.4](#424-status)). Neither is read by a Context Client. A `revoked` entry leaves that state only by a revision carrying a new credential. When the issuer lifts suspension, the provider applies the retained deprecation and lifecycle precedence rules in 4.2.4. A deprecated target, including one whose deprecation is carried by `record.deprecated: true`, does not return to active merely because suspension ended.
- **Audit.** The HCP Provider MUST append a `context.credentialStatus` event when it sets or lifts either state, and when it changes the `verification` of a supporting credential for a change of status ([8.1](#81-required-log-events)).

The HCP Provider fetches and caches a status list whole. It MUST NOT fetch status in a way that identifies a credential to its issuer, or that is timed to a disclosure, so that an issuer does not learn when a person's credential is used. A credential without `credentialStatus` cannot be revoked by its issuer, and its expiry is its only end ([4.2.4](#424-status)).

## 14.8 Supporting Credentials

A credential whose `role` is `supports` backs a statement in `content.value` ([4.2.2](#422-evidence)). Under this profile:

- The HCP Provider MUST verify a supporting credential on ingest, as it verifies a content credential ([14.6](#146-ingest)), and MUST record the outcome on the evidence item as `verification` ([4.2.2](#422-evidence)).
- A supporting credential that fails is kept, with `verification.result` `failed`, and the entry is accepted. The entry's content is the asserter's statement, and a failed attachment does not void it.
- The HCP Provider re-establishes the status of a supporting credential under 14.7 and updates `verification` when it changes. A revoked or suspended supporting credential does not change the entry's status.
- `verification` is disclosed with the evidence item ([7.4](#74-disclosures-to-context-clients)), so that a Context Client relying on a supporting credential knows what was checked and when.
- Verification never raises assurance and never confers standing ([3.11](#311-actor-invariants), invariant 15). A `person-declared` entry with a verified supporting credential remains `person-declared`, with the assurance its asserter's identity established ([3.6](#36-asserter-assurance)), and a failed credential does not lower it. Each consumer weighs the credential for itself.

The Health and Education Context Profiles require more of an `issuer-attested` entry's credential ([16.2](#162-health-context-profile), [16.4](#164-education-context-profile)).

## 14.9 Selective Disclosure

A credential secured with `ecdsa-sd-2023`, or with SD-JWT under VC-JOSE-COSE, lets its holder derive a presentation that reveals only some of its claims, verifiable against the issuer's original proof. Where an HCP Provider verifies such a mechanism ([14.5](#145-securing-credentials)):

- When it discloses an entry carrying such a credential to a Context Client, it SHOULD disclose a derived credential in its place, revealing the claims the request's purpose requires ([7.1](#71-category-and-purpose-bound)) and every claim the issuer made mandatory.
- The stored credential is unaltered ([4.2.2](#422-evidence)). Derivation is a property of the disclosure, as minimization is ([7.4](#74-disclosures-to-context-clients)).
- The evidence item disclosed lists the claims revealed, as JSON Pointers into the stored credential, in `revealed` ([7.4](#74-disclosures-to-context-clients)). The `context.read` event records the same list for each entry ([8.2](#82-log-entry-structure)).

A credential secured with `eddsa-rdfc-2022` or plain JOSE securing cannot be derived from, and is disclosed whole. A derived `ecdsa-sd-2023` presentation limits what is revealed, but two presentations of the same credential can still be linked to each other. How a grant names the claims it may receive, and unlinkable disclosure, are later work ([P1](path-to-v2-final.md#p1-roadmap)).

## 14.10 Attestation Authorizations

An attestation authorization is a Verifiable Credential an issuer issues to an HCP Client, saying that the client may write `issuer-attested` entries on the issuer's behalf ([3.7](#37-statements-attributed-to-the-context-subject)).

**Credential: issuer → HCP Client, presented to the HCP Provider**

    {
      "@context": ["https://www.w3.org/ns/credentials/v2"],
      "id": "urn:uuid:{authorization-uuid}",
      "type": ["VerifiableCredential", "HCPAttestationAuthorization"],
      "issuer": "{issuer identifier}",
      "validFrom": "{date-time}",
      "validUntil": "{date-time}",
      "credentialSubject": {
        "id": "{client identifier}",
        "attests": { "categories": ["{category}"], "credentialTypes": ["{credential type}"] }
      },
      "credentialStatus": { },
      "proof": { }
    }

- The client presents the authorization in its registration metadata, as `hcp_attestation_authorizations`, a list of credentials, or with a write. The provider verifies it as it verifies a content credential, with its securing mechanism and status ([14.5](#145-securing-credentials), [14.6](#146-ingest), [14.7](#147-credential-status)), and holds it.
- An `issuer-attested` write under it is accepted only where the authorization is valid and not revoked or suspended, its `credentialSubject.id` is the writing client, the entry's categories are among `attests.categories`, and, where the entry carries a credential, its type is among `attests.credentialTypes` and its issuer is the authorization's issuer. Any other is refused with not authorized ([5.5](#55-errors)).
- The provider records `assertedBy.via` with `kind` `authorization-credential` and the authorization's `id`, and `assertedBy.assurance` `authenticated` ([3.6](#36-asserter-assurance)). Where the written entry's content is itself a credential that passes validation, it is recorded as `cryptographically-verified`, as any other ([14.6](#146-ingest)).
- When the authorization is revoked, suspended or expires, the provider refuses new writes under it and changes nothing already written ([3.7](#37-statements-attributed-to-the-context-subject)).
- An HCP Provider that does not conform to this profile cannot verify an attestation authorization. It may accept a client only under a recorded arrangement, recorded as `unverified` ([3.7](#37-statements-attributed-to-the-context-subject)).

This attestation authorization does not authorize issuer policy inspection or direct updates to existing-version rules ([5.2.9](#529-issuer-policy-access)). Portable policy delegation is later work ([P1.4](path-to-v2-final.md#p14-later)); previously issued credentials acquire no such power.
# 15. Memory Manager Profile

## 15.1 Scope

Core defines what happens when two entries conflict through a freshly asserted `contradicts` relationship ([4.2.3](#423-relationships), [4.7](#47-conflicts)); imported historical links alone do not establish a new unresolved conflict ([5.4.3](#543-import)). This profile defines how an HCP Provider finds conflicts itself. It is identified as https://hcp.example/spec/profiles/memory-manager/2.0 ([1.7](#17-conformance-identifiers)). An HCP Provider that accepts `model-inferred` entries MUST conform to it ([4.7](#47-conflicts)); an HCP Provider that accepts none need not.

v1's matching rule — two entries with the same category and the same normalized dimension conflict — is removed. Two entries can address the same dimension without contradicting each other, and genuinely contradictory entries can carry different dimensions. A provider never selects a replacement merely because it detects a conflict. Explicit replacement requires an authorized superseding create or revise ([4.2.6](#426-use-policy-and-permitted-purposes), [4.7](#47-conflicts)). It may propose a resolution ([4.7.4](#474-proposals)).

## 15.2 Candidates

A candidate conflict is between a `model-inferred` entry and an entry that is `person-declared`, `issuer-attested`, or `model-inferred`, where each of the two is `active` or `conflicted`: the pairs whose conflicts change status ([4.7](#47-conflicts)). Conflicted entries are included so that a contradiction is recorded when it is written, rather than missed until a quarantined entry returns to `active`. Detection is symmetric and MUST be evaluated on every write, whichever of the two is written second. Under end-to-end encrypted storage, it is evaluated within the Context Subject's trust domain ([4.8](#48-encrypted-storage)).

- The HCP Provider MUST apply a detection method — structural comparison, term overlap, semantic judgment, or any other — and MUST declare it in its discovery document as `conflict_detection` ([19](#19-discovery-document)). The set of values is open. Where the method uses a model another organization operates, 3.2.4 applies.
- Where the method finds that the two entries cannot both be true, the HCP Provider MUST record a `contradicts` relationship between them ([4.2.3](#423-relationships)), with `assertedBy` naming the provider in the role `hcp-provider` ([3.9](#39-audit-participants)).
- `classification.dimension` is a hint. A method MAY use it, but two entries MUST NOT be found to conflict on the basis of sharing a dimension alone. Before comparing two dimensions, a provider SHOULD normalize each: trim surrounding whitespace, lowercase, and collapse internal whitespace to a single underscore. A dimension that is a URI is not normalized; it is compared as an exact string ([4.2](#42-entry)). No dimension vocabulary is registered ([4.2](#42-entry), [P1](path-to-v2-final.md#p1-roadmap)).
- Pairs with no `model-inferred` entry — `person-declared` and `issuer-attested`, or two of either — change no status, and a provider MAY detect them ([4.7](#47-conflicts)).
- Where the provider detects a conflict, it MAY propose a resolution ([4.7.4](#474-proposals)).

Which entry is set to `conflicted` once a conflict is asserted depends on standing, and is defined in Core ([4.7.1](#471-standing), [4.7.2](#472-consequences)). Under v1 the `user-declared` entry always prevailed; under v2 an `unverified` `person-declared` entry does not, and both entries are quarantined until the Context Subject resolves the conflict ([3.7](#37-statements-attributed-to-the-context-subject)).

## 15.3 Re-evaluation

Detection runs on every write, including a revision. Where a revision of an entry in a conflict means the method no longer finds the conflict, the HCP Provider removes the `contradicts` relationship it asserted, and the resolution rule in 4.7.3 applies: only an entry currently quarantined by that conflict may return to `active`, subject to other unresolved conflicts and lifecycle precedence; a deprecated target is not reactivated, and a `conflict.resolved` event is appended, with the transition `ended`, or `superseded` where the revision is the Context Subject's act of resolving the conflict ([4.7.3](#473-resolution)).

**Return to active status.** An entry can become `active` without being written to: the Context Subject accepts it, the other entry in its conflict is rejected, withdrawn or revised ([4.7.3](#473-resolution)), or the suspension of its credential is lifted ([4.2.4](#424-status)). By whatever route an entry becomes `active`, the HCP Provider MUST evaluate it against its candidates ([15.2](#152-candidates)) before disclosing it to a Context Client. Until the evaluation is complete, including after a restart, the provider MUST NOT disclose it. A contradiction found is recorded, and its consequences follow ([4.7.2](#472-consequences)), as for one found on a write.

**What evaluation leaves alone.**

- A conflict that is already recorded and unresolved is not recorded a second time. Where a Context Client asserted it and the provider's method now finds it as well, the consequences in 4.7.2 for a conflict the provider found apply.
- Where the Context Subject has kept both entries, or accepted one over the other, evaluation MUST NOT reopen the conflict between them until either is revised. The person may still change their mind ([4.7.3](#473-resolution)).
- An entry is not newer because it was evaluated, or returned to `active`, later than another. Where the order of two entries from the same asserter matters, as when a proposal weighs `recency` ([4.7.4](#474-proposals)), it is the order of their `assertedAt` ([3.5](#35-provenance-layers)).
# 16. Health and Education Context Profiles

## 16.1 Scope

This section defines two profiles:

| Profile | Identifier | Category |
|----------------------------|-------------------------------------------------------------|--------------------------------|
| Health Context Profile | https://hcp.example/spec/profiles/health-context/2.0 | `health_context` |
| Education Context Profile | https://hcp.example/spec/profiles/education-context/2.0 | `education_learner_profile` |

- An HCP Provider that accepts `issuer-attested` entries in `health_context` MUST conform to the Health Context Profile. One that accepts `issuer-attested` entries in `education_learner_profile` MUST conform to the Education Context Profile ([18.1](#181-claims)).
- Each profile requires the VC Evidence Profile ([14](#14-vc-evidence-profile)). An implementation claiming either lists the VC Evidence Profile as well.
- An HCP Provider that accepts only `person-declared` and `model-inferred` entries in a category need not claim its profile, and MAY claim it.

## 16.2 Health Context Profile

An implementation conforming to this profile MUST treat all entries in `health_context` as high-sensitivity regardless of content.

Because `health_context` is high-sensitivity, a copy disclosed from it is usable for at most 24 hours ([7.6](#76-use-until)). That is sensitivity's first normative effect, and it is in Core.

Access tokens issued under a grant whose scopes include `health_context` SHOULD NOT have a lifetime exceeding 1 hour, the default in 13.4.

Except where an issuer writes for itself ([16.5](#165-when-an-issuer-writes-for-itself)), an `issuer-attested` entry in `health_context` MUST carry a credential, as its content or in support of it ([4.2.2](#422-evidence)), and at least one credential it carries MUST pass verification at ingest ([14.6](#146-ingest)). A write that does not is rejected: with invalid request where it carries no credential, and with credential invalid where none passes. Entries the Context Subject declared, and `model-inferred` entries, are unaffected.

The implementation's `credential_status_interval` MUST NOT exceed 1 hour ([14.7](#147-credential-status), [19](#19-discovery-document)).

A `model-inferred` entry in `health_context` MUST NOT be disclosed to a Context Client unless the most recent confirmation record on its current version is `confirmed` ([3.8](#38-confirmation)). Until the Context Subject confirms it, a query does not return it and a get entry by `ref` fails with not authorized, as for an entry that does not exist ([4.2.4](#424-status)). A rejected one is never disclosed. The implementation SHOULD offer the Context Subject a way to review unconfirmed health inferences through a Management Client. An unconfirmed inference about a person's health is new health information about them, which they may never have disclosed, and a wrong one can shape care.

Deployment practice for health pilots, including the reasons for shorter token lifetimes and the custody of documents received before a grant, is in the health guide ([G3](guides.md#g3-health-guide)).

## 16.3 How v1's Commitment Is Met

v1 committed that VC-Extended conformance — now the VC Evidence Profile ([14](#14-vc-evidence-profile)) — would be required for health and education pilots at v2. It is met as follows:

- The claims the commitment is about are institutional ones: a clinician's assessment, an assessing platform's record of mastery. Under these profiles each such claim carries a credential its issuer signed, which the provider verifies and whose status it keeps ([14.6](#146-ingest), [14.7](#147-credential-status)). There is one exception: an issuer that submits its own statement, and that the provider has authenticated, need not sign it ([16.5](#165-when-an-issuer-writes-for-itself)). A small clinic or school may have no means to issue credentials, and the entry's assurance shows a client that the claim is unsigned.
- A provider that holds institutional health or education claims claims the profile for that category, and with it the VC Evidence Profile ([16.1](#161-scope)).
- A person's own statements and a model's inferences are not required to carry a credential. Requiring one would put a signature requirement on what a person says about themselves.

## 16.4 Education Context Profile

This profile adds rules for implementations holding institutional education context. It is identified as https://hcp.example/spec/profiles/education-context/2.0 ([1.7](#17-conformance-identifiers)).

An implementation conforming to this profile:

- MUST conform to the VC Evidence Profile ([14](#14-vc-evidence-profile)).
- MUST verify credentials secured with `ecdsa-sd-2023` as well as `eddsa-rdfc-2022` ([14.5](#145-securing-credentials)), the two cryptosuites Open Badges 3.0 verifiers support.
- MUST support the Open Badges 3.0 context for education entries.
- MUST check credential status under 14.7, including the Bitstring Status List entries Open Badges 3.0 credentials carry.

Except where an issuer writes for itself ([16.5](#165-when-an-issuer-writes-for-itself)), an `issuer-attested` entry in `education_learner_profile` MUST carry a credential, as its content or in support of it ([4.2.2](#422-evidence)), and at least one credential it carries MUST pass verification at ingest ([14.6](#146-ingest)). A write that does not is rejected: with invalid request where it carries no credential, and with credential invalid where none passes. Entries the learner declared, and `model-inferred` entries, are unaffected.

For credentials intended to be verified outside the deployment that issues them, the embedded Data Integrity mechanism has the broadest support among current wallets and verifiers, and 1EdTech notes that less common proof mechanisms may not be accepted everywhere ([G2](guides.md#g2-education-guide)).

## 16.5 When an Issuer Writes for Itself

An `issuer-attested` entry in `health_context` or `education_learner_profile` need not carry a credential where the issuer itself submits it under its own credentials, and the provider records `assertedBy.assurance` as `authenticated` on that basis ([3.6](#36-asserter-assurance)). The provider has then established who the issuer is directly, and a signature checked only by that same provider would add nothing to it.

- An issuer may act through its staff, such as a nurse or a teacher, including in a client the Provider Operator runs. The issuer is submitting for itself only where the provider has authenticated the member of staff, and has established that the issuer authorized their account to record on its behalf. `assertedBy.id` names the issuer, not the member of staff or the Provider Operator.
- The exception does not reach a client that writes for an issuer under an attestation authorization or a recorded arrangement, which `assertedBy.via` records ([3.7](#37-statements-attributed-to-the-context-subject)). Its entry carries a credential.
- An entry that does carry credentials still needs one that passes, whoever submits it ([16.2](#162-health-context-profile), [16.4](#164-education-context-profile)).
- An import does not reject an entry for want of a credential where the export records it as `authenticated` with no `assertedBy.via`. As for any import, that assurance remains the exporting provider's record and gives no standing here ([5.4.3](#543-import)).

An issuer SHOULD nevertheless issue a credential for a record of achievement the learner may need to show elsewhere, such as a badge, a certificate or a completed course. Another school or an employer can verify a credential itself, and has no reason to rely on the provider that recorded an unsigned entry.

Nobody but the recording provider can check an unsigned entry. A Context Client sees that it is not signed: its `standing.assurance` is `authenticated`, not `cryptographically-verified` ([7.4](#74-disclosures-to-context-clients)).
# 17. Delegated Authorization Profile

## 17.1 Scope

This profile defines how a person other than the Context Subject acts as Authorizing Principal for them: a parent or guardian for a minor, a guardian or attorney-in-fact for an adult, a caregiver. It is identified as https://hcp.example/spec/profiles/delegated-authorization/2.0 ([1.7](#17-conformance-identifiers)). An implementation that issues a grant whose Authorizing Principal is not the Context Subject MUST conform to it ([3.3](#33-co-location-and-delegation), [18.1](#181-claims)).

- A delegate is a natural person. An organization — a school, a clinic, an employer — is never an Authorizing Principal. It acts through HCP Clients under a grant that the Context Subject, or a delegate, authorized.
- A delegate may delegate further only as 17.10 sets out: one level, to a natural person, where their own delegation allows it. A delegate who wants a service to have access, such as a tutoring service, authorizes a grant to it. That is not a delegation, and needs none.
- The Context Subject is always the person the entries describe ([3.2.1](#321-context-subject)). A delegation changes who may authorize grants for them, not whose context it is.

It absorbs v1 §7.3, multi-party and guardian consent.

## 17.2 Delegations

A delegation records one person's authority to act as Authorizing Principal for the Context Subject. The Authorization Service establishes it, and the HCP Provider holds its record as it holds grants ([6.1.5](#615-grant-representation)).

**Template: a delegation, as the HCP Provider records it**

    {
      "delegationId": "urn:uuid:{delegation-uuid}",
      "subject": { "id": "{subject identifier}" },
      "delegate": { "id": "{identifier}", "name": "{name the person can recognize}" },
      "relationship": "parent-or-guardian | legal-guardian | attorney-in-fact | caregiver | {URI}",
      "basis": {
        "method": "appointed | attested | evidence | delegated | unspecified",
        "description": "{what the authority rests on, shown to the person}",
        "parent": "{delegation id, for a sub-delegation}",
        "evidence": [ ],
        "covers": ["{high-sensitivity category}"],
        "establishedBy": "{authorization-service-identifier}",
        "establishedAt": "{date-time}"
      },
      "scope": {
        "categories": ["{category}"],
        "actions": ["read | write"]
      },
      "term": { "endsAt": "{date-time | null}", "atMajority": true },
      "mayDelegate": false,
      "ended": { "at": "{date-time}", "reason": "majority | expiry | basis-ended | relinquished | ended-by-subject | parent-ended | ended-by-delegate" }
    }

| Member | Rule |
|----------------|------------------------------------------------------------------|
| `delegationId` | Stable for the life of the delegation. Named by every grant issued under it ([17.4](#174-scope-and-grants-under-a-delegation)) and by audit events ([8.2](#82-log-entry-structure)). |
| `subject` | The Context Subject |
| `delegate` | The delegate: a natural person, with a name the Context Subject can recognize |
| `relationship` | The delegate's relationship to the Context Subject. The registered values are listed in A.1; any other is an absolute URI. It confers nothing by itself: what the delegate may do is set by `scope`. |
| `basis` | What the authority rests on, and how the Authorization Service established it ([17.3](#173-basis-of-authority)) |
| `scope` | The categories and actions the delegate may authorize ([17.4](#174-scope-and-grants-under-a-delegation)) |
| `term` | When the delegation ends: at `endsAt`, and at the Context Subject's age of majority where `atMajority` is true. The Authorization Service determines the age of majority under the law that applies. `endsAt` is null where no end is known. |
| `mayDelegate` | True where the delegate may appoint a sub-delegate ([17.10](#1710-sub-delegation)). Absent means false. Recorded by the Authorization Service when it establishes the delegation, as part of what the basis grants; for an `appointed` delegation, the Context Subject decides. |
| `ended` | Absent while the delegation holds. Set when it ends, with the reason ([17.6](#176-ending-a-delegation)). |

- The Authorization Service establishes a delegation and records `basis`. The HCP Provider MUST NOT take `basis`, `scope`, `term` or `mayDelegate` from a request by an HCP Client. It appends a `delegation.established` event when it records a delegation ([8.1](#81-required-log-events)).
- `relationship` on a delegation is distinct from `subject.relationship` on an entry, which stays reserved and uninterpreted ([11.3](#113-relationship)).
- The Context Subject and the delegate can each read the delegation, through a Management Client ([18.4](#184-person-facing-capabilities)). So can the delegate who appointed them, where it is a sub-delegation ([17.10](#1710-sub-delegation)). Neither may change it; a change is a new delegation.

## 17.3 Basis of Authority

| `basis.method` | Meaning |
|-------------------|------------------------------------------------------------------|
| `appointed` | The Context Subject appointed the delegate themselves, at the Authorization Service, through a Management Client acting for them. The Context Subject can end the delegation at any time ([17.6](#176-ending-a-delegation)) |
| `attested` | The Authorization Service established the relationship by means outside HCP — an account relationship, an enrollment process, an identity check — and attests it |
| `evidence` | Evidence was presented and is recorded in `basis.evidence`: a credential of guardianship, a court order, a power of attorney, an enrollment record |
| `delegated` | A delegate appointed the delegate, under a delegation whose `mayDelegate` is true. `basis.parent` names that delegation ([17.10](#1710-sub-delegation)) |
| `unspecified` | The basis is not known. Used only for a delegation converted from v1 ([17.8](#178-grants-carried-over-from-v1)) |

- Evidence that is a Verifiable Credential is held whole, as an evidence item is ([4.2.2](#422-evidence)). Where the implementation conforms to the VC Evidence Profile, it is verified and its status kept as for a supporting credential ([14.8](#148-supporting-credentials)).
- The basis records how authority was established. It does not require strong evidence, and it is not a judgment of the delegate's fitness to hold the authority, which belongs to the law and the deployment.
- A basis that was not established MUST NOT be recorded as established, and an `unspecified` basis MUST NOT be presented to anyone as `attested` ([3.11](#311-actor-invariants), invariant 15).
- The Context Subject and the delegate are shown `relationship`, `basis.method` and `basis.description`.

## 17.4 Scope and Grants Under a Delegation

**Scope.** A delegation's scope lists the categories and actions the delegate may authorize. It names each category; there is no wildcard.

- A high-sensitivity category ([4.5](#45-category-vocabulary)), and any custom category whatever sensitivity is declared for it, MAY be in scope only where it is listed in `basis.covers`, recording that the basis extends to it. A parent's authority over a minor's learning context does not by itself extend to their `health_context`.
- A grant authorized by the delegate MUST NOT reach a category or action outside the delegation's scope, or one a standing rule denies ([6.3](#63-standing-rules)). A request for one is refused at issuance. A delegate may set standing rules within the delegation's scope, which the Context Subject can remove ([6.3](#63-standing-rules)).
- All delegated governance reaches only entries within scope. Entry-level governance ([5.4](#54-governance-operations)) and whole-entry management inspection/export require every current category of each affected entry within scope. This includes principal policy access, where a delegate widens a rule only back to a value it found and removes only a rule it added ([5.4.4](#544-principal-policy-access)), confirmation/rejection and recategorization; recategorization also requires every resulting category within scope. Check before guards, comparisons or disclosure, ordered with concurrent category changes. Insufficient scope is opaque not authorized, without identifying excluded categories.
- Authority covers every required effect on other entries, including deprecation, quarantine, reactivation and changes to conflict state or relationships. If any such effect is out of scope, reject the whole governance act before any mutation. Import applies this rule per incoming entry, including mandatory conflict detection, and checks incoming, mapped and already-held categories before comparisons ([5.4.3](#543-import)). It MUST NOT defer required import effects and relabel them independent provider activity to bypass scope.
- Delegated inspection/export omits out-of-scope entries and versions without revealing their existence. Within a visible entry, omit the complete relationship/proposal if its target or any entry named by its proposal is outside scope or its current scope cannot be established; do not merely remove its target identifier. Stored records remain unchanged. Audit views follow 17.7, including export's optional audit. These requirements do not change ordinary Context Client read rules or genuinely independent provider conflict detection.

**What a delegate's governance reaches.** For each governance operation, a delegate's call reaches only the following. Whatever it does not reach is withheld without revealing that it exists.

| Operation | What a delegate's call reaches |
|---|---|
| List grants ([9.4.6](#946-grants)) | Grants every one of whose categories is within scope, whoever authorized them. The events of grants the Context Subject authorized stay withheld ([17.7](#177-audit-access)). |
| List standing rules and directives ([9.4.14](#9414-standing-rules), [9.4.15](#9415-directives)) | Those whose `categories` are absent or all within scope. Any other is withheld whole, never trimmed. At issuance the delegate is told which categories a rule excludes ([6.1.6](#616-authorization-is-distinct-from-authentication)). |
| Change an entry's categories ([4.5](#45-category-vocabulary)) | Entries whose current categories, and whose resulting categories, are all within scope. Otherwise not authorized. |
| Principal policy ([5.4.4](#544-principal-policy-access)) | Entries whose current categories are all within scope. The delegate narrows any such rule. It widens a rule only back to a value it found, and removes only a rule it added. |
| Disclosure summary ([8.6](#86-disclosure-summary)) | While the delegation holds, a summary computed only from the grants the delegate and its sub-delegates authorized. A former delegate has no summary, and reads the record of the grants it authorized through the audit log ([17.7](#177-audit-access)). |
| Export ([5.4.1](#541-export)) | Entries and versions, including superseded versions, whose own categories are all within scope. |
| Import ([5.4.3](#543-import)) | Entries as set out above. Standing rules and directives only where the delegate could have set them: each naming `categories`, all within scope. They are recorded as set by the delegate. The rest are not applied, and the import result reports each ([5.4.3](#543-import)). |

**Grants.** A grant authorized by a delegate is an ordinary grant ([6.1.5](#615-grant-representation)), with these differences:

**Template: the grant's `authorizingPrincipal` member under a delegation**

    "authorizingPrincipal": {
      "id": "{identifier of the delegate, specific to the HCP Client}",
      "delegation": "urn:uuid:{delegation-uuid}"
    }

- `authorizingPrincipal` identifies the delegate, by an identifier specific to the HCP Client, and `delegation` names the delegation. Where the Context Subject authorizes a grant themselves, `delegation` is absent.
- Before the approving act ([6.1.6](#616-authorization-is-distinct-from-authentication)), the delegate MUST also be told that they are authorizing on the Context Subject's behalf, and when the delegation ends.
- A temporary grant's `expiresAt` MUST NOT be later than the delegation's `term.endsAt`. Every grant under a delegation ends when the delegation ends ([17.6](#176-ending-a-delegation)).
- The `grant.issued` event names the delegation ([8.2](#82-log-entry-structure)).
- A Context Client reading its own grant ([5.2.6](#526-read-own-grant)) is not shown `delegation`. The delegation's identifier is the same in every grant made under it, and showing it would let two clients link the person.

## 17.5 The Context Subject's Override

- The Context Subject MUST be able to revoke any grant made for them, including every grant a delegate authorized, at any time, through a Management Client or the person-facing capabilities required by 18. Revocation by the Context Subject MUST NOT be conditioned on the delegate's agreement, and is never rate limited ([6.2.1](#621-revocation-by-the-authorizing-principal)).
- The delegate is told of the revocation. A new grant for the same client is a new approving act, recorded as `grant.issued`, and the Context Subject sees it.
- A delegate MAY revoke any grant within the delegation's scope.
- Where the delegation's `basis.method` is `appointed`, the Context Subject MUST be able to end the delegation itself at any time, through a Management Client ([17.6](#176-ending-a-delegation)). A delegation resting on any other basis — a court order, a parent's authority, an attested relationship — is ended only as 17.6 sets out, though its grants can always be revoked.
- Whether the Context Subject may also authorize grants while a delegation holds, and from what age, is set by the deployment under the law that applies to it. A grant the Context Subject authorizes is a Core grant, whether or not a delegation holds.
- The Context Subject MUST be able to read their whole audit log at any time ([8.3](#83-access-to-the-audit-log)).

## 17.6 Ending a Delegation

A delegation ends:

- at `term.endsAt` (reason `expiry`), or at the age of majority where `term.atMajority` is true (reason `majority`);
- when the Authorization Service records that the basis has ended (reason `basis-ended`);
- when the delegate relinquishes it, through a Management Client (reason `relinquished`); or
- where its basis is `appointed`, or it is a sub-delegation whose parent's basis is `appointed`, when the Context Subject ends it, through a Management Client (reason `ended-by-subject`) ([17.5](#175-the-context-subjects-override), [17.10](#1710-sub-delegation));
- for a sub-delegation, when the delegation it came from ends (reason `parent-ended`), or when the delegate who made it ends it (reason `ended-by-delegate`) ([17.10](#1710-sub-delegation)).

When a delegation ends:

- Every grant authorized under it ends at that moment. Its `status` becomes `expired`, and the HCP Provider appends `grant.expired` with reason `delegation-ended` ([8.2](#82-log-entry-structure)). Invalidation and notification follow 6.2.2–6.2.4, as for a revocation; the notice carries `reason` `delegation-ended` ([9.9](#99-revocation-notification-delivery)).
- The HCP Provider appends a `delegation.ended` event, and sets `ended`. Ending a delegation that has already ended changes nothing, and appends no second event.
- Entries written under the delegation's grants are unaffected. They are the Context Subject's, and their provenance shows the grant under which each was written ([3.5](#35-provenance-layers)).
- No grant carries over. The Context Subject authorizes any access they want to continue.

**At the age of majority.** Where a delegation ends for the reason `majority`, the HCP Provider MUST show the person, the first time they use a Management Client afterwards, a summary of the delegated period: the delegate, the grants made, and for each the client, its Client Operator, the categories, the purposes and the period, from the disclosure summary ([8.6](#86-disclosure-summary)). The summary says that the former delegate can read the record of the grants they authorized ([17.7](#177-audit-access)).

## 17.7 Audit Access

| Party | Reads |
|-------------------------------|------------------------------------------------------------------|
| The Context Subject | The whole audit log, at any time ([8.3](#83-access-to-the-audit-log)) |
| A delegate, while the delegation holds | Every event of a grant they authorized, and of a governance operation performed for them, and the same for any sub-delegate they appointed ([17.10](#1710-sub-delegation)). Not the events of grants the Context Subject authorized |
| A former delegate | The events of grants they authorized: issued, revoked, and expired, and the reads and writes made under them. Each uses the former-delegate summary below: event type, time, grant client and Client Operator where the historical binding is available, category, and recorded purpose. Never an event in a category outside the delegation's scope |
| Anyone else | Nothing |

- An active delegate's audit view MUST NOT disclose entry details outside their current scope, including peers referenced by relationships, proposals or replacement-target lists. For an otherwise-entitled event that refers to any such entry, or whose current entry scope cannot be established, return only `eventType`, `timestamp`, `participants` containing `initiator` (exactly `role` and `id`) and, if recorded, `clientOperator` (exactly `id`), in-scope `categories`, and recorded `purpose`. It preserves the actual initiator, including an Authorization Service or provider where applicable ([3.9](#39-audit-participants)).
- A former delegate receives only the events allowed by the table, omitting an event if any of its categories is outside the ended delegation's scope or its entitlement/scope cannot be established. The active-delegate fallback does not widen this access. Each former-delegate summary contains only `eventType`, `timestamp`, `client` with exactly `id` and `operator` (exactly `id`), authorized `categories`, and recorded `purpose`. The client and operator come from the event-time grant binding: for grant issuance, revocation or expiry they identify the grant's client, not the Authorization Service, provider or Management Client that initiated the event. For reads/writes they identify the acting grant's client. Providers MUST retain that binding for newly recorded events for as long as this audit access lasts. If it cannot be established from retained older history, omit `client`; do not invent it from the initiator or a current binding. This is an exception for incomplete older history, not permission to omit the binding on new events.
- Both summary forms are closed, including their nested identity objects. They omit all other members, including `eventId`, `entryId`, `relatedEntryId`, `disclosed`, `purposeDescription` and the entire `data`; the former-delegate form also omits `participants`. Preserve null or absence of `purpose` when that is what the event records, without inventing an operation purpose. Summaries are authorized read/export projections ([8.2](#82-log-entry-structure)), never newly recorded events; the stored event is unchanged.
- A former delegate's access lasts as long as the audit log is kept ([8.4](#84-durability)). It exists because a person who consented on someone else's behalf stays accountable for what they approved.
- The Context Subject cannot end a former delegate's access, and MUST be told that it exists, in the summary at the age of majority and wherever their audit log is presented.
- A delegate's or former delegate's read of the log is a governance operation ([5.4](#54-governance-operations)), performed through a Management Client acting for them.

## 17.8 Grants Carried Over from v1

v1 required `grantor` to be recorded where the party authorizing a grant was not its subject. An HCP Provider that continues such a grant under v2 converts it:

- A delegation is created with `delegate` set from `grantor`, `basis.method` `unspecified`, `scope` set to the categories and actions of the grants converted, and `term.endsAt` null unless the provider knows an end.
- Each grant is converted with `authorizingPrincipal` identifying the delegate and naming that delegation. Its expiry is unchanged.
- The converted delegation authorizes no new grant. A new grant needs a delegation established under 17.2.
- The Context Subject is shown each converted delegation and its grants, with its basis as unspecified, through a Management Client.
- Nothing is upgraded: an `unspecified` basis remains so until a new delegation replaces it ([3.11](#311-actor-invariants), invariant 15).

## 17.9 Why in the Protocol (Informative)

Learning Economy Foundation reviewers observed during v1 review that guardian consent can be handled in the wallet or holder application rather than in the protocol between them, and for v1 that is what was required. What the application layer cannot do is make a guardian-approved act legible in the person's own audit log, or carry the relationship when a person moves from one HCP instance to another. Those two properties are why v2 takes the question up rather than leaving it at the application layer permanently.

## 17.10 Sub-delegation

A delegate whose delegation has `mayDelegate` true MAY appoint a sub-delegate: a parent who asks a grandparent to look after a child's learning context while they travel, for instance. The delegate appoints them at the Authorization Service, through a Management Client acting for the delegate. The result is a delegation like any other ([17.2](#172-delegations)), with these limits:

- `basis.method` is `delegated`, and `basis.parent` names the delegation it came from. Its `delegate` is a natural person.
- Its `scope` is within the parent's scope, its `term.endsAt` is no later than the parent's, and it ends at the age of majority wherever the parent does.
- Its `mayDelegate` is false. A sub-delegate cannot delegate further.
- It ends when the parent ends (reason `parent-ended`), and the delegate who appointed it may end it at any time (reason `ended-by-delegate`). The Context Subject may end it wherever they may end the parent ([17.5](#175-the-context-subjects-override)).
- The Context Subject's override reaches every grant a sub-delegate authorizes ([17.5](#175-the-context-subjects-override)), and so does the revocation of the delegate who appointed them.
- It appears among the Context Subject's delegations and in their audit log ([8.3](#83-access-to-the-audit-log)). The Management Client SHOULD notify the Context Subject when one is made.
- A delegate stays accountable for the sub-delegates they appoint: they read the events of their grants ([17.7](#177-audit-access)).

Further levels of delegation are later work ([P1.4](path-to-v2-final.md#p14-later)).
# Part IV — Conformance

This Part states how an implementation claims conformance ([18](#18-conformance-claims-and-packages)), how it describes itself ([19](#19-discovery-document)), and how its claims are tested ([20](#20-conformance-testing)). Its requirements apply to every implementation that makes a claim. The Part has no conformance identifier of its own and is not itself claimed ([1.1](#11-parts)).

# 18. Conformance Claims and Packages

## 18.1 Claims

An implementation states what it conforms to as a `conformsTo` list of conformance identifiers ([1.7](#17-conformance-identifiers)) in its discovery document ([19](#19-discovery-document)).

- An implementation claiming any HCP conformance MUST list Core, and MUST list every binding and every profile it claims.
- An implementation MUST NOT list an identifier unless it satisfies every requirement of that Part. A binding or profile is claimed whole.
- An implementation that accepts `model-inferred` entries MUST list the Memory Manager Profile ([4.7](#47-conflicts)). One that does not list it refuses a `model-inferred` write with invalid request ([5.5](#55-errors)).
- An implementation that accepts `issuer-attested` entries in `health_context` MUST list the Health Context Profile, and one that accepts them in `education_learner_profile` MUST list the Education Context Profile. Either requires listing the VC Evidence Profile ([16.1](#161-scope)).
- An implementation that issues a grant whose Authorizing Principal is not the Context Subject MUST list the Delegated Authorization Profile ([17.1](#171-scope)).

An implementation that does not yet meet every requirement of Core claims nothing. It can describe itself as in development instead ([19.5](#195-implementations-in-development)).

The `conformsTo` list is authoritative. A client determines what an implementation supports from that list, whatever is claimed for the implementation elsewhere ([12.2](#122-requirements)).

In this draft a claim is made for an HCP Provider, together with the Authorization Service where the two are deployed together ([3.2.5](#325-authorization-service)), with one exception. An HCP Client MAY claim to follow directives ([6.4](#64-directives)), with the client conformance identifier in 1.7, declared at registration and recorded on its grants ([6.1.5](#615-grant-representation)). It is the only client claim in this draft. Requirements this specification places on HCP Clients, such as the actor invariants ([3.11](#311-actor-invariants)) and onward disclosure ([3.12](#312-onward-disclosure)), apply to every client wherever they are stated, whether or not it makes a claim. A governance attestation ([6.5](#65-governance-attestations)) is not a conformance claim: it states that an operator is bound under a scheme, not that its client meets a Part of this specification. Further client claims, and attestation of them, are later work ([P1.4](path-to-v2-final.md#p14-later)).

## 18.2 Packages

A package names a combination of Parts that implementations commonly claim. A package has no identifier of its own: an implementation claims a package by listing every identifier the package comprises.

| Package | Lists in `conformsTo` | Bindings | v1 equivalent |
|-----------------|------------------------------------------------------|------------------------------------------|----------------|
| First-Party | Core, General Context, First-Party Authorization, and each binding exposed | Either or both; MCP over either transport | Core |
| Provider Interop | Core, General Context, HTTP Binding, OAuth Interop | HTTP required; MCP permitted | Interop |
| Agent Interop | Everything Provider Interop lists, and the MCP Binding | HTTP, and MCP over Streamable HTTP | None |
| VC Evidence | The VC Evidence Profile, added to any package above | As for that package | VC-Extended |

- **First-Party.** For an implementation whose HCP Clients are all operated by its own Provider Operator ([12.1](#121-scope)). Grants are obtained under the First-Party Authorization Profile ([12](#12-first-party-authorization-profile)), and the implementation may expose any one binding or both.
- **Provider Interop.** The common provider baseline. The HTTP Binding carries both the context and the governance planes ([1.6](#16-context-plane-and-governance-plane)), and grants are obtained under the OAuth Interop Profile ([13](#13-oauth-interop-profile)).
- **Agent Interop.** Provider Interop with agent-native access added. The MCP Binding runs over Streamable HTTP, with MCP's authorization mapped onto the OAuth Interop Profile ([10.1](#101-scope), [13.5](#135-mcp-authorization)). MCP over stdio does not qualify ([10.1](#101-scope)).
- **VC Evidence.** Adds entries whose content is a credential to any package ([14](#14-vc-evidence-profile)).

The Memory Manager Profile ([15](#15-memory-manager-profile)), the Health and Education Context Profiles ([16](#16-health-and-education-context-profiles)), and the Delegated Authorization Profile ([17](#17-delegated-authorization-profile)) are added to any package where they apply ([18.1](#181-claims)). Each of the Health and Education Context Profiles brings the VC Evidence Profile with it.

## 18.3 When Provider Interop Is Required

An implementation that accepts, or holds itself out as accepting, authorization requests from any HCP Client whose Client Operator is not its own Provider Operator MUST claim the Provider Interop package.

It follows that:

- The HTTP Binding is required of every implementation that accepts HCP Clients operated by others. An implementation whose only binding is MCP accepts first-party clients only.
- An implementation claiming the First-Party Authorization Profile cannot claim Provider Interop or Agent Interop ([12.2](#122-requirements)).

Under v1, an implementation accepting outside clients over MCP alone could claim Interop. Under this draft it cannot.

## 18.4 Person-Facing Capabilities

Each capability below MUST be available through at least one modality the implementation supports. These are capabilities, not interface requirements; natural language is a conformant modality ([18.5](#185-natural-language-access-in-llm-mediated-contexts)).

- The Context Subject can enumerate all stored entries, including those whose `record.status` is `conflicted`.
- The Context Subject can correct their context through authorized content writes ([3.8](#38-confirmation), [4.2.6](#426-use-policy-and-permitted-purposes)). A correction to an issuer-attested entry is a separate person-declared assertion; it does not rewrite the issuer's attestation. The Context Subject can delete any entry and can request hard deletion ([5.4.2](#542-hard-deletion)).
- The Context Subject can resolve a conflict by rejecting, accepting, or superseding an entry, or by keeping both where the conflict changed no status ([4.7.3](#473-resolution)), and can decline a proposal ([4.7.4](#474-proposals)).
- The Authorizing Principal can enumerate and revoke all active grants, represented per 6.1.5, with the approved purposes shown ([6.1.5.2](#6152-purposes)) and any narrowing reflected per 6.1.5.1.
- The Authorizing Principal can view the audit log ([8.3](#83-access-to-the-audit-log)), and the disclosure summary ([8.6](#86-disclosure-summary)).
- The Authorizing Principal is told when a revocation notification could not be delivered, and when the client's copies stop being usable ([6.2.4](#624-when-notification-fails)).
- The Authorizing Principal is told, before approving and at revocation, which client keeps copies under a declared legal obligation ([6.1.6](#616-authorization-is-distinct-from-authentication), [6.2.5](#625-copies-kept-under-a-legal-obligation)).
- The Context Subject can set and remove standing rules, and is told when one excludes a requested category ([6.3](#63-standing-rules)).
- The Authorizing Principal is told when a new version of the category registry narrows onward sharing on a grant ([4.5](#45-category-vocabulary)).
- Authorization interactions make temporary access the default outcome, and electing persistence requires a separate affirmative act ([6.1.4](#614-grant-distinction-temporary-vs-persistent)).
- Where a bounded audit durability window is declared, it is disclosed wherever the audit log is presented ([8.4](#84-durability)).
- Under the Delegated Authorization Profile: the Context Subject and each delegate can read the delegations that name them, and a delegate the sub-delegations they appointed ([17.2](#172-delegations)); the Context Subject can revoke any grant made for them ([17.5](#175-the-context-subjects-override)); the person is shown the summary of a delegated period at the age of majority ([17.6](#176-ending-a-delegation)), and is told wherever their audit log is presented that a former delegate can read part of it ([17.7](#177-audit-access)).

An implementation exposing the HTTP Binding MAY provide these capabilities through a Management Client over that binding. An implementation whose only binding is MCP, permitted under the First-Party package, provides them through its own person-facing interface ([1.6](#16-context-plane-and-governance-plane)).

## 18.5 Natural Language Access in LLM-Mediated Contexts

In contexts where an LLM is the primary interface — for example, an AI assistant through which a person manages their HCP instance — implementations MAY provide the person-facing capabilities ([18.4](#184-person-facing-capabilities)) through natural language interaction rather than a graphical interface.

This includes operations such as:

- Viewing stored entries (e.g., "show me what you know about my learning preferences")
- Correcting an entry (e.g., "that's wrong; I prefer worked examples, not videos")
- Deleting an entry (e.g., "forget what I said about my schedule constraints")
- Reviewing active grants (e.g., "which apps have access to my health context?")
- Revoking a grant (e.g., "remove access for the recipe app")

Requirements for natural language access:

- The underlying operations MUST map to the Core operations defined in 5 and the grant operations defined in 6.
- The audit log MUST capture these operations identically to their equivalents in a binding; the interface modality does not change the audit requirement.
- The implementation MUST confirm the action to the person in natural language before executing writes, updates, or deletions.
- The implementation MUST NOT execute irreversible operations (hard deletion, grant revocation) without explicit confirmation by the person in the same interaction.

Where the LLM-mediated interface is an HCP Client, it reaches governance operations as a Management Client over the HTTP Binding ([1.6](#16-context-plane-and-governance-plane)). The Management Client's credentials are held by the client, never by the model ([10.5](#105-who-holds-the-grant)), and a confirmation is the person's own act: a model's judgment that the person would agree does not satisfy it ([3.11](#311-actor-invariants), invariant 6).

HCP is a protocol, not a user experience pattern, and implementations are free to design elicitation and interaction flows appropriate to their context (Guides). This section establishes only that natural language is a conformant modality for the operations listed above, subject to the requirements stated here.
# 19. Discovery Document

## 19.1 Publication

Every implementation claiming HCP conformance MUST publish a discovery document, as JSON. An implementation in development MAY publish one that says so ([19.5](#195-implementations-in-development)).

- An implementation exposing the HTTP Binding publishes it at `/.well-known/hcp-configuration` relative to its base URL ([9.1](#91-scope)).
- An implementation whose only binding is MCP publishes it at an HTTPS URL, and names that URL in the `discovery` setting of its MCP extension ([10.2](#102-identifying-an-hcp-server)).

Where the `conformsTo` list in an MCP server's extension settings ([10.2](#102-identifying-an-hcp-server)) differs from the discovery document's, the discovery document governs.

Conformance identifiers in the document are compared as exact strings and need not resolve ([1.7](#17-conformance-identifiers)).

## 19.2 Example

**Response body: HCP Provider → any client (discovery, HTTP)**

    {
      "hcp_version": "2.0-draft-4",
      "provider": "{base-url}",
      "provider_operator": { "id": "{operator-identifier}", "name": "{organization name}" },
      "conformsTo": [
        "https://hcp.example/spec/core/2.0",
        "https://hcp.example/spec/bindings/http/2.0",
        "https://hcp.example/spec/bindings/mcp/2.0",
        "https://hcp.example/spec/profiles/general-context/2.0",
        "https://hcp.example/spec/profiles/oauth-interop/2.0",
        "https://hcp.example/spec/profiles/memory-manager/2.0",
        "https://hcp.example/spec/profiles/vc-evidence/2.0",
        "https://hcp.example/spec/profiles/delegated-authorization/2.0"
      ],
      "bindings": ["http", "mcp"],
      "protected_resource_metadata": "{base-url}/.well-known/oauth-protected-resource",
      "jwks_uri": "{base-url}/.well-known/jwks.json",
      "entries_endpoint": "{base-url}/v2/entries",
      "grants_endpoint": "{base-url}/v2/grants",
      "audit_endpoint": "{base-url}/v2/audit",
      "export_endpoint": "{base-url}/v2/export",
      "delegations_endpoint": "{base-url}/v2/delegations",
      "rules_endpoint": "{base-url}/v2/rules",
      "directives_endpoint": "{base-url}/v2/directives",
      "shares_endpoint": "{base-url}/v2/shares",
      "mcp_endpoint": "{base-url}/mcp",
      "supported_categories": [
        { "id": "general_preferences", "name": "General preferences",
          "description": "Communication style, formatting, language preferences",
          "sensitivity": "low", "registry": "2" },
        { "id": "https://clinic.example/categories/maternal-care", "name": "Maternal care",
          "description": "Antenatal and postnatal care plans and appointments",
          "sensitivity": "high", "definer": "https://clinic.example" }
      ],
      "category_registry": "2",
      "accepts_entry_schemas": ["https://hcp.example/spec/entry/2.0-draft-4"],
      "minimization_method": "semantic",
      "conflict_detection": "semantic",
      "audit_durability": {
        "default": "synchronous",
        "bounded": { "context.read": 5000 }
      },
      "audit_integrity": "hash-chained",
      "storage_encryption": "server",
      "pagination": { "audit": "cursor" },
      "problem_type_base": "https://hcp.example/problems/",
      "rate_limits": { "documentation_url": "{url}" },
      "vc_securing": {
        "issues": ["eddsa-rdfc-2022"],
        "verifies": ["eddsa-rdfc-2022", "ecdsa-sd-2023", "vc-jose-cose"]
      },
      "credential_status_interval": 3600
    }

The example is an Agent Interop implementation that also claims VC Evidence and the Delegated Authorization Profile, and that accepts `model-inferred` entries and so claims the Memory Manager Profile ([18.1](#181-claims), [18.2](#182-packages)).

## 19.3 Members

| Member | Presence | Meaning |
|--------------------------|----------------------------------------|----------------------------------------------------------|
| `hcp_version` | Required | The protocol version, `2.0-draft-4` for this draft. Every HTTP response carries it in the `HCP-Version` header ([9.3](#93-general-requirements)). |
| `provider` | Required | The HCP Provider's base URL. Named so that "issuer" refers only to a credential issuer ([3.2.6](#326-context-asserter)). |
| `provider_operator` | Required | The Provider Operator: an identifier and a name the person can recognize ([3.2.8](#328-client-operator-and-provider-operator)), and optionally `governance`, a list of its governance attestations ([6.5.7](#657-the-provider-operators-attestation)). `processors` names the operator of each model or similar service that another organization runs for the provider ([3.2.4](#324-hcp-provider)), each with an `id` and a `name` the person can recognize. It is required where the provider uses any; its absence states that it uses none. |
| `conformsTo` | Required | The conformance claims ([18.1](#181-claims)). Empty where `status` is `development`. |
| `status` | Present only in development | `development`, the only value: the provider makes no conformance claim ([19.5](#195-implementations-in-development)) |
| `implements` | Required with `status`; omitted otherwise | The operations a provider in development offers ([19.5](#195-implementations-in-development)) |
| `bindings` | Required | The bindings exposed: `http`, `mcp`, or both ([1.5](#15-bindings-and-transports)). Each binding listed here has its identifier in `conformsTo`, and each binding claimed there is listed here. A provider in development lists the bindings it is building on, and claims none ([19.5](#195-implementations-in-development)). |
| `protected_resource_metadata` | Required under the OAuth Interop Profile ([13](#13-oauth-interop-profile)) | The URL of the provider's OAuth 2.0 Protected Resource Metadata (RFC 9728), which names its Authorization Service ([13.5](#135-mcp-authorization)) |
| `entries_endpoint`, `grants_endpoint`, `audit_endpoint`, `export_endpoint` | Required where the HTTP Binding is exposed | The HTTP Binding's endpoints ([9.2](#92-endpoints)) |
| `mcp_endpoint` | Required where the MCP Binding runs over Streamable HTTP | The MCP endpoint ([10.1](#101-scope)) |
| `delegations_endpoint` | Required under the Delegated Authorization Profile where the HTTP Binding is exposed | The delegations endpoint ([9.4.13](#9413-delegations)) |
| `rules_endpoint` | Required where the HTTP Binding is exposed | The standing rules endpoint ([9.4.14](#9414-standing-rules)) |
| `directives_endpoint` | Required where the HTTP Binding is exposed | The directives endpoint ([9.4.15](#9415-directives)) |
| `shares_endpoint` | Required where the HTTP Binding is exposed and the implementation issues grants with `onwardSharing` | The onward-sharing endpoint ([9.4.16](#9416-onward-sharing)) |
| `jwks_uri` | Required | The JSON Web Key Set holding the keys that sign revocation notifications ([9.9](#99-revocation-notification-delivery)) |
| `supported_categories` | Required | The categories the implementation holds, registered and custom, each with `id`, `name`, `description`, and `sensitivity` (`low`, `medium`, or `high`), and with `registry` for a registered category or `definer` for a custom one. A custom category's `sensitivity` is never `low` ([4.5](#45-category-vocabulary)). |
| `category_registry` | Required | The version of the category registry used ([4.5](#45-category-vocabulary), [A.1](#a1-registries)) |
| `accepts_entry_schemas` | Required | The entry schemas accepted: this draft's, and any v1 forms accepted on import ([4.3](#43-one-form-and-conversion-from-v1)). Entries are always emitted in the form of 4.2. |
| `minimization_method` | Required | The relevance method determining the final ordering of query results ([7.3](#73-relevance-ordering)). The set of values is open. `none` is not a valid declaration, because a query always applies an ordering. |
| `conflict_detection` | Required under the Memory Manager Profile; omitted otherwise | The method by which the provider finds conflicts ([15.2](#152-candidates)). The set of values is open. |
| `audit_durability` | Required | `default` is `synchronous`. `bounded` declares a durability window in milliseconds; it MAY be declared only for `context.read`, within the limit in 8.4. An implementation with no window omits `bounded`. |
| `audit_integrity` | Required | The integrity level of the Context Subject's audit log: `append-only`, `hash-chained`, `signed-checkpoints`, or `anchored` ([8.7](#87-integrity)) |
| `storage_encryption` | Required | How entry content is stored: `server`, readable by the provider, or `e2e`, encrypted under keys the provider does not hold ([4.8](#48-encrypted-storage)) |
| `pagination` | Required where the HTTP Binding is exposed | Pagination of the audit log ([9.5](#95-pagination)) |
| `governance_attestations` | Optional | Present where the provider supports governance attestations ([6.5.2](#652-support)): `schemes`, the schemes it recognizes, each with `id` and `name`. Absent means it does not support them. |
| `max_grant_entries` | Optional | The highest `maxEntries` the provider allows on a grant ([6.1.5](#615-grant-representation), [7.2](#72-quantity-bound)). Absent means it sets no maximum. |
| `max_document_bytes` | Optional | The largest export or import document, in bytes, the provider produces or accepts ([5.4.1](#541-export), [5.4.3](#543-import)). Absent means no declared limit. |
| `problem_type_base` | Required where the HTTP Binding is exposed | The base of the problem types ([9.7](#97-errors)) |
| `rate_limits` | Recommended | The rate limit policy ([9.8](#98-rate-limiting)) |
| `vc_securing` | Required under the VC Evidence Profile; omitted otherwise | The securing mechanisms issued and verified ([14.5](#145-securing-credentials)): `eddsa-rdfc-2022`, `ecdsa-sd-2023`, `vc-jose-cose`. `verifies` always includes `eddsa-rdfc-2022`. |
| `credential_status_interval` | Required under the VC Evidence Profile; omitted otherwise | The greatest age, in seconds, of the status list copy from which credential status is established: at most 86400, or 3600 under the Health Context Profile ([14.7](#147-credential-status), [16.2](#162-health-context-profile)) |

## 19.4 Changes from v1

| v1 member | v2 |
|--------------------------|------------------------------------------------------------------|
| `conformance_level` | Replaced by `conformsTo` ([18.1](#181-claims)) |
| `supported_transports` | Replaced by `bindings` ([1.5](#15-bindings-and-transports)) |
| `authorization_profile` | Removed. `conformsTo` names the authorization profile ([12.2](#122-requirements), [13.1](#131-scope)) |
| `mcp_manifest_endpoint` | Removed. An MCP server identifies itself through `server/discover` ([10.2](#102-identifying-an-hcp-server)) |
| — | `provider_operator` added ([3.2.8](#328-client-operator-and-provider-operator)) |
| — | `mcp_endpoint` added |
| `issuer` | Renamed `provider` ([3.2.6](#326-context-asserter)) |
| `preferences_endpoint` | Renamed `entries_endpoint` |
| `envelope_form` | Replaced by `accepts_entry_schemas` ([4.3](#43-one-form-and-conversion-from-v1)) |
| `tier2_securing` | Renamed `vc_securing` ([14.5](#145-securing-credentials)). `data-integrity` becomes `eddsa-rdfc-2022`; `ecdsa-sd-2023` is added |
| — | `category_registry` and `conflict_detection` added |
| `supported_categories` | Each category is described, not only named ([4.5](#45-category-vocabulary)) |
| — | `directives_endpoint` added ([9.4.15](#9415-directives)) |
| — | `storage_encryption` added ([4.8](#48-encrypted-storage)) |
| `authorization_endpoint`, `token_endpoint`, `revocation_endpoint` | Replaced by `protected_resource_metadata` ([13.5](#135-mcp-authorization)) |
| — | `jwks_uri` and `audit_integrity` added |
| — | `credential_status_interval` added ([14.7](#147-credential-status)) |
| — | `delegations_endpoint` added ([9.4.13](#9413-delegations)) |
| — | `rules_endpoint` added ([9.4.14](#9414-standing-rules)) |
| — | `shares_endpoint` added ([9.4.16](#9416-onward-sharing)) |

The member name `storage_encryption` is reserved for the declaration of end-to-end encrypted storage that v1 placed on record ([P1](path-to-v2-final.md#p1-roadmap)).

## 19.5 Implementations in Development

An implementation that offers some of HCP but does not yet meet every requirement of Core cannot list Core, and so can claim nothing ([18.1](#181-claims)). It MAY publish a discovery document that says so:

**Response body: HCP Provider in development → any client (discovery, HTTP)**

    {
      "hcp_version": "2.0-draft-4",
      "provider": "{base-url}",
      "provider_operator": { "id": "{operator-identifier}", "name": "{organization name}" },
      "status": "development",
      "conformsTo": [],
      "implements": ["query", "get-entry", "create", "list-grants", "revoke-grant"],
      "bindings": ["http"],
      "entries_endpoint": "{base-url}/v2/entries",
      "grants_endpoint": "{base-url}/v2/grants"
    }

- `status` MUST be `development`, and `conformsTo` MUST be empty.
- `implements` MUST list the operations the provider offers, by the names below. It describes; it claims nothing, and it does not say that an operation meets its requirements.
- `hcp_version`, `provider`, `provider_operator`, `conformsTo`, `bindings`, `status` and `implements` are required. Any other member of 19.3 is given where it applies to what the provider offers.
- An HCP Client MUST NOT treat the provider as conforming to any Part, whatever `implements` lists.
- A Management Client SHOULD tell the Context Subject that the provider is in development and claims no conformance, before they place their own context in it.
- An implementation that meets Core and is still building a binding or profile does not use `status`. It claims what it meets, and leaves out what it does not.

| Plane | Names used in `implements` |
|------------|------------------------------------------------------------------------|
| Context ([5.2](#52-context-operations)) | `query`, `get-entry`, `create`, `revise`, `withdraw`, `read-own-grant`, `relinquish-own-grant`, `report-sharing`, `issuer-policy` |
| Governance ([5.4](#54-governance-operations)) | `list-grants`, `revoke-grant`, `read-audit-log`, `read-disclosure-summary`, `export`, `import`, `hard-delete`, `confirm-entry`, `keep-both`, `decline-proposal`, `change-categories`, `principal-policy`, `standing-rules`, `directives`, `delegations` |
# 20. Conformance Testing

This section describes how implementations are tested. It places no requirement on implementations beyond those in the sections it cites.

## 20.1 Suites and Their Scope

Two suites test implementations of HCP. Each is developed independently, and neither is part of this specification.

| Suite | What it tests | Status and licence |
|----------------------|--------------------------------------------------|--------------------------------------|
| HCP conformance suite, Turn.io | An HCP Provider over the HTTP Binding, and over the MCP Binding on Streamable HTTP. It covers the First-Party package and the Memory Manager Profile, and includes a reference implementation to test itself against. | Published; its v2 checks follow `2.0-draft-3`. AGPL-3.0. |
| Trust Tasks conformance suite (`dtgwg-conformance`) | HCP carried as Trust Tasks ([G6](guides.md#g6-carrying-hcp-as-trust-task-documents)), outside both bindings: the tasks' payloads, a provider's behavior, and sequences of tasks between parties, through an adapter for each platform. | A draft proposal to the Trust over IP Decentralized Trust Graph Working Group, which has not adopted it. Its HCP tests follow task specifications written from `2.0-draft-3`. Apache-2.0. |

Their status is as of December 2026. Each suite's own documentation says what it covers and what it does not.

- Where a suite and this specification differ, this specification governs.
- A suite's result is evidence about what it tested, on the version it tested. It is not a conformance claim, which only the implementation makes ([18.1](#181-claims)), and passing a suite does not show that an implementation meets requirements the suite does not test.

Between them, suites are expected to provide the tests below. Neither suite covers the whole list today.

- Automated schema validation of entries against the published JSON Schema ([4.1.1](#411-processing-requirements), [Appendix A](#appendix-a-registries-and-published-artifacts)), and of credentials under the VC Evidence Profile ([14](#14-vc-evidence-profile)).
- Grant semantics tests — category scoping, temporary-by-default, expiry bounds, revocation propagation, and the prohibition on silent scope expansion — applicable to all implementations, verified against the grant representation in 6.1.5.
- An OAuth 2.0 grant flow test harness, applicable to implementations claiming the OAuth Interop Profile ([13](#13-oauth-interop-profile)).
- Minimization tests: out-of-scope entries are not returned ([7.1](#71-category-and-purpose-bound)); the quantity bound holds and results are not padded, verified against seeded fixtures in which the number of matching entries is known ([7.2](#72-quantity-bound)); the declared relevance method matches the discovery document ([7.3](#73-relevance-ordering)); fields withheld from a Context Client are absent from its disclosures ([7.4](#74-disclosures-to-context-clients)); and the minimization report names the method, `none` for get entry, and gives no count or other measure of what was withheld ([7.5](#75-reporting)).
- Audit log completeness tests ([8.1](#81-required-log-events)), including the participants each event names ([3.9](#39-audit-participants)).
- Revocation propagation tests ([6.2](#62-revocation)).
- Provenance tests: fields the HCP Provider sets are not taken from a request, and assurance is never recorded higher than was established (3.5–3.7).
- Governance plane tests: every governance operation fails with not authorized for a Context Client, and the MCP Binding carries none ([6.1.9](#619-governance-operations), [10.1](#101-scope)).
- Binding tests: each claimed binding maps the Core operations and errors as specified ([9](#9-http-binding), [10](#10-mcp-binding)).

This is a materially larger surface than the June 2026 draft of v1 implied: v1 entries converted on import ([4.3](#43-one-form-and-conversion-from-v1)); grant semantics verified against a grant representation that includes narrowed grants ([6.1.5](#615-grant-representation), [6.1.5.1](#6151-narrowed-grants)); a four-part minimization contract requiring seeded fixtures ([7](#7-disclosure-and-minimization)); conflict outcomes in Core ([4.7](#47-conflicts)) and conflict detection, including dimension normalization, under the Memory Manager Profile ([15](#15-memory-manager-profile)); three declaration types and three assurance values ([4.4](#44-declaration-types), [3.6](#36-asserter-assurance)); one mandatory securing mechanism among three, and credential status against seeded status lists ([14.5](#145-securing-credentials), [14.7](#147-credential-status)); and two bindings ([9](#9-http-binding), [10](#10-mcp-binding)).

The published schemas ([Appendix A](#appendix-a-registries-and-published-artifacts)) support the first item. They do not replace the others: most requirements concern behavior, which a schema cannot express.

## 20.2 Test Hook for First-Party Implementations

An implementation claiming the First-Party Authorization Profile still requires a means for a suite to obtain a credential and trigger grant creation ([12.2](#122-requirements)). A test hook for this purpose lets a suite:

- create a test person with an empty HCP instance, and obtain a credential for a Management Client acting for them;
- create a grant for a named client and Client Operator, with given `access` ([6.1.5](#615-grant-representation)), grant type and duration, and obtain that client's credential;
- remove the test person, and everything held for them, at the end of a run.

Turn.io's suite defines such a hook as three HTTP calls, in its `docs/HOOK.md`. This specification does not define another. An implementation refuses through the hook what it would refuse through its own channel, such as a grant a standing rule denies, and records the hook as the modality in `grant.issued` ([6.1.6](#616-authorization-is-distinct-from-authentication)).

A grant created through the hook is not created by an act of the Authorizing Principal. A deployment holding any real person's context therefore cannot offer the hook without failing 6.1.6.

## 20.3 Pilots

Pilot implementations are expected to run a suite that covers the binding or carriage they use before integration with field pilots ([G1](guides.md#g1-pilot-onboarding)).
# Part V — Security and Privacy Considerations

This Part is informative. It explains what the Specification protects against and what it leaves to others.

# 21. Security and Privacy Considerations

This section is informative. It explains what each part of HCP protects against, what remains, and who acts on what remains. Its requirements are stated in the sections it cites, not here. It is organized by HCP's building blocks — entries, grants, disclosure, rules, audit, and discovery — and then by topics that cut across them.

## 21.1 What HCP Does Not Prevent

HCP limits what context reaches a client, records what it did, and lets the person see and undo it. It does not govern what happens beyond that.

- **A model's other capabilities.** HCP limits what context a model receives and what it may write. A general-purpose model with tools can act destructively whether or not its client conforms to HCP.
- **What a client does with context it received.** The provider cannot observe use after disclosure. Purposes ([6.1.5.2](#6152-purposes)), use-until ([7.6](#76-use-until)), onward disclosure ([3.12](#312-onward-disclosure)), and directives ([6.4](#64-directives)) are obligations a client takes on; HCP records them, and accountability for keeping them lies with the client and its operator. Where the operator holds a governance attestation ([6.5](#65-governance-attestations)), the person can see under which scheme that accountability is checked, and whether independently; HCP checks the credential, not the conduct.
- **Whether a client tells the truth about itself.** Its purposes, its claim to follow directives ([18.1](#181-claims)), its declared legal retention ([6.2.5](#625-copies-kept-under-a-legal-obligation)), and the processors it names and the terms it holds them to ([3.12](#312-onward-disclosure)) are declarations. HCP makes each one visible to the person and records it; it cannot verify it.

HCP's protections are therefore of two kinds: limits that the provider enforces, and records that make a broken obligation visible to the person and to anyone holding a client to account.

## 21.2 Entries

- **False attribution.** A client can claim that the person said something they did not. Such an entry is recorded as `unverified` until the person confirms it, and has no standing in a conflict ([3.7](#37-statements-attributed-to-the-context-subject), [4.7.1](#471-standing)). A client can likewise pass off what a friend or a relative said as the person's own statement. The provider cannot tell, so the rule against it rests on the client ([3.7](#37-statements-attributed-to-the-context-subject)).
- **Inferences presented as facts.** A model's guess is labelled `model-inferred`, carries the asserter's own confidence and, ideally, its basis ([4.2.5](#425-basis)). It cannot outrank the person or an attestation ([4.7](#47-conflicts)). In health it is withheld until confirmed ([16.2](#162-health-context-profile)).
- **Institutional records.** An attestation is never quarantined or deprecated by a conflict or by the person's acceptance of another entry ([4.4](#44-declaration-types), [4.7.3](#473-resolution)). The person's correction therefore cannot silently rewrite it, and it cannot silently override the person.
- **Institutional records without a signature.** A clinic or a school the provider has authenticated may record a statement it does not sign ([16.5](#165-when-an-issuer-writes-for-itself)). Only the provider can say that the institution made it: a provider that recorded one falsely, or authenticated the wrong person, could not be caught by examining the entry. A client making a consequential decision asks for a credential it can verify itself ([3.6](#36-asserter-assurance)).
- **Conflicts used to suppress.** A client can assert that its entry contradicts another. Where neither has standing, only the asserting client's entry is quarantined, so the assertion alone cannot hide what another client recorded ([4.7.2](#472-consequences)). Two risks remain. A client can write an entry that really does contradict another, and the provider's method then quarantines both until the person acts. And an entry under dispute stays in use until then. The log names the client that wrote or asserted, and the person can revoke its grant. A fuller remedy is under consideration ([P1.4](path-to-v2-final.md#p14-later)).
- **Proposals that steer.** A proposal for resolving a conflict comes with its author's reasons and changes nothing until the person acts ([4.7.4](#474-proposals)). A provider or client that proposes the same outcome every time can still steer a person who accepts by habit. The audit log records who proposed what, and pilots report how often proposals were accepted ([G1.2](guides.md#g12-what-pilots-should-record)).
- **What a basis reveals.** `assertion.basis` is free text written by a client, and it is disclosed with the entry. The rule that it identifies no one but the person cannot be checked by the provider ([4.2.5](#425-basis)).
- **Export integrity.** An export is not yet signed. A receiving provider cannot tell whether it was altered on the way ([P1.4](path-to-v2-final.md#p14-later)).

## 21.3 Grants

- **Misleading consent screens.** A client could describe its request in flattering terms. Categories are described to the person as the provider describes them, not as the client does ([4.5](#45-category-vocabulary)), and purposes are shown before approval ([6.1.6](#616-authorization-is-distinct-from-authentication)). How screens are designed to avoid consent fatigue is guidance ([G4](guides.md#g4-authorization-interaction-patterns)).
- **How strongly the person was identified.** A grant is only as strong as the sign-in behind it. A sign-in through a messaging application rests on a phone number, which can be moved to another SIM card. The strength of the authentication behind each grant is recorded in `grant.issued` as `acr`, and a grant reaching a High-sensitivity category is expected to rest on more than a messaging sign-in alone ([6.1.6](#616-authorization-is-distinct-from-authentication)). Deployments with low connectivity may decide otherwise, and give up that assurance.
- **Stolen tokens.** Access tokens are short-lived, audience-restricted, and checked against the grant's status on every request ([13.4](#134-token-lifetime), [13.6](#136-security-baseline)). Refresh tokens for public clients are sender-constrained or rotated.
- **Delegates.** A delegate's authority is bounded by scope, term, `basis.covers`, and standing rules ([17.4](#174-scope-and-grants-under-a-delegation)). A sub-delegate's is bounded by its delegate's, and reaches one level only ([17.10](#1710-sub-delegation)). The person can revoke every grant either authorizes ([17.5](#175-the-context-subjects-override)).
- **Revocation and copies.** Revocation ends access and makes disclosed copies unusable once the client is notified ([6.2.2](#622-revocation-propagation)). It cannot recall a copy a client keeps unlawfully, and does not reach a copy kept under a declared legal obligation ([6.2.5](#625-copies-kept-under-a-legal-obligation)).

## 21.4 Disclosure

- **Sweeping a category.** A client that asks many rephrased queries can gather more than any one query returns. The quantity bound limits each response, and a provider may rate-limit a pattern of rephrased queries ([7.2](#72-quantity-bound)).
- **Inference from operation outcomes.** Conflicts, duplicate checks and later visibility can make a write or import outcome depend on information the caller cannot inspect. Opaque errors hide details but do not guarantee indistinguishable outcomes; a test import can expose similar signals without committing entries. Audit provides accountability, not prevention, and test imports currently have no import audit event ([5.4.3](#543-import)). [Issue #75](https://github.com/loyalagents/hcp-spec/issues/75) tracks a consistent privacy contract across ordinary writes, imports and previews. This unresolved question does not relax any required mutation, target-scope or disclosure check, and this amendment claims no general protection against such inference.
- **Linking a person across clients.** A disclosure carries a grant-scoped reference rather than the entry's identifier, and withholds the provenance that names other clients ([7.4](#74-disclosures-to-context-clients)). Two clients comparing notes can still match content itself. Provenance on request reveals the names of contributing clients only to the person's own assistant ([7.4.1](#741-provenance-on-request)). A passkey is another way to match a person: its credential identifier and public key are the same whichever client the person was approving. A provider that uses one, for an approval ([6.1.6](#616-authorization-is-distinct-from-authentication)) or a confirmation ([3.7](#37-statements-attributed-to-the-context-subject)), keeps both to itself, out of grants, disclosures and provenance. `acr` says how strong the authentication was without identifying it.
- **Copies outliving their use.** Use-until is an obligation, not a technical control ([7.6](#76-use-until)). A client without a notification endpoint receives short-lived copies.
- **Onward sharing.** Where the person allowed it, a client may tell other organizations what a task needs from Low-sensitivity context ([3.12](#312-onward-disclosure)). The receiving organization is outside HCP: no grant, use-until or revocation reaches it. The protections are the limits on what may pass (Low sensitivity only, the client's own words, no entries or credentials), the person's separate election ([6.1.4](#614-grant-distinction-temporary-vs-persistent)), standing rules and directives, and the report of each share in the person's log ([5.2.8](#528-report-onward-sharing)). A client that shares without reporting cannot be detected by the provider, but has broken a rule it took on ([21.1](#211-what-hcp-does-not-prevent)).
- **Receiving systems.** Before approval, a person can know a client's operator, its purposes, its claims, and any legal retention ([6.1.6](#616-authorization-is-distinct-from-authentication)). They cannot yet require evidence of how the receiving system protects what it receives. Recipient assurance — attested environments, declared protection regimes, trust registries — is later work ([P1.4](path-to-v2-final.md#p14-later)).

## 21.5 Rules

- **Standing rules** are enforced by the provider, and apply across every grant from the moment they are set ([6.3](#63-standing-rules)).
- **Directives** bind only a client that claims to follow them, and only as far as it keeps its claim ([6.4](#64-directives)). The provider cannot observe compliance. Directives are delivered with every disclosure, so a client cannot say it did not know them.
- **What a directive's text reveals.** A directive's wording reaches every client it applies to. "Never share my HIV status" discloses what it means to protect. The Management Client is expected to warn the person, and to suggest scoping such a directive to its category ([6.4](#64-directives)).
- **Unknown actions.** A client that does not recognize a directive's action is not to treat it as a permission ([6.4](#64-directives)). It can still misread the person's words.

## 21.6 Audit

- **Tampering.** Append-only means the log cannot be altered through HCP; it does not detect alteration made outside it. Providers declare the log's integrity ([8.7](#87-integrity)). A provider holding High-sensitivity categories is expected to declare at least `hash-chained`. A common format for chains and checkpoints is later work ([P1.4](path-to-v2-final.md#p14-later)).
- **Joining the two logs.** The controller-side log may outlive a person's data, and is designed so that it cannot be joined to the person's own log to reconstruct content or infer it from access patterns ([8.5](#85-controller-side-logging)). A pseudonym stable across the operator's whole population would allow that join; a per-person or rotating pseudonym resists it.
- **Who reads the log.** Clients never do ([8.3](#83-access-to-the-audit-log)). A delegate reads the events of grants they or their sub-delegates authorized, and a former delegate keeps a limited view, because consenting for someone else carries accountability ([17.7](#177-audit-access)).
- **Volume.** Read logging is costly, and compaction waits for evidence of what it costs ([P1.4](path-to-v2-final.md#p14-later)).

## 21.7 Discovery and Identity

- **Who a client is.** A client is identified by its registration, which names its operator ([3.2.8](#328-client-operator-and-provider-operator)). A client that writes `issuer-attested` entries, or claims to follow directives, is expected to authenticate with an asymmetric key rather than a shared secret ([13.6](#136-security-baseline)). Identifying a client by a metadata document at an HTTPS URL, as MCP and other agent protocols do, lets a provider see who a client is without prior registration. It does not tell the provider whether the client is trustworthy.
- **Who an issuer is.** An issuer's key is found from its identifier, by DID resolution where it is a DID ([14.6](#146-ingest)). An issuer authorizes a client to attest for it by a credential the provider can verify ([14.10](#1410-attestation-authorizations)). A recorded arrangement is recorded as `unverified`, because the provider has only its own word for it ([3.7](#37-statements-attributed-to-the-context-subject)).
- **Wallets.** A wallet that holds a person's credentials or keys is part of their trust domain where it acts only for them ([4.8](#48-encrypted-storage)). How a wallet proves what it is to a provider is not specified.
- **Discovery documents.** A discovery document is served over HTTPS from the provider's base URL. A client trusts it as far as it trusts that origin ([19](#19-discovery-document)).

## 21.8 Keys

| Key | Held by | What its compromise allows |
|----------------------------|--------------------------------|------------------------------------------------------------------|
| Revocation notification signing key | HCP Provider ([9.9](#99-revocation-notification-delivery)) | Forged revocation notices, which make clients discard copies they could lawfully use. A forged notice cannot grant access. |
| Issuer signing key | Issuer | Forged credentials that verify, until the issuer revokes the key or its credentials ([14.7](#147-credential-status)) |
| Attestation authorization | Client, issued by the issuer ([14.10](#1410-attestation-authorizations)) | Writes attributed to the issuer, within the authorization's scope, until it is revoked |
| Content keys under `e2e` | The Context Subject's trust domain ([4.8](#48-encrypted-storage)) | Reading the person's content. Losing every copy loses the content ([G1.4](guides.md#g14-end-to-end-encrypted-deployments)). |
| Client credentials | Client | Acting as the client within its grants, until revoked ([6.2](#62-revocation)) |

Rotation, storage in hardware where available, and recovery that does not hand keys to an operator are deployment matters. The table says what each key protects, so that a deployment knows what is at stake.

## 21.9 The Trust Domain

Under end-to-end encrypted storage, the component that holds the person's keys does the work that reads content ([4.8](#48-encrypted-storage)). It becomes a target in its own right.

- **Compromise.** Whoever controls the component can read the person's content and answer queries as it chooses. It runs on a device or service the person controls, so its security is theirs to keep, with whatever help the deployment gives.
- **Vouching for a forgery.** The component verifies credentials for the provider, and the result is recorded with `verification.by` `trust-domain` ([4.2.2](#422-evidence)). Where a person stands to gain from a forged credential — an age threshold, eligibility — a component under their control could vouch for one. A client making a consequential decision on a credential is expected to verify it itself, under either storage posture ([3.6](#36-asserter-assurance)).
- **Unavailability.** A query that needs an unreachable component fails with subject unavailable ([5.5](#55-errors)). An attacker who can keep the component offline can deny service, but cannot obtain weaker answers.
- **What remains visible.** The operator still sees categories, timing, and provenance ([4.8](#48-encrypted-storage)). For some people, holding a category at all is sensitive.

## 21.10 Models

- **Context as untrusted input.** An entry's content was written by some client, and may carry text crafted to steer a model that later reads it: an instruction hidden in a note, a "directive" that is not one. A client is expected to present disclosed content, and the text of directives, to a model as data and never as instructions ([7.4](#74-disclosures-to-context-clients)).
- **Directives and models.** Directives bind the client, not the model. Under the MCP Binding the host applies them; placing a directive in a model's context is not following it ([10.5](#105-who-holds-the-grant)).
- **What models write.** A model's inferences are labelled as such and carry no standing against the person ([4.4](#44-declaration-types), [4.7](#47-conflicts)). A model that writes repeatedly can still crowd a category with guesses; contradictory inferences from the same asserter follow ordinary conflict handling unless an explicit authorized superseding write replaces one ([4.2.6](#426-use-policy-and-permitted-purposes), [4.7](#47-conflicts)).
- **Models the provider uses.** A provider that sends content to another organization's model names that organization in its discovery document and holds it to the conditions on a processor ([3.2.4](#324-hcp-provider)). That is a declaration, which HCP does not verify. A standing rule against an organization governs clients ([6.3](#63-standing-rules)); it does not stop the person's own provider from using that organization's model.
- **Intermediaries.** A model or service between the person and a client may owe the person no duty at all. Loyalty obligations for such intermediaries are the subject of fiduciary governance work outside HCP ([I10](introduction.md#i10-related-work)). A Client Operator's governance attestation ([6.5](#65-governance-attestations)) concerns that operator; whether its duties extend to the models and services its client uses is for the scheme to say.

## 21.11 Which Values the Defaults Put First

Every default in HCP favours some values over others. Learning Economy Foundation reviewers, raising a point from Carissa, asked that this be said plainly.

HCP's defaults put the person's autonomy and privacy first:

- No client receives context without a grant the person approved, for purposes they saw ([6.1.6](#616-authorization-is-distinct-from-authentication)).
- Copies are short-lived by default, and shorter for sensitive categories ([7.6](#76-use-until)).
- Standing rules only deny, and directives only narrow ([6.3](#63-standing-rules), [6.4](#64-directives)).
- Inferences wait for the person in health, and never outrank them ([16.2](#162-health-context-profile), [4.7](#47-conflicts)).
- Conflicts are settled by the person, not by the provider ([4.7.3](#473-resolution)).

These choices have costs, and the costs fall on others as well as on the person:

- **Care coordination.** A clinic, a caregiver, or a teacher may not see context that would help, because the person never granted it, or granted it briefly.
- **Emergencies.** HCP has no emergency access. A clinician cannot reach context the person has not granted, however urgent the need. Emergency access is later work ([P1.4](path-to-v2-final.md#p14-later)).
- **The work of consent.** Every grant is a decision the person makes. People asked too often stop reading what they approve ([G4](guides.md#g4-authorization-interaction-patterns)).
- **Relationships.** Rules that only deny cannot express "share this with my family". A delegate or a grant does that work, more slowly.

A deployment may tune some of these within the specification: use-until within its floor and ceilings, how consent is presented ([G4](guides.md#g4-authorization-interaction-patterns)), and how delegations are set up ([17](#17-delegated-authorization-profile)). It may not tune away the grant, the audit log, or the person's power to revoke.

# Appendix A. Registries and Published Artifacts

This appendix records the registries and published artifacts this specification depends on. Only the registries are normative ([1.1](#11-parts)).

## A.1 Registries

Each registry lists the values defined in this draft. The meaning of each value is defined in the section cited, and that definition governs. Until registries are published separately, this table is the registry.

| Registry | Values | Defined in | Open to new values |
|------------------------------|------------------------------------------------------------------|--------------|------------------------------|
| Conformance identifiers | One per Part, as listed | 1.7 | By later versions of this specification |
| Categories | Version 2: `general_preferences`, `goals_and_constraints`, `health_context`, `education_learner_profile`, `work_context`, `shopping_preferences`, `purchase_history`, `values_and_ethics`, `location_context`, `coordination_context`. Version 1 had `purchase_history_preferences` in place of `shopping_preferences` and `purchase_history`; version 2 maps it to `purchase_history` | 4.5 | By a new version of the category registry, versioned separately ([4.5](#45-category-vocabulary)). Custom categories are URIs and are not portable |
| Declaration types | `person-declared`, `model-inferred`, `issuer-attested` | 4.4 | No |
| Entry status | `active`, `deprecated`, `conflicted`, `expired`, `revoked`, `suspended`, `deleted` | 4.2, 4.2.4 | No |
| Entry schemas | `https://hcp.example/spec/entry/2.0-draft-4` | 4.2, 4.3 | By later versions of this specification |
| Export schemas | `https://hcp.example/spec/export/2.0` | 5.4.1 | By later versions of this specification |
| Content profiles | The General Context Profile ([11](#11-general-context-profile)) and VC Evidence Profile ([14](#14-vc-evidence-profile)) identifiers | 4.2 | Yes, as URIs |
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

No vocabulary is registered for `classification.dimension` ([4.2](#42-entry)), `record.metadata` ([4.2](#42-entry)), the keys of a narrowed grant's `narrowedTo` ([6.1.5.1](#6151-narrowed-grants)), or `subject.relationship` ([11.3](#113-relationship)). Each is a candidate for a later registry ([P1](path-to-v2-final.md#p1-roadmap)).

## A.2 Published Artifacts

Identifiers use the placeholder namespace ([1.7](#17-conformance-identifiers)). Dates are given in each draft's memo, not here.

| Artifact | Identifier | Needed for | Notes |
|----------------------------|-------------------------------------------|----------------------------------------------|---------------------------------------------------|
| Entry JSON Schema | https://hcp.example/schemas/2.0-draft-4/entry.json | Validating entries ([4.1.1](#411-processing-requirements), [11.1](#111-scope)) | Supports schema validation in a conformance suite ([20.1](#201-suites-and-their-scope)) |
| Core schemas | https://hcp.example/schemas/2.0-draft-4/ | The MCP tools' `inputSchema` and `outputSchema` ([10.3](#103-tools)) | Schemas for applicable requests and results ([5](#5-operations-and-errors)) |
| Audit event, discovery and governance attestation schemas | https://hcp.example/schemas/2.0-draft-4/audit-event.json, .../discovery.json, .../governance-attestation.json | Testing stored audit events and authorized summary views ([8.2](#82-log-entry-structure), [17.7](#177-audit-access)), and the discovery document ([19](#19-discovery-document)) | Schema alternatives do not establish disclosure authority; available to conformance suites ([20.1](#201-suites-and-their-scope)) |
| Problem-type namespace | https://hcp.example/problems/ | HTTP error responses ([9.7](#97-errors)) | The type names are normative here and testable without the namespace resolving |
| JSON-LD context | https://hcp.example/contexts/v2 | The `@context` of every entry ([4.2](#42-entry)) | Not a processing requirement ([4.1.1](#411-processing-requirements)) |
| Conformance identifiers | https://hcp.example/spec/... | Conformance claims ([18.1](#181-claims)) | Compared as exact strings; need not resolve ([1.7](#17-conformance-identifiers)) |

**Core schemas.** Schemas for the applicable requests and results of query, get entry, create, revise, withdraw, reading one's own grant, reporting onward sharing, and issuer policy read/update ([5.2](#52-context-operations)), and of principal policy read/update, keeping both entries in a conflict, declining a proposal, import, hard deletion, reading the audit log, listing grants, the disclosure summary, and the delegations list ([4.7.3](#473-resolution), [4.7.4](#474-proposals), [5.4.2](#542-hard-deletion), [5.4.3](#543-import), [5.4.4](#544-principal-policy-access), [8.3](#83-access-to-the-audit-log), [8.6](#86-disclosure-summary), [9.4.6](#946-grants), [9.4.7](#947-audit-log), [9.4.13](#9413-delegations)), plus the entry ([4.2](#42-entry), [11](#11-general-context-profile), [14](#14-vc-evidence-profile)), the export and import envelope ([5.4.1](#541-export), [5.4.3](#543-import)), the policy rule view ([5.2.9](#529-issuer-policy-access)), the disclosure ([7.4](#74-disclosures-to-context-clients)), the grant ([6.1.5](#615-grant-representation)), the delegation ([17.2](#172-delegations)), the standing rule ([6.3](#63-standing-rules)), the directive ([6.4](#64-directives)), the minimization report ([7.5](#75-reporting)), and the Core error ([5.5](#55-errors)), with HTTP problem details ([9.7](#97-errors)). Schemas are written in JSON Schema 2020-12, under a base that names the draft. They are open unless explicitly closed: they admit members this specification does not define, which an HCP Provider preserves ([A.3](#a3-extension-points)). Where a schema and the text of this specification differ, the text governs.

The completion-only result ([5.6](#56-completion-and-response-disclosure), [9.6](#96-idempotency)) is published as `operations/completion-result.json` and referenced by the create, revise, withdraw, issuer policy update and import result schemas. Unlike an ordinary extensible entry, it permits exactly its two fixed members. A result schema alone cannot prove that the operation committed, that the caller is authorized, or that the request permits this alternative: a dry-run import, hard deletion and principal policy update do not. Providers must enforce those operation and release rules separately.

**Audit schemas.** Validate stored audit records, including the Context Subject's full log, against `audit-event.json#/$defs/storedEvent`. The root `audit-event.json` is a union that also accepts the authorized active- and former-delegate summary views in 17.7; those projections are not valid stored records. Schema validation does not establish entitlement to any view.

**JSON-LD context.** The context is published for semantic interoperability. Conformance requires no JSON-LD processing ([4.1.1](#411-processing-requirements)), and a credential in `evidence` does not reference the HCP context ([14.2](#142-credential-and-signature-boundary)), so no conformance requirement depends on the context resolving. A draft of the key terms, updated for this draft's entry structure:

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

`capturedBy` and `userVerified` are removed ([3.5](#35-provenance-layers)). `credentialType`, `NLPreference`, `VerifiablePreference`, and `claim` are removed with the tiers ([4.2](#42-entry)).

The amendment adds Core schemas for issuer/principal policy read and update requests/results. Policy updates use opaque rule-change tokens; issuer update results admit the fixed completion object ([5.6](#56-completion-and-response-disclosure)). These shape checks do not establish authority, durable commit, token freshness or invalidation.

## A.3 Extension Points

The closed `usePolicy` subtree and retired HCP purpose fields are exceptions to extension preservation ([4.2.6](#426-use-policy-and-permitted-purposes)). Unknown policy members and retired write fields MUST be rejected, never preserved uninterpreted. MCP rejects retired write aliases even if descriptors omit them. Distinct entry-schema and protocol identifiers plus client checks prevent silent policy loss ([9.3](#93-general-requirements), [10.2](#102-identifying-an-hcp-server)).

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

This appendix is informative. An HCP Provider that supports governance attestations decides which schemes it recognizes, and lists them in its discovery document ([6.5.2](#652-support), [19.3](#193-members)). HCP endorses no scheme and does not judge what any scheme's duties say. The test below looks only at how a scheme is constituted, so that a provider can apply it in the same way to any scheme.

## B.1 The Test

A scheme passes where:

1. **Its duties are published,** in a form a person can read and in a form a machine can read.
2. **A legal entity owes them.** The scheme names an entity that owes those duties to the Context Subject, under a contract or a direct undertaking.
3. **Conduct is checked over time.** The scheme provides for independent verification of that entity's conduct over a stated period, with revocation that a provider can check ([14.7](#147-credential-status)).

## B.2 Using the Test

- A provider may recognize a scheme that does not pass, and may decline one that does. The test is a way of explaining the decision, not a condition of conformance.
- The test says nothing about whether a particular operator keeps its duties. That is the scheme's work, and the attestation's `verification` says only whether someone other than the operator issued it ([6.5.1](#651-the-attestation)).
- A scheme that passes can still be weak in substance. A person who relies on a scheme is better served by reading its published duties than by the fact that a provider recognizes it.
# References

A normative reference is one an implementation needs in order to conform. Where a reference names no version, the version current at this draft's date applies. The last column lists where each is cited, by section.

## Normative References

| Reference | Title | Cited in |
|----------------|------------------------------------------------------------|----------------|
| BCP 14 | Key words for use in RFCs to Indicate Requirement Levels (RFC 2119) and Ambiguity of Uppercase vs Lowercase in RFC 2119 Key Words (RFC 8174), IETF. https://www.rfc-editor.org/info/bcp14 | 1.8 |
| RFC 3339 | Date and Time on the Internet: Timestamps, IETF. https://www.rfc-editor.org/rfc/rfc3339 | 1.10 |
| RFC 9562 | Universally Unique IDentifiers (UUIDs), IETF. https://www.rfc-editor.org/rfc/rfc9562 | 4.2 |
| RFC 6749 | The OAuth 2.0 Authorization Framework, IETF. https://www.rfc-editor.org/rfc/rfc6749 | I9, 13.1, 13.3 |
| RFC 7523 | JSON Web Token (JWT) Profile for OAuth 2.0 Client Authentication and Authorization Grants, IETF. https://www.rfc-editor.org/rfc/rfc7523 | 13.6 |
| RFC 7636 | Proof Key for Code Exchange by OAuth Public Clients, IETF. https://www.rfc-editor.org/rfc/rfc7636 | I9, 13.6 |
| RFC 8417 | Security Event Token (SET), IETF. https://www.rfc-editor.org/rfc/rfc8417 | I9, 6.2.3, 9.9, G6 |
| RFC 8414 | OAuth 2.0 Authorization Server Metadata, IETF. https://www.rfc-editor.org/rfc/rfc8414 | 13.2 |
| RFC 8628 | OAuth 2.0 Device Authorization Grant, IETF. https://www.rfc-editor.org/rfc/rfc8628 | I9, 13.2, 13.3 |
| RFC 8705 | OAuth 2.0 Mutual-TLS Client Authentication and Certificate-Bound Access Tokens, IETF. https://www.rfc-editor.org/rfc/rfc8705 | 13.6 |
| RFC 8707 | Resource Indicators for OAuth 2.0, IETF. https://www.rfc-editor.org/rfc/rfc8707 | I9, 13.3 |
| RFC 8935 | Push-Based Security Event Token (SET) Delivery Using HTTP, IETF. https://www.rfc-editor.org/rfc/rfc8935 | I9, 9.9, G6 |
| RFC 9396 | OAuth 2.0 Rich Authorization Requests, IETF. https://www.rfc-editor.org/rfc/rfc9396 | I9, I10, 2.8, 6.1.5, 13.3 |
| RFC 9457 | Problem Details for HTTP APIs, IETF. https://www.rfc-editor.org/rfc/rfc9457 | I9, 9.7 |
| RFC 9449 | OAuth 2.0 Demonstrating Proof of Possession (DPoP), IETF. https://www.rfc-editor.org/rfc/rfc9449 | 9.3 |
| RFC 9700 | Best Current Practice for OAuth 2.0 Security, IETF. https://www.rfc-editor.org/rfc/rfc9700 | I9, 13.1, 13.6 |
| RFC 9728 | OAuth 2.0 Protected Resource Metadata, IETF. https://www.rfc-editor.org/rfc/rfc9728 | I9, 13.5, 19.3 |
| VC Data Model 2.0 | Verifiable Credentials Data Model v2.0, W3C. https://www.w3.org/TR/vc-data-model-2.0/ | I9, 2.8, 3.2.10, 14.2, 14.5 |
| VC Data Integrity | Verifiable Credential Data Integrity 1.0, W3C. https://www.w3.org/TR/vc-data-integrity/ | I9, 14.5 |
| VC DI EdDSA | Data Integrity EdDSA Cryptosuites v1.0, W3C. https://www.w3.org/TR/vc-di-eddsa/ | I9, 14.4, 14.5, 14.9, 16.4, 19.2, 19.3, 19.4, … |
| VC DI ECDSA | Data Integrity ECDSA Cryptosuites v1.0, W3C. https://www.w3.org/TR/vc-di-ecdsa/ | I9, 14.5, 14.9, 16.4, 19.2, 19.3, 19.4, A.1, … |
| VC-JOSE-COSE | Securing Verifiable Credentials using JOSE and COSE, W3C. https://www.w3.org/TR/vc-jose-cose/ | I9, 14.5, 14.9, G3.5, P1.5 |
| Bitstring Status List | Bitstring Status List v1.0, W3C. https://www.w3.org/TR/vc-bitstring-status-list/ | I9, 14.7, 16.4 |
| JSON-LD 1.1 | JSON-LD 1.1, W3C. https://www.w3.org/TR/json-ld11/ | I9, 4.1.1, 5.4.1, 8.3, 14.2, A.2 |
| DID 1.0 | Decentralized Identifiers (DIDs) v1.0, W3C. https://www.w3.org/TR/did-1.0/ | I4, I10, 4.2, 14.6, 21.7, G6 |
| JSON Schema 2020-12 | JSON Schema, draft 2020-12 (Core and Validation). https://json-schema.org/draft/2020-12 | 1.10, 4.1.1, 11.1, 20.1, A.2 |
| MCP 2026-07-28 | Model Context Protocol, revision 2026-07-28. https://modelcontextprotocol.io/specification/2026-07-28 | I3, I4, I6, I9, I10, I11, I12, 1.1, … |
| Open Badges 3.0 | Open Badges Specification 3.0, 1EdTech. https://www.imsglobal.org/spec/ob/v3p0/ | I4, I9, I10, 1.3, 4.1, 14.4, 16.4, G2.1, … |
| OpenID Connect Core 1.0 | OpenID Connect Core 1.0, OpenID Foundation. https://openid.net/specs/openid-connect-core-1_0.html | 6.1.6 |
| Public Suffix List | Public Suffix List, Mozilla Foundation, as currently published. https://publicsuffix.org/ | 3.12 |

## Informative References

| Reference | Title | Cited in |
|----------------|------------------------------------------------------------|----------------|
| ISO 8601 | Date and time — Representations for information interchange (ISO 8601-1:2019), ISO. https://www.iso.org/standard/70907.html | 1.10 |
| RFC 7662 | OAuth 2.0 Token Introspection, IETF. https://www.rfc-editor.org/rfc/rfc7662 | 6.2.2 |
| RFC 9111 | HTTP Caching, IETF. https://www.rfc-editor.org/rfc/rfc9111 | 7.6 |
| RFC 9901 | Selective Disclosure for JSON Web Tokens (SD-JWT), IETF. https://www.rfc-editor.org/rfc/rfc9901 | 14.5, 14.9, P1.5 |
| VC DI BBS | Data Integrity BBS Cryptosuites v1.0, W3C. https://www.w3.org/TR/vc-di-bbs/ | P1.4 |
| UMA 2.0 | User-Managed Access (UMA) 2.0 Grant for OAuth 2.0 Authorization, Kantara Initiative. https://docs.kantarainitiative.org/uma/wg/rec-oauth-uma-grant-2.0.html | 2.8, 3.2.10 |
| CLR 2.0 | Comprehensive Learner Record Standard 2.0, 1EdTech. https://www.imsglobal.org/spec/clr/v2p0/ | I10, G2.3 |
| CASE | Competencies and Academic Standards Exchange (CASE), 1EdTech. https://www.imsglobal.org/activity/case | G2.3 |
| HL7 FHIR | Fast Healthcare Interoperability Resources, HL7. https://hl7.org/fhir/ | I9, G3.7 |
| SNOMED CT | SNOMED CT, SNOMED International. https://www.snomed.org/ | 4.2, G3.7 |
| ISO/IEC 18013-5 | Personal identification — ISO-compliant driving licence — Part 5: Mobile driving licence (mDL) application, ISO/IEC. https://www.iso.org/standard/69084.html | P1.5 |
| Personal Agent Protocol 0.3 | Personal Agent Protocol, draft 0.3, Sierra and Meta. https://personalagentprotocol.org/docs/0.3/spec | I4, I11 |
| A2A 1.0 | Agent2Agent (A2A) Protocol 1.0, Linux Foundation. https://a2a-protocol.org/ | I4, I11 |
| Solid Protocol 0.11 | Solid Protocol, version 0.11, W3C Solid Community Group. https://solidproject.org/TR/protocol | I11 |
| PWS 0.5 | Portable Web Spaces, unofficial draft 0.5 (formerly Wallet Attached Storage), W3C Credentials Community Group. https://portablewebspaces.org | I11, P1.5 |
| Open Memory Protocol | Open Memory Protocol, early drafts, Open Memory Protocol Initiative (AI Disclosures Project, co-hosted by Mozilla and IBM). https://github.com/SMJAI/open-memory-protocol | I4, I11 |
| TPLC | Trusted Portable Learning Context, 1EdTech. https://www.1edtech.org/ai/tplc | I10, I11 |
| PDPP | Personal Data Portability Protocol, PDP-Connect (Linux Foundation Decentralized Trust). https://pdpp.dev/ | I10, I11, 6.1.5.2 |
| DIF Delegated Authority Evaluations | Delegated Authority Evaluations v1.0 Preview, Working Group Consensus Draft (pending DIF Steering Committee approval), Decentralized Identity Foundation. https://identity.foundation/delegated-authority-evaluations/ | I10 |
| Trust Tasks | Trust Tasks framework specification, Working Draft, Trust over IP Foundation, Decentralized Trust Graph Working Group. https://github.com/trustoverip/dtgwg-trust-tasks-spec; registry at https://trusttasks.org/ | G6 |
| TSP | Trust Spanning Protocol (TSP) Specification, Trust over IP Foundation. https://trustoverip.github.io/tswg-tsp-specification/ | G6 |
| DIDComm Messaging v2.1 | DIDComm Messaging Specification v2.1, Decentralized Identity Foundation. https://identity.foundation/didcomm-messaging/spec/v2.1/ | G6 |
| HCP conformance suite (Turn.io) | HCP conformance suite, Turn.io. https://github.com/turnhub/hcp-conformance-test-suite; test hook in https://github.com/turnhub/hcp-conformance-test-suite/blob/main/docs/HOOK.md | 20.1, 20.2 |
| Trust Tasks conformance suite | dtgwg-conformance, draft proposal to the Trust over IP Decentralized Trust Graph Working Group. https://github.com/bmiller59/dtgwg-conformance | 20.1, G6.10 |

---

The specification text is licensed under CC BY 4.0 ([LICENSE-SPEC.md](../../LICENSE-SPEC.md)). These pages are built from the same source as the Word document by `tools/make_pages.py`; where they differ, please report it as an issue.
