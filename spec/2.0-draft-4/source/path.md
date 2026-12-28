# Path to v2 Final

This page says what remains open before v2 is final (P1), what changed from v1 (P2), and what each draft changed (P3). It is informative.

# P1. Roadmap

This section is written for all audiences, not only implementers. Pilot partners, policymakers, and anyone deciding whether HCP fits their use case need to know what remains open without reading the protocol sections. It is plain language, not requirements language. Each item below names where in this specification it will land, so that the roadmap points at a Part rather than a gap.

Draft 4 will take in comments on Draft 3, the findings of the HCP Development and Testing working group, Richard Whitt's (GliaNet) analysis of the fiduciary layer, and Turn.io's conformance suite. None had arrived when Draft 3 was assembled.

## P1.1 Before v2 Is Final

Δ CHANGED (v2-draft-4) --- Links the open questions #22 and #38 (#20, #49) and the deferred outcome-inference issue #75 (#38). Hard deletion and replay (#23) and in-flight reads (#2) are settled in this draft.

| Item | What remains open | Home |
|--------------------------------|------------------------------------------------------------------|------------|
| Permanent namespace | The placeholder hcp.example is replaced by a permanent namespace. The maintainers hope to secure hcp.me. | 1.7, Appendix A |

This table is not a complete readiness checklist. Open technical questions include [E2E confidentiality and delivery (#22)](https://github.com/loyalagents/hcp-spec/issues/22). Its remedies and implications for a final release remain subject to review. Draft 4 settles hard deletion and replay (#23) in 5.4.2 and 9.6.

Inference about out-of-scope memories through ordinary write, import and preview outcomes is tracked in [#75](https://github.com/loyalagents/hcp-spec/issues/75), with the current limitation described in 21.4. Permission-policy separation does not resolve that question. Draft 4 selects no new import permission, delegated-import ban or conflict-processing redesign.

Draft 4 settles [mutation authority (#38)](https://github.com/loyalagents/hcp-spec/issues/38): it separates content-write and policy authority, defines all-current-category revision/withdrawal checks, and introduces version-specific use policies with direct rule administration (4.2.6, 5.2.9, 5.4.4). This is not a claim of implementation conformance. Draft 4 also settles the handoff and ordering of an in-flight read (#2) in 6.2.2. Maintainers and implementers should revisit the open issues before treating the affected draft behavior as final.

## P1.2 Done in Draft 2

Every item planned for Draft 2 was done in Draft 2 (P3).

## P1.3 Done in Draft 3

Δ CHANGED (v2-draft-4) --- Inclusion is not evidence that every question is resolved (#20).

Draft 3 includes the planned sections and features summarized in P3. Inclusion is not evidence that every design question is resolved or every behavior validated; see the open questions linked in P1.1 and later work in P1.4.

## P1.4 Later

Δ CHANGED (v2-draft-4) --- The audit integrity format also covers redaction on hard deletion (#39). Records later policy extensibility, issuer delegation and bulk-history work (#38). New rows: approval under pre-agreed rules, relationship credentials, person-signed grant; per-read receipts and the signing key for export bundles added to existing rows (#32). A row for carriages outside the two bindings (#81). What a governance attestation could contribute to five open items (#79). A row for grant requests decided through the provider (#101). Rows for import continuation (#19) and paged export (#63); the signed export row notes standing (#21). The client conformance row notes governance attestations (#76).

| Item | What remains open | Home | Source |
|--------------------------------|------------------------------------------------------------------|--------------|------------|
| Portable issuer policy authorization | Standardized current client-to-issuer binding and explicit policy delegation, without upgrading existing attestation credentials or adding issuer inventory lookup. Initial direct access requires a verified provider-supported binding. | 3.6, 5.2.9, 13, 14.10 | [#38](https://github.com/loyalagents/hcp-spec/issues/38) |
| In-place widening of issuer terms | Whether an issuer may widen or remove its rule on an existing version in place, and how the Context Subject takes part when it does. Draft 4 permits only narrowing in place; widening needs a new attested version. | 4.2.6, 5.2.9 | [#38](https://github.com/loyalagents/hcp-spec/issues/38) |
| Policy changes across several versions | Explicit scope, preview, concurrent-change handling and partial-failure behavior for a bulk operation. Current single-version edits and the latest-version ceiling remain sufficient for the initial contract. | 4.2.6, 5.4.4 | [#38](https://github.com/loyalagents/hcp-spec/issues/38) |
| Additional restrictive policy types | Concrete recipient/other restriction semantics, controllers, composition and explicit support negotiation. Unknown security rules must never be ignored. | 4.2.6, Appendix A | [#38](https://github.com/loyalagents/hcp-spec/issues/38) |
| Automated conflict resolution | Resolving a conflict without the Context Subject's act: confidence-weighted resolution, or deprecation of stale inferences. It waits for pilots to report how often conflicts arise, how people resolve them, and how often they accept proposals (G1.2). A registered dimension vocabulary waits for the values pilots adopt. | 4.7, 15 | v1 §7.2; workshop |
| Cross-HCP federation | How two HCP instances share context. No new actor is needed: one provider acts as a client toward another. | A Federation Profile | v1 §7.5 |
| On-device and federated execution | Keeping sensitive context on the person's device. Core is unaffected. | G1.3 | v1 §7.4 |
| Named onward recipients | Naming in a grant the parties a client may pass context to, for categories above Low. Draft 3 allows onward sharing of Low-sensitivity context only, by a separate act at approval, optionally limited to named domains (3.12, 6.1.4). A second dimension beside sensitivity could be the recipient's accountability: Low-sensitivity context to anyone the person has not denied, as now, and above Low only to a named recipient that presents a governance attestation (#76) with duties running to the person. Whether Medium-sensitivity context should ever be shared onward is for pilot evidence to decide; 3.12's limit remains the default. | 17, a Federation Profile | D3c; GliaNet comments on Draft 3 |
| Client conformance | Draft 3 adds the first client claim, following directives (6.4). Further client claims, and third-party attestation that a client meets its claims. Draft 4 adds governance attestations for both operators (6.5), which are not conformance claims. Which schemes a provider recognizes remains its own decision, with an informative test in Appendix B; further client claims, and attestation that a client meets them, remain open. | 18.1 | DA6; GliaNet comments on Draft 3 |
| Audit compaction | Whether old `context.read` events may be compacted into summaries for each client. It waits for pilots to report what the read log costs (G1.2). Any compaction would have to keep, for each client and period, the categories, purposes, number of entries and retrievals, and the latest use-until: what the disclosure summary needs (8.6). | 8 | R3, AU1 |
| Emergency access | Whether a clinician, or another party in an emergency, may reach context the person has not granted, and on what terms. HCP has none today; the costs of that default are set out in 21.11. A candidate design to test in health pilots, not proposed text: access only by an operator attested in a clinical capacity (#76), logged, notified to the person at once, and reviewed afterward by the attester. Whether HCP should have emergency access at all is a values choice for the maintainers and the health pilots. | 6, 17 | SP11; GliaNet comments on Draft 3 |
| Assisted authorization | How a person with no device of their own approves a grant through someone else's, such as a health worker's tablet, and how strongly the person is identified when they do. Where the assisting worker's organization presents a governance attestation (#76), the log can record it, and the person has someone to hold to account for a grant she did not understand. That does not settle how strongly she is identified, which is the core of the item. | 6.1.6, G4 | Q33; GliaNet comments on Draft 3 |
| Deeper delegation chains | Whether a sub-delegate may delegate further. Families and care arrangements may want it, but each level makes it harder for the person to see who holds authority over their context, and for a delegate to stay accountable. Draft 3 allows one level (17.10). | 17 | DL1 |
| Permissive onward sharing | Whether onward sharing may go beyond what Draft 3 allows: Medium-sensitivity categories, or a directive set once rather than an election on each grant. Draft 3 allows Low-sensitivity context only, elected on the grant, with each share reported to the person's log (3.12, 5.2.8). Context passed on leaves the reach of revocation and use-until, and the receiving organization has no grant the person approved; in a sensitive category that would be dangerous. It waits on pilot evidence of how implementers use the Low tier. One suggested route is the recipient's accountability, not a relaxed sensitivity limit alone (see Named onward recipients). | 3.12, 6.4 | DA5, OS2; GliaNet comments on Draft 3 |
| Audit integrity format | A common format for hash chains and signed checkpoints, so that a person or auditor can check a log with one tool, including how a redaction on hard deletion is shown without breaking the chain (8.7); and whether a receipt the provider gives a client for each read, naming the event it recorded, should count toward a declared level. | 8.7 | C26; implementer feedback (Enkara) |
| Claim selection in grants | Letting a grant name the credential claims a client may receive, so that the person decides at approval rather than the provider at disclosure (14.9). | 6.1.5.1, 14.9 | V5 |
| Correction notices | Telling the clients that received an entry when the person corrects or rejects it, so a corrected inference does not live on in their copies. The audit log already records who received what (8.2). | 4.2.1, 8.6 | W4 (VTI comparison) |
| Recipient assurance | Whether a grant can require evidence about the receiving system before release, such as remote attestation of its execution environment, a declaration of its protection regime, or listing in a trust registry. A governance attestation by the receiving organization (#76) would be a fourth kind, and a different one: remote attestation shows what code is running, a registry shows who is listed, and a governance attestation shows who is legally answerable, and for what. It does not settle the technical integrity of the receiving environment; the kinds of evidence complement one another. | 6.1.5, 13 | W4 (Saturn paper, VTI comparison); GliaNet comments on Draft 3 |
| Signed export bundle | An export a receiving provider can verify came unaltered from the exporting provider (5.4.1, 5.4.3). Which key signs it (the exporting provider's, the person's, or both), and whether it can still be checked after the exporting provider is gone. Whether a verified export could carry standing to the receiving provider, which today it cannot (4.7.1). | 5.4 | W4 (VTI comparison); implementer feedback (Enkara); [#21](https://github.com/loyalagents/hcp-spec/issues/21) |
| Continuing a held entry on import | Whether import may advance a held entry to a later version, where the held version is identical to the supplied version of the same number and nothing later is held. Draft 4 rejects it (5.4.3). | 5.4.3 | [#19](https://github.com/loyalagents/hcp-spec/issues/19) |
| Paged or chunked export | Exports too large for one document (5.4.1, 5.4.3). | 5.4 | [#63](https://github.com/loyalagents/hcp-spec/issues/63) |
| Unlinkable credential disclosure | Disclosure that two presentations of one credential cannot link, such as the BBS cryptosuite, once it is a W3C Recommendation and verifiers support it (14.9). | 14.5, 14.9 | V5 |
| Approval under pre-agreed rules | Whether an agent, or a rule the person agreed in advance, may approve grants for them. This draft requires a person, the Context Subject or a delegate, to approve each grant, and standing rules only deny (3.2.2, 6.3, 17.4). A profile would have to say who answers for such approvals, what they may never approve (High-sensitivity categories, persistence, onward sharing), and how the person reviews and revokes them. | 6.1.6, 17, a new profile | ToIP Trust Tasks WG |
| Relationship credentials | Whether a verifiable relationship credential, such as those of the ToIP Decentralized Trust Graph work, can serve as the evidence for a delegation, or name the organizations a client may share onward with (17.2, 3.12). | 17, a Federation Profile | ToIP Trust Tasks WG |
| Carriages outside the two bindings | How a provider served only over another carriage, such as Trust Tasks over DIDComm or TSP, is identified and claims conformance; how a provider reachable only by its DID publishes its discovery document; and how a discovery document is tied to the provider's DID. Until then, such a carriage is outside both bindings, claims no binding identifier, and Core applies to it in full. | 1.5, 1.7, 18, 19, 21.7 | stormer78 (#53, #81) |
| Requests decided through the provider | A profile for grant requests that a client makes to the HCP Provider and the person decides through the provider, such as a Trust Task grant request. It builds on 13.7's requirements, so that an implementation meeting them remains conformant. Whether it may stand in for the OAuth Interop Profile for clients a provider does not operate is open, with how such a provider is identified (above). | 6.1.2, 12, 13.7 | stormer78 (#101) |
| Person-signed grant | A grant document the Authorizing Principal signs, bound to the terms shown at approval, so that a party other than the provider can check what was approved; and where its fingerprint appears in the grant and in `grant.issued`. Today a grant is the provider's record, governing every token issued under it (6.1.5). | 6.1.5, 8.1 | Implementer feedback (Enkara) |

Elicitation --- how applications draw context out of a person --- is out of scope and stays in the Guides.

v1 §7.12, specification architecture and the actor model, is resolved by this draft (1, 3).

## P1.5 Notes Carried from v1

Δ CHANGED (v2-draft-4) --- End-to-end encrypted storage described as an interface arrangement, pending pilot evidence (#20). The category registry split (#46). Wallet-attached storage is now Portable Web Spaces (#30).

**Conflict reconciliation.** Core requires that conflicts be detected and surfaced, and lets the Context Subject resolve them (4.7). Automated reconciliation --- merging, confidence-weighted resolution, deprecation of stale inferences --- has real consequences for trust, and getting it wrong would undermine the principle that the person owns their context. Draft 3 lets a provider or client propose a resolution, which only the person's act carries out (4.7.4), and sets out what every pair of declaration types changes (4.7). Automated resolution will be defined from pilot evidence on how often conflicts arise, how people resolve them, and how often they accept proposals (P1.4). Learning Economy Foundation reviewers noted that an inference is judged by what it was drawn from, and that HCP records a confidence value without recording its basis. Draft 3 adds that record, `assertion.basis` (4.2.5), shows it to the person when they resolve a conflict, and requires a proposal to say whether it weighed it (4.7.3, 4.7.4). A dimension may now be a concept from an external code system (4.2). A registered dimension vocabulary is still a candidate; the values pilots adopt are better evidence for it than anything specifiable in advance (G1.2).

**Category vocabulary.** The ten categories (4.5) are a starting point drawn from the Global Memory Workshop, not a validated registry. Known gaps include civic and public services context; a richer financial context for financial services pilots; cultural and linguistic context, which cuts across other categories; and research and professional credentialing. Learning Economy Foundation reviewers noted that `education_learner_profile` collapses mastery, learning history, and accommodations, which carry different sensitivity, and that family context may warrant its own category rather than sitting in `coordination_context`. Because categories are what grants are scoped to, each of these is a consent question before it is a taxonomy question. Cross-sector SME engagement and pilot evidence are the planned inputs. Richard Ng (Native) asked whether categories should be discovered rather than fixed in advance, and whether an entry could sit in several. His example is a statement that the person does not want to apply to tobacco companies, which belongs to `values_and_ethics` and to `work_context` alike. The client writing it may not know that a job-search agent reads `work_context`, so the choice of category has stakes the writer cannot see. Draft 3 lets an entry sit in several categories, with the consent rules in 4.5: a client assigns only categories it may write, and the person adds others. It also has discovery describe each category, so that clients and consent screens can show what it means (19). Categories that emerge from what people store, rather than being declared in advance, would need pilot evidence first. Draft 4 splits `purchase_history_preferences` into `shopping_preferences` and `purchase_history`, in category registry version 2, because a purchase inference filed as a Low preference could be passed on to merchants (4.5, #46).

**Credential format.** v1 permitted two securing mechanisms as a deliberate deferral (14.5). The wider identity ecosystem has moved toward selective-disclosure formats --- the EU Digital Identity wallet toward SD-JWT VC, ISO mDL toward mdoc --- in part because of the complexity of RDF canonicalization. Turn.io proposed profiling v1's Tier 2 on SD-JWT VC outright. That was not adopted, because SD-JWT VC is a distinct credential data model rather than a proof format, and adopting it would break the common envelope and the Open Badges alignment; permitting VC-JOSE-COSE obtains the canonicalization-free path and selective disclosure without either consequence. Draft 2 makes `eddsa-rdfc-2022` mandatory to verify, because it is what Open Badges verifiers already support, and keeps the others as options (14.5). Pilot evidence on which mechanisms were issued and verified, whether selective disclosure was exercised (14.9), and wallet and verifier support will inform whether v2 adds a second mandatory mechanism.

**End-to-end encrypted storage.** Relevance ordering (7.3), conflict detection (15), and server-side checks on content (5.2.3) assume the provider can read entry content. Draft 3 describes an interface arrangement: under the `storage_encryption` declaration `e2e`, those steps are performed within the Context Subject's trust domain, and the provider stores ciphertext (4.8). This arrangement remains under technical review (P1.1). Pilot evidence on how often that domain is unreachable will show whether the design holds (G1.2).

**Federation.** Learning Economy Foundation reviewers pointed to wallet-attached storage, which lets a person hold and share artifacts through a storage provider of their choosing. Whether an HCP instance can be one such store, or whether the two compose some other way, is an input to the federation design. Wallet-attached storage is now drafted as Portable Web Spaces (I11).

**What HCP does not prevent.** HCP limits what context a model receives and what it may write, and holds clients accountable for downstream use. It does not constrain a model's other capabilities. A general-purpose model with access to tools may take destructive actions whether or not its client conforms to HCP. Section 21 says so (21.1).

# P2. Changes from v1

v2 Draft 1 reorganized v1 rather than extending it. Its main changes:

- **Structure.** One linear document becomes six Parts, each with its own conformance identifier, so that a claim names exactly what an implementation supports (1).
- **Actors.** Roles, provenance layers, and fifteen actor invariants are defined before the data model (3). "User", "agent", and "system" give way to named roles.
- **Planes.** Governance operations --- grant management, the audit log, export, hard deletion, confirmation --- are reserved to the person's own management client and carried only over HTTP (1.6).
- **Conformance.** v1's three levels become composable claims and four packages (18).
- **Tiers.** v1's two tiers give way to one entry model: Tier 1's claim shape becomes the General Context Profile (11), and Tier 2 becomes the VC Evidence Profile (14).

Some v1 rules are reversed or relaxed:

- Accepting an inference records a confirmation instead of rewriting its declaration type to `person-declared` (3.8).
- `userVerified` is removed in favor of confirmation records (3.5).
- An application can no longer hard-delete an entry over MCP (5.4.2).
- Conflict detection moves to the Memory Manager Profile, required only of providers that accept inferred entries (4.7, 15).
- An implementation accepting applications operated by others now needs the HTTP Binding, not MCP alone (18.3).
- v1 entries are converted on import, with nothing upgraded (4.3).

Draft 2 specifies what Draft 1 deferred:

- **Entries.** One entry form, with content, assertion, classification, evidence and record kept apart; relationships between entries; a complete status lifecycle; and import (4, 5.4.3).
- **Authorization.** Purposes the person approves, structured authorization details, the OAuth security baseline, and standing rules (6, 13).
- **Disclosure.** Clients receive disclosures with grant-scoped references and a use-until time; revocation reaches the client, with notice to the person when it cannot; copies kept by law are declared in advance (7, 6.2).
- **Audit.** Structured events, a declared integrity level, and a disclosure summary for the person (8).
- **Credentials.** One mandatory signature format, credential status, selective disclosure, and Health and Education Context Profiles that meet v1's commitment (14, 16).
- **Delegation.** The Delegated Authorization Profile: guardians, caregivers and other delegates, with the person's override and the move to adult autonomy (17).

The changelog is in P3. A v1 → v2 section map recording where each v1 section went is available on request.

# P3. Changelog

Δ CHANGED (v2-draft-4) --- A 2.0-draft-4 row; the #49 and #38 working revisions are folded into it.

| Version | Date | Summary |
|----------------|----------------------|------------------------------------------------------------------|
| 1.0-draft-1 | July 3, 2026 | First circulated draft |
| 1.0-draft-2 | July 24, 2026 | Entry envelope restructured; a conformance level added; third declaration type; data minimization rewritten |
| 1.0-draft-3 | August 13, 2026 | Second round of pilot and partner feedback |
| 1.0-draft-4 | September 6, 2026 | Grant request; client attribution and authority; minimal response mode; optional metadata field; Common Envelope criterion loosened; issuer-signature note; specification architecture and actor model named as a v2 workstream. v1 froze at this draft. |
| 2.0-draft-1 | October 11, 2026 | Restructured into Parts with Core, bindings, profiles, and implementation guides; the actor and provenance model; per-Part conformance identifiers and packages; the corrections that restructuring touched. The invariant counts in 1.0-draft-4 are corrected: seven adopted, eight deferred. |
| 2.0-draft-2 | October 29, 2026 | One entry model with evidence, relationships and a status lifecycle; purposes and structured authorization; disclosures with use-until and revocation reach; Security Event Token notifications; structured audit and a disclosure summary; import; credential status and one mandatory securing mechanism; Health and Education Context Profiles; the Delegated Authorization Profile; standing rules; inputs from the October 2026 Portable Memory workshop. |
| 2.0-draft-3 | November 6, 2026 | Four pages: Introduction, Specification, Guides, Path to v2 Final; Terms and References. Several categories per entry, described in discovery; the basis and permitted purposes of an assertion; provenance on request. Conflict proposals and issuer-attested conflicts. Directives for agents and the first client claim. One level of sub-delegation, and delegated attestation. End-to-end encrypted storage. Onward sharing of Low-sensitivity context with the person's approval. Security and Privacy Considerations. An overview, worked use cases, a comparison with related protocols, and deployment patterns. Examples labelled by direction; concrete HTTP examples; RFC 3339 times. |
| 2.0-draft-4 | In preparation | Committed-write completion separated from response disclosure; a named purpose for create, revise and withdraw; HTTP soft withdrawal by POST; authorized HTTP retries and an unresolved-outcome response (#49). What the log records, and the status of implementations and open questions (#20). Content-write authority separated from versioned principal/issuer use-policy administration; authorized replacement and policy inheritance; lifecycle preservation, scoped audit views and safe conversion and import (#38, #51). An informative guide to carrying HCP as Trust Task documents, G6 (#83). Outcome inference remains open (#75). A grant request the person decides through the provider, beside OAuth, for any client (#101). Audit pages and cursors (#35); audit read parameters and results, and the request a grant answered (#61); absent, null and empty members (#62); how the disclosure summary combines grants and records categories (#43); errors for a revoked grant, a rejected version and several failed credentials (#59); the results of reading one's own grant and of hard deletion (#60); schema limits the text already sets (#8, #13, #16, #52). Import: entries already held (#19), subject identifiers and standing (#21), rules and directives under `categoryMap` (#24), the exporting provider's audit log (#26), per-entry outcomes and a declared size limit (#63). Optional governance attestations for Client and Provider Operators, with an informative annex on recognizing a scheme (#76, #77, #78); where accountability is evidenced (#80). Grants: an entry ceiling the person sets on each grant, 20 where they set none (#96); an end date on a persistent grant (#69); temporary grants described by their absolute expiry (#11); the full disclosure in the interaction patterns (#12). |

A v1 → v2 section map, recording where each v1 section went and listing every rule tightened in the move, is available on request.

*This document is a working draft developed under the Loyal Agents initiative, a joint venture of Stanford University and Consumer Reports. It has not been formally reviewed or endorsed by Stanford University, Consumer Reports, or any convening partner.*

*DRAFT --- Not for distribution*
