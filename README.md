# Human Context Protocol (HCP)

The Human Context Protocol is an open, person-governed standard for representing, storing, and sharing personal AI memory and preferences across systems. Applications and assistants ask a person's HCP instance for the context they need, under explicit authorization, for a purpose the person approved, and for a limited time. The person can see who accessed what and when, correct what is stored, and revoke access at any time.

HCP aims to make personal context portable and connect independently built applications and context providers through a shared interface. It standardizes the behavior callers need to rely on and the protections people need, while preserving providers’ freedom to choose their storage and processing architecture. New requirements should address a concrete interoperability or person-control need, with their implementation cost weighed against that benefit.

**Status.** HCP v2 is a working draft for review. The current published draft is **2.0-draft-4** (January 11, 2027). It is not stable: later drafts change the wire format. Do not build production systems against it without following the drafts.

Draft 4 uses wire contract **`2.0-draft-4`**, which separates content edits from use policies ([#38](https://github.com/loyalagents/hcp-spec/issues/38)). Clients must select and check this contract; the Draft 3 contract, `2.0`, has different revision semantics. Draft 3 and Draft 4 are frozen as published.

This repository is public. Record both the draft identifier and the Git commit when reviewing or experimenting: corrections can land within a draft before the next numbered draft.

Editor: Beth Porter, Loyal Agents initiative.

This working draft has not been formally reviewed or endorsed by Stanford University, Consumer Reports, or any convening partner. Named examples and acknowledgments describe inputs to the draft, not implementation certification or institutional endorsement.

## Reviewing HCP?

| Your goal | Start here |
|-----------|------------|
| Understand the proposal | [HCP in brief](spec/2.0-draft-4/introduction.md#i3-hcp-in-brief), [worked use cases](spec/2.0-draft-4/introduction.md#i5-worked-use-cases), then [open questions](spec/2.0-draft-4/path-to-v2-final.md#p11-before-v2-is-final) |
| Assess an integration | [What to read](spec/2.0-draft-4/introduction.md#i8-what-to-read), [Core, bindings and profiles](spec/2.0-draft-4/specification.md#11-parts), then [pilot guidance](spec/2.0-draft-4/guides.md#g1-pilot-onboarding) and the artifact status below |
| Review a design or propose a correction | [Roadmap](spec/2.0-draft-4/path-to-v2-final.md#p1-roadmap), [security and privacy limits](spec/2.0-draft-4/specification.md#21-security-and-privacy-considerations), and [contribution guidance](CONTRIBUTING.md) |

We particularly welcome feedback on:

- A concrete use case that the roles, grants, or profiles cannot express clearly.
- Where consent, disclosure, revocation, or downstream client obligations are ambiguous.
- Where two independent implementations could reasonably interpret a requirement differently.
- Which missing examples or unclear requirements would prevent a useful pilot.

[Open a specification feedback issue](https://github.com/loyalagents/hcp-spec/issues/new?template=spec-feedback.md). Include the draft and commit, section numbers, a synthetic example, and the ambiguity or change you want considered. Questions and reports of missing behavior are welcome without a proposed solution. See [CONTRIBUTING.md](CONTRIBUTING.md) for focused corrections and design proposals.

## Drafts and available artifacts

| Artifact | Current status |
|----------|----------------|
| Draft 4 reading pages and schemas | The current draft, frozen as published, in `spec/2.0-draft-4/` and `schemas/2.0-draft-4/` and at the tag [`2.0-draft-4`](https://github.com/loyalagents/hcp-spec/tree/2.0-draft-4). Corrections made after publication are carried in Draft 5. |
| Draft 4 release | [Release 2.0-draft-4](https://github.com/loyalagents/hcp-spec/releases/tag/2.0-draft-4), with the Word specification, a redline against Draft 3, and the revision memo. |
| Draft 3 reading pages and schemas | The previous draft, frozen as published, in `spec/2.0-draft-3/` and `schemas/2.0-draft-3/` and at the tag [`2.0-draft-3`](https://github.com/loyalagents/hcp-spec/tree/2.0-draft-3). Corrections made after publication are carried in Draft 4. |
| Draft 3 Word document | Buildable from source with `make docx DRAFT=2.0-draft-3`; Draft 3 has no GitHub release. |
| Draft 2 release | [Historical review snapshot](https://github.com/loyalagents/hcp-spec/releases/tag/2.0-draft-2), with links to its Word specification, redline, and revision memo. |
| Changes and remaining work | [Draft changelog](spec/2.0-draft-4/path-to-v2-final.md#p3-changelog) and [roadmap](spec/2.0-draft-4/path-to-v2-final.md#p1-roadmap). |
| Schema/example checks | Available through `make check`; their scope is described below. They do not test a running provider or certify conformance. |
| Implementations | Projects are listed below with their own compatibility notes. This repository does not designate a validated reference implementation. |
| Conformance suites | Two independent suites, neither part of HCP: [Turn.io's HCP conformance suite](https://github.com/turnhub/hcp-conformance-test-suite), for the HTTP and MCP Bindings, and [`dtgwg-conformance`](https://github.com/bmiller59/dtgwg-conformance), a draft proposal that tests HCP carried as Trust Tasks. See [section 20 of Draft 4](spec/2.0-draft-4/specification.md#20-conformance-testing). |

[E2E confidentiality and delivery (#22)](https://github.com/loyalagents/hcp-spec/issues/22) is tracked separately, building on [the existing investigation (#18)](https://github.com/loyalagents/hcp-spec/pull/18). It is an open question, not an adopted protocol change.

## What is here

| Path | Contents |
|------|----------|
| `spec/2.0-draft-4/` | Draft 4 as published (frozen): the specification as four pages, for reading here: [Introduction](spec/2.0-draft-4/introduction.md), [Specification](spec/2.0-draft-4/specification.md), [Guides](spec/2.0-draft-4/guides.md) and [Path to v2 Final](spec/2.0-draft-4/path-to-v2-final.md), with their diagrams in `images/`. Introduction section I8 says which sections each reader needs |
| `spec/2.0-draft-3/` | Draft 3 as published (frozen), in the same layout |
| `spec/2.0-draft-4/source/`, `spec/2.0-draft-3/source/` | The Markdown source the Word document and the pages are built from, one file per page or section (`tools/restructure.py` lists them in order) |
| `spec/2.0-draft-2/` | Draft 2's source, in its own layout: `title_clean.md` and `s1.md` to `s27.md` |
| `schemas/2.0-draft-4/`, `schemas/2.0-draft-3/`, `schemas/2.0-draft-2/` | JSON Schemas (2020-12) for the objects and Core operations the specification lists (Draft 3: A.2; Draft 2: 25.2), plus the audit event, the discovery document and HTTP problem details |
| `examples/2.0-draft-4/` | Connected examples: test data beside a real statement, and one entry followed from storage to disclosure to audit log. Explained in the guides (G1.6, G1.7) |
| `tools/` | The build: the Word document, a redline between two drafts, the schemas, and the schema checks |
| `template/` | The Word template the build uses (styles only) |
| [docs/meetings/](docs/meetings/README.md) | Meeting notes and a simple template for HCP specification discussions |

The source files are the editing inputs for both the reading pages and Word builds. See the artifact table above for available downloads.

## Implementation repositories

Projects implementing or exploring HCP. Each repository documents its own scope
and compatibility.

| Repository | Description |
|------------|-------------|
| [Context Router](https://github.com/loyalagents/context-router) | Local-first personal memory application. See its [HCP integration notes](https://github.com/loyalagents/context-router/blob/main/docs/useful/HCP_INTEGRATION.md). |

To add a project, link its repository, briefly describe its purpose, and include
implementation documentation when available.

## The schemas

This inventory describes the Draft 4 schemas. Draft 3's frozen schema set remains available in `schemas/2.0-draft-3/`. Draft 2's schemas, in `schemas/2.0-draft-2/`, follow Draft 2's numbering (its 25.2 is Draft 3's A.2).

- Each schema's `$id` is under `https://hcp.example/schemas/<draft>/`. `hcp.example` is a placeholder namespace (section 1.7) and does not resolve. Resolve references locally, from the schema directory.
- Schemas are generally open: members the specification does not define are allowed, because a provider must preserve them (4.2, A.3). Where the text says a member is withheld, as for an entry's `id` in a disclosure (7.4), the schema forbids it. Exceptions include the closed `usePolicy` subtree, policy requests and rule views (4.2.6, 5.2.9, 5.4.4), delegated audit summaries (17.7), and the completion-only result (5.6), which contains exactly two fixed members. Retired purpose fields are rejected rather than preserved as extensions.
- Some rules relate members to each other in ways a schema cannot state. Selected checks in `tools/check_schemas.py` cover VC Evidence relationships (14.2), MCP structured/text consistency, and HTTP request and problem examples. Authorization, commit ordering, audit durability and other runtime rules remain implementation responsibilities.
- **Where a schema and the text differ, the text governs** (A.2). Please report a difference as an issue.

| Schema | Section |
|--------|---------|
| `entry.json` | 4.2, 11, 14 |
| `disclosure.json` | 7.4 |
| `grant.json` | 6.1.5 |
| `delegation.json` | 17.2 |
| `standing-rule.json` | 6.3 |
| `directive.json` | 6.4 (introduced in Draft 3) |
| `delivered-directive.json` | 6.4: a directive as a Context Client receives it (Draft 4) |
| `governance-attestation.json` | 6.5 (Draft 4) |
| `export.json` | 5.4.1, 9.4.8; introduced in Draft 3, with authorized audit views updated in Draft 4 (17.7) |
| `import-document.json` | 5.4.3: incoming envelope for per-entry validation (Draft 4) |
| `policy-rule-view.json` | 5.2.9, 5.4.4: limited view of one authorized rule (Draft 4) |
| `minimization-report.json` | 7.5 |
| `error.json`, `problem.json` | 5.5, 10.4; 9.7 |
| `operations/completion-result.json` | 5.6, 9.6 (Draft 4) |
| `operations/` | 5.2, 5.4.3, 5.4.4, 8.6, 9.4.13: request and result of query, get entry, create, revise and withdraw; reading one's own grant; reporting onward sharing; issuer and principal policy read/update; import; the disclosure summary; the delegations list |
| `audit-event.json`, `discovery.json` | 8.2, 17.7: stored events and authorized active/former-delegate summaries; 19: discovery |
| `common.json` | Shared definitions |

For stored audit records, including the Context Subject's full log, validate against `audit-event.json#/$defs/storedEvent`. The root schema also accepts authorized delegate summary views; acceptance by that union does not establish that a value is a complete stored event.

The schema checker validates the published schemas and selected examples enumerated in `tools/check_schemas.py`. Every JSON example it recognizes must parse. Selected concrete examples are validated in full; selected templates with `{placeholders}` are compared member by member. Coverage is not exhaustive: some HTTP examples and behavioral requirements are outside these checks. Passing them does not establish implementation conformance.

## Building and checking

Requires Python 3.10 or later and `jsonschema` (4.18 or later). The tracked-changes round trip also needs LibreOffice.

    pip install jsonschema
    make check     # regenerate and validate schemas, then check the selected examples
                   # (DRAFT=2.0-draft-2 for Draft 2; the default is the current draft)
    make docx      # build the Word document from the Markdown source
    make pages     # rebuild the four pages from the source (Draft 3 on)

`make check` also tests two rules a grant's schema cannot express: that its scopes grant nothing its `access` does not, and that a temporary grant lasts at most 24 hours. It also runs `tools/check_examples.py`, which follows the examples in `examples/` from stored entry to disclosure to audit event, and confirms that deliberate mistakes are caught. To check a grant of your own, validate it against the schema and then run `python3 -I tools/check_grant.py GRANT.json`, which exits with status 1 if either rule fails.

`tools/make_schemas.py` generates the schemas. Change it rather than editing the JSON by hand, then run `make check`.

Drafts 3 and 4 are frozen as published: do not edit their directories under `spec/` and `schemas/`. Draft 5 will have directories of its own; until they exist, propose a change as an issue. In the draft being edited, change the text in its `source/` directory, then run `make pages` and include the rebuilt pages in the same PR. CI regenerates the current draft's schemas and pages and fails if their tracked outputs differ. These are document and schema consistency checks, not runtime conformance tests.

## Licences

- The specification text (`spec/`) is licensed under [Creative Commons Attribution 4.0 International](LICENSE-SPEC.md).
- The schemas, tools and template (`schemas/`, `tools/`, `template/`) are licensed under the [Apache License, Version 2.0](LICENSE).
