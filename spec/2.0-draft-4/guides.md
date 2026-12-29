> **DRAFT.** Human Context Protocol (HCP) v2, Draft Specification, version 2.0-draft-4. Pages: [Introduction](introduction.md) · [Specification](specification.md) · [Guides](guides.md) · [Path to v2 Final](path-to-v2-final.md)

# Guides

These guides are non-normative ([1.2](specification.md#12-layers)). Nothing in them is a requirement of this specification. Where a guide relies on a rule, it cites the Part that states it, and that statement governs.

HCP is a protocol, not a user experience pattern. How applications elicit context from people — onboarding interviews, reflective dialogue, passive capture — is outside this specification, and pilot teams should treat elicitation design as an implementation choice. Authorization interaction is different in kind: it is where consent is constituted, and 6.1.4 places requirements on it. The patterns in G4 illustrate those requirements; they do not extend them, and they say nothing about elicitation.

# G1. Pilot Onboarding

## G1.1 Recommended Sequence

**Availability.** This repository does not designate a validated reference implementation. Two independent test suites are available, and neither is part of HCP ([20.1](specification.md#201-suites-and-their-scope)). See the [artifact status](https://github.com/loyalagents/hcp-spec#drafts-and-available-artifacts) for available examples and implementation projects. Passing the schema and example checks does not show that an implementation conforms.

1. Build an HCP Provider, or choose an existing implementation and check what it claims in its discovery document ([19](specification.md#19-discovery-document)).
2. Choose a package ([18.2](specification.md#182-packages)). If every HCP Client the pilot uses is operated by the Provider Operator, the First-Party package is available. If any client is operated by another organization, Provider Interop is required ([18.3](specification.md#183-when-provider-interop-is-required)).
3. Register each HCP Client, identifying its Client Operator by an identifier and a name the person can recognize ([3.2.8](specification.md#328-client-operator-and-provider-operator)).
4. Define the category scopes the pilot needs ([6.1.1](specification.md#611-scope-naming-convention)).
5. Implement the bindings the package requires: the HTTP Binding, the MCP Binding, or both. MCP over stdio qualifies for First-Party only ([10.1](specification.md#101-scope)).
6. If the pilot will accept `model-inferred` entries, implement the Memory Manager Profile ([4.7](specification.md#47-conflicts), [15](specification.md#15-memory-manager-profile)).
7. Run a conformance suite that covers the binding or carriage the pilot uses, and check which draft it tests ([20](specification.md#20-conformance-testing)).
8. Walk pilot participants through the authorization flow before data collection begins ([G4](#g4-authorization-interaction-patterns)).

## G1.2 What Pilots Should Record

Several decisions in this specification are waiting on pilot evidence ([P1](path-to-v2-final.md#p1-roadmap)). Pilots can supply it by recording the following:

- **Which evidence the pilot tests.** Name the rung: protocol conformance ([20](specification.md#20-conformance-testing)); context quality, such as necessary against excessive disclosure, staleness and correction; task performance against a realistic baseline; outcomes for people; or institutional readiness. Passing conformance tests does not show that disclosed context was appropriate or that it helped anyone, and a pilot that tests one rung should not claim the next.
- **Shared measures for people.** So that pilots can be compared, record where you can: whether people repeat themselves less across AI applications, and how much setup time is saved; whether responses are more relevant; whether people understand what is held, who can see it, and how to correct or revoke it; whether they can find and fix inaccurate or outdated entries; and whether their trust changes. Compare against a simpler alternative, such as copying preferences between assistants by hand. Where possible, keep a replayable test: the same request answered with and without HCP context, to show whether the context changed the answer.
- **Audit volume.** How much storage the audit log used, and how much of it was `context.read` events ([8.1](specification.md#81-required-log-events)). One implementer of Draft 1 found read logging grew to several times the size of everything else held. Evidence of the cost is the input to any change in what read events record ([P1](path-to-v2-final.md#p1-roadmap)).

- **Custom categories.** Where a needed category is missing, define it as a URI under a domain you control ([4.5](specification.md#45-category-vocabulary)), document the category, and submit it for the vocabulary review.
- **Facets or categories.** Whether record or document types were distinguished as facets within an entry or as separate categories, and where people wanted finer control than a category gave them. Both approaches are conformant.
- **Dimension values.** The `classification.dimension` values the pilot used ([4.2](specification.md#42-entry)). No vocabulary is registered, and the values pilots adopt are the best evidence for one.
- **Use-until.** How long clients needed disclosed copies, and whether the floor of 1 hour and the ceilings of 30 days and 24 hours ([7.6](specification.md#76-use-until)) were too short or too long.
- **Conflicts.** How often conflicts arose, between which kinds of entry, and how people resolved them ([4.7.3](specification.md#473-resolution)); how often they accepted a proposal ([4.7.4](specification.md#474-proposals)); and how long conflicts stayed open. This is the input to automated resolution ([P1](path-to-v2-final.md#p1-roadmap)).
- **Onward sharing.** Onward sharing of Low-sensitivity context only ([3.12](specification.md#312-onward-disclosure)) is a starting point. Whether it covered what agents needed to tell the companies they dealt with, and where it did not, what they needed to tell them ([P1.4](path-to-v2-final.md#p14-later)).
- **Keeping both.** Whether people used "keep both" for conflicts ([4.7.3](specification.md#473-resolution)), or whether it hid conflicts that should have been settled.
- **Assisted authorization.** Whether people approved grants on someone else's device, and how ([P1.4](path-to-v2-final.md#p14-later), [G5.1](#g51-health-workers-recording-for-people)).
- **Residency.** Where context had to be stored and processed in a jurisdiction, and how the pilot met it ([G3.7](#g37-records-erasure-and-residency)).
- **Storage.** Whether the pilot's storage is end-to-end encrypted ([4.8](specification.md#48-encrypted-storage)), and if so how often the trust-domain component could not be reached when a request needed it, and how long requests waited.

## G1.3 On-Device and Operator-Blind Deployments

Core governs behavior at the interface boundary, not internal storage (Part I). A deployment that runs models on the person's device, or splits processing between device and server, is conformant if its behavior across a binding conforms. On-device execution changes nothing in Core. End-to-end encrypted storage is defined in 4.8, and G1.4 describes such deployments.

## G1.4 End-to-End Encrypted Deployments

Under `e2e`, the HCP Provider stores ciphertext, and a component the person controls does the work that needs to read it ([4.8](specification.md#48-encrypted-storage)). That has consequences a deployment should plan for.

- **Reachability.** A query needs the trust-domain component. Where it runs on a phone that is off or out of coverage, the query fails with subject unavailable and the client tries later. Deployments where people are often offline, or share devices, should weigh this before choosing `e2e` ([G3](#g3-health-guide)).
- **Keys.** If the person loses every copy of their keys, their content is lost with them. Recovery that does not hand the keys to the operator needs designing; the patterns below are a starting point.
- **What the operator still sees.** Categories, timing and provenance stay readable ([4.8](specification.md#48-encrypted-storage)). For some people, which categories they hold is itself sensitive; `e2e` does not hide it.
- **Erasure.** Destroying keys is a dependable way to make content unrecoverable, backups included ([5.4.2](specification.md#542-hard-deletion)).

**Recovering keys.** Each pattern trades one risk for another, and a deployment may combine them.

| Pattern | What the operator sees | Main risk |
|---|---|---|
| **Several of the person's own devices** each hold the keys, and a new device gets them from an existing one | That a device was added | All the devices are lost together, or the person has only one |
| **A recovery key** the person writes down or stores elsewhere | Nothing, or an encrypted backup it cannot read | The key is lost, or someone finds it. Whoever holds it can read everything |
| **A trusted contact** holds a recovery share, released after a waiting period | That recovery was asked for, and perhaps who the contact is | The contact misuses it, or is pressed to. This matters most where the contact is someone the person needs protection from |
| **A split key**, where any three of five contacts or devices, for example, can restore it | That recovery was asked for, and perhaps how many shares exist | Enough holders act together, or too few can still be reached |

Whichever is used:

- Tell the person on every channel they have when recovery starts, and let them stop it. A waiting period helps only if they hear about it.
- If the operator holds one share, make sure it cannot complete recovery alone, or with others it controls. Otherwise the storage is not `e2e` ([4.8](specification.md#48-encrypted-storage)).
- Let the person change or remove a contact at any time, and replace the keys when they do.
- Try recovery with the person at setup, and say plainly what is lost if it fails.

## G1.5 Keeping the Audit Log Whole Through a Crash

A provider declares whether its audit log is durable at once, or within a stated window for reads ([8.4](specification.md#84-durability)). Checking how ordinary transactions are committed is not enough: a storage engine can also write when it is first set up, when it is opened, and when it recovers from a crash. Before a pilot starts, answer four questions:

1. **What can write before the first ordinary transaction?** List the steps from opening the store to serving a request, and the durability settings in force at each. Some engines repair themselves on opening, before settings made later apply. SQLite, for example, can replay a journal left by a crash the first time the database is read, so set its synchronization options before that.
2. **What must be true before the first request is served?** Recovery is complete, entries and events agree, and everything is durably stored. If any step fails, refuse to start.
3. **Can setup be interrupted safely?** A half-finished setup should be recognizable as such, and trying again should not repeat what was done.
4. **What has been tested?** Stop the process at each point below, restart it, and compare the entries with the log. Stopping a process is not the same test as cutting the power. Say which was done.

| The process stops | After restart |
|---|---|
| Before the event is written | Nothing was disclosed or changed, and there is no event |
| Before the transaction commits | The change and its event are both gone |
| After the commit, before the reply is sent | The change and its event both remain. The event records that the operation took place, not that the reply arrived ([5.6](specification.md#56-completion-and-response-disclosure), [8.4](specification.md#84-durability)) |
| Within a declared window for reads | Recent `context.read` events may be missing, as the provider has told the person ([8.4](specification.md#84-durability)). No other event type may be |

## G1.6 Test Data and Real Statements

A pilot often starts with test data and later sets up real people. The two are recorded differently, because provenance says who said something and how that was established (3.5–3.7). Approving an installation or a data migration is not evidence that a person said anything.

| | Test data | A statement the person approved |
|---|---|---|
| Whose record | A test subject, never a real person | The person's own |
| Who submits it | A test data loader | A Management Client the person has signed in to |
| What the person does | Nothing | Reads the exact statements, and approves writing them |
| `assurance` | `unverified` | `authenticated` ([3.7](specification.md#37-statements-attributed-to-the-context-subject)) |
| `confirmations` | None | None. Approving a statement as it is written is not a confirmation ([3.8](specification.md#38-confirmation)) |
| `source` | Says that it is test data | Says how the person gave it |
| `assertedAt`, `recordedAt` | When the loader ran | When the person approved it, and when it was recorded |

- Do not turn test data into real statements by changing these values. Ask the person, and write new entries.
- Give the setup client a temporary grant for writing, and end it when setup is done ([5.2.7](specification.md#527-relinquish-own-grant)).
- If the reply to a write is lost, retry with the same `Idempotency-Key`, so that nothing is written twice ([9.6](specification.md#96-idempotency)).

Both entries are in full in [test-data-and-statement.json](https://github.com/loyalagents/hcp-spec/blob/main/examples/2.0-draft-4/test-data-and-statement.json).

## G1.7 Following One Entry

The same entry takes three forms: what the provider holds, what a client receives, and what the log records. Confusing them can leak identifiers or leave the log incomplete, and a schema alone does not always catch it, because a query result may hold either stored entries or disclosures depending on who asked ([5.2.1](specification.md#521-query)).

[one-entry-followed.json](https://github.com/loyalagents/hcp-spec/blob/main/examples/2.0-draft-4/one-entry-followed.json) follows two entries through two reads: one by a trip planner, and one by the person's own assistant, whose grant includes `provenance`.

| | Stored entry ([4.2](specification.md#42-entry)) | Disclosure ([7.4](specification.md#74-disclosures-to-context-clients)) | Audit event ([8.2](specification.md#82-log-entry-structure)) |
|---|---|---|---|
| The entry is named by | `id` | `ref`, different under each grant | `id` |
| Content | Whole | As stored | Never |
| Who said it, and through what | Whole provenance | `standing` only. With `provenance`, also names, the kind of source, and times ([7.4.1](specification.md#741-provenance-on-request)) | Never; `provenance: true` marks that it was given |
| Members HCP does not define | Kept | Kept inside `content`, `assertion` and `evidence`. Withheld elsewhere | Not copied |
| Relationships | Whole, with who asserted each and when | Only to entries in the same response, by `ref` | Not recorded for a read |
| Directives | Held separately, whole | `action`, `effect`, `text` and `categories`, with the result ([6.4](specification.md#64-directives)) | Their identifiers, in `data.directives` |

One stored entry carries a member called `standing`, added by the client that wrote it and claiming the highest assurance. The provider keeps it, as it keeps any member it does not define ([A.3](specification.md#a3-extension-points)), and gives it no effect: the `standing` it discloses is worked out from its own record. A Management Client that shows a person such members should keep them apart from what the provider established.

`python3 -I tools/check_examples.py`, in the repository, checks the example, then breaks it in more than a dozen ways and confirms that each is caught.
# G2. Education Guide

This guide assembles Core, the General Context Profile ([11](specification.md#11-general-context-profile)), the Education Context Profile ([16.4](specification.md#164-education-context-profile)), and the VC Evidence Profile ([14](specification.md#14-vc-evidence-profile)) for education pilots.

## G2.1 Where Learner Context Goes

v1's education example carried a learner's mastery, goal, pacing, learning preferences, and accessibility needs inside one credential. In v2 they are separated by who asserts them and what evidence supports them.

| Content | Entry | Category | Declaration type | Context Asserter |
|------------------------------------|-------------------------------|------------------------------|--------------------|------------------------------|
| Mastery of a skill, with a score | An Open Badges 3.0 credential as the entry's content ([14.4](specification.md#144-example)) | `education_learner_profile` | `issuer-attested` | The issuing platform |
| Current placement level | A statement where the platform writes for itself ([16.5](specification.md#165-when-an-issuer-writes-for-itself)), or a credential as the content | `education_learner_profile` | `issuer-attested` | The assessing platform ([3.7](specification.md#37-statements-attributed-to-the-context-subject)) |
| Goal, such as a placement exam in eight weeks | A statement ([11](specification.md#11-general-context-profile)) | `goals_and_constraints` | `person-declared` | The learner |
| Pacing and learning preferences | A statement ([11](specification.md#11-general-context-profile)) | `education_learner_profile` | `person-declared` | The learner |
| Accessibility needs relevant to learning | A statement ([11](specification.md#11-general-context-profile)) | `education_learner_profile` | `person-declared` | The learner |

Category determines which grants reach an entry ([4.5](specification.md#45-category-vocabulary)). Placing the goal in `goals_and_constraints` means a tutoring client needs that scope as well, and the learner sees it requested as a separate category. A pilot that wants the goal read under the learner-profile grant alone can place it in `education_learner_profile`.

Accommodations and accessibility needs may carry a different sensitivity from mastery data. Whether they warrant a category or facet of their own is part of the vocabulary review ([P1](path-to-v2-final.md#p1-roadmap)); pilots should record what they chose.

## G2.2 Example: Pacing Stated in a Tutoring Application

The learner tells a tutoring application how much time they have to study. The application, a Context Client, writes the statement. Because nothing establishes that the learner made it, the HCP Provider records assurance `unverified` ([3.7](specification.md#37-statements-attributed-to-the-context-subject)). The learner can confirm it later through a Management Client ([3.8](specification.md#38-confirmation)).

The example shows the entry the HCP Provider then holds. It is not the request, which leaves out everything the provider assigns, such as the status, the version and most of the provenance ([5.2.3](specification.md#523-create)). Nor is it what another client receives, which is a disclosure ([7.4](specification.md#74-disclosures-to-context-clients)).

**Example: the resulting entry, as the HCP Provider holds it**

    {
      "@context": ["https://hcp.example/contexts/v2"],
      "schema": "https://hcp.example/spec/entry/2.0-draft-4",
      "id": "urn:uuid:3e8d2f61-0a4b-4c7e-9d15-6b2a8f0c4e97",
      "type": ["ContextEntry"],
      "subject": { "id": "did:example:subject-b7e2", "relationship": null },
      "content": {
        "profile": "https://hcp.example/spec/profiles/general-context/2.0",
        "value": "On weekdays I can study for 25 to 30 minutes; on weekends, about an hour.",
        "language": "en"
      },
      "assertion": {
        "declarationType": "person-declared",
        "confidence": null,
        "validUntil": null
      },
      "classification": {
        "categories": ["education_learner_profile"],
        "dimension": "study_time"
      },
      "evidence": [],
      "usePolicy": { "rules": {} },
      "record": {
        "status": "active",
        "version": 1,
        "provenance": {
          "assertedBy": { "id": "did:example:subject-b7e2", "assurance": "unverified" },
          "assertedAt": "2026-02-03T17:20:00Z",
          "source": "conversation-id:tutor-5521",
          "submittedByClient": {
            "id": "https://mathkingdom.example.edu/clients/tutor",
            "name": "Math Kingdom Tutor",
            "operator": { "id": "https://mathkingdom.example.edu", "name": "Math Kingdom" }
          },
          "authorizedUnder": "urn:uuid:8a6c4e21-7f3d-4b90-a2e8-1c5d9b7f3a06",
          "recordedByProvider": "https://provider.example",
          "recordedAt": "2026-02-03T17:20:04Z"
        }
      }
    }

A learning preference ("Worked examples first; graphs help; progressive hints") and an accessibility need ("Large text and high contrast") are written the same way, each as its own entry with its own dimension, so the learner can correct or delete one without touching the others.

## G2.3 Credentials

- Mastery and achievement credentials are Open Badges 3.0 credentials under the VC Evidence Profile ([14.4](specification.md#144-example)). v1 committed that VC Evidence would be required for education pilots at v2. The Education Context Profile meets it: a school's or a platform's record carries a credential, unless it writes for itself, as below. What a learner says about themselves does not need one ([16.3](specification.md#163-how-v1s-commitment-is-met), [16.4](specification.md#164-education-context-profile)).
- A school or a platform that the provider has authenticated can record its own working information, such as a placement level or a note on progress, with no credential ([16.5](specification.md#165-when-an-issuer-writes-for-itself)). Such information changes often, and is mostly used where it was recorded. The provider should be able to show how it established that a teacher's account is the school's.
- What the learner may need to show elsewhere, such as a badge, a certificate or a completed course, should be signed ([16.5](specification.md#165-when-an-issuer-writes-for-itself)). A new school or an employer can check a signed record itself, and it still verifies after the learner moves to another provider.
- Where credentials are intended to be verified outside the pilot, prefer the embedded Data Integrity mechanism ([14.5](specification.md#145-securing-credentials), [16.4](specification.md#164-education-context-profile)). It has the broadest support among current wallets and verifiers, and 1EdTech notes that less common proof mechanisms may not be accepted everywhere.
- For payloads inside education entries, established objects exist and should be considered before anything bespoke: xAPI statements and IEEE LearnerState objects for learning activity and state, the Comprehensive Learner Record and Open Badges 3.0 for achievement, and 1EdTech's Competencies and Academic Standards Exchange (CASE) for the competency frameworks they refer to. Pilots should record which payload shapes they used ([P1](path-to-v2-final.md#p1-roadmap)).
- A large Comprehensive Learner Record and a set of granular Open Badges can carry the same information with different consent properties. The bundle is a single share-or-not decision; the unbundled set can be released piece by piece. A narrowed grant ([6.1.5.1](specification.md#6151-narrowed-grants)) is one way to release part of a bundle without splitting it. A credential secured with `ecdsa-sd-2023` is another: the provider can disclose only the claims a request needs ([14.9](specification.md#149-selective-disclosure)). Pilots should record which form they encountered and whether learners wanted finer control than it allowed.

## G2.4 Guardian Consent

In Core, the Authorizing Principal is the Context Subject ([3.3](specification.md#33-co-location-and-delegation)). A grant a parent or guardian authorizes for a learner is conformant under the Delegated Authorization Profile ([17](specification.md#17-delegated-authorization-profile)):

- The guardian is a delegate. The Authorization Service establishes the delegation and records its basis, such as an enrollment record or the school's own attestation of the relationship ([17.3](specification.md#173-basis-of-authority)). A school is never the delegate: it acts through its HCP Clients under the grants the guardian authorizes ([17.1](specification.md#171-scope)).
- Scope the delegation to what the deployment needs, typically `education_learner_profile` and `goals_and_constraints`. A learner's `health_context` is in scope only where the basis covers it ([17.4](specification.md#174-scope-and-grants-under-a-delegation)).
- Set `term.atMajority` for a guardian of a minor. At the age of majority every grant the guardian authorized lapses, and the learner sees a summary of the delegated period and re-authorizes what they want ([17.6](specification.md#176-ending-a-delegation)). The guardian keeps read access to the record of the grants they authorized ([17.7](specification.md#177-audit-access)).
- Whether the learner may also authorize grants, and from what age, is a deployment decision under the law that applies ([17.5](specification.md#175-the-context-subjects-override)). The learner can always revoke a grant made for them.
- Pilots holding v1 guardian grants carry them over with an unspecified basis, and establish new delegations under 17.2 before issuing new grants ([17.8](specification.md#178-grants-carried-over-from-v1)).
# G3. Health Guide

This guide assembles Core, the General Context Profile ([11](specification.md#11-general-context-profile)), the Health Context Profile ([16.2](specification.md#162-health-context-profile)), and the VC Evidence Profile ([14](specification.md#14-vc-evidence-profile)) for health pilots.

## G3.1 Sensitivity and Token Lifetimes

The Health Context Profile requires every entry in `health_context` to be treated as high-sensitivity regardless of content, and recommends that access tokens under a grant including `health_context` not exceed one hour ([16.2](specification.md#162-health-context-profile)).

The reason for shorter tokens is exposure. Revocation invalidates authorization evidence at the HCP Provider immediately ([6.2.2](specification.md#622-revocation-propagation)), but a token that has leaked, or that a resource server cannot check against revocation at once, is accepted until it expires. A shorter lifetime narrows that window. How immediate invalidation is achieved for self-contained tokens is open ([P1](path-to-v2-final.md#p1-roadmap)).

## G3.2 Documents That Arrive Before a Grant

Clinical documents often reach a deployment before the person has authorized anything. Core requires that such content produce no entry, no audit event on the Context Subject's log, and no state visible to a Context Client ([4.6](specification.md#46-content-received-before-a-grant)).

The specification does not mandate a holding mechanism, but a safe pattern is a custody area outside the HCP data model — an operator-side inbound queue — that holds the raw document, writes no HCP entry, exposes nothing to any HCP Client, and is drained into the instance only once the Authorizing Principal has authorized the relevant category. An item that is never authorized is never ingested, and is disposed of according to the Provider Operator's retention policy. The property to preserve is that an ungranted document is not yet part of the person's context.

## G3.3 Facets Within the Category

A health pilot may scope grants to `health_context` while distinguishing prescriptions, laboratory results, and clinical notes inside the entry, as facets. Both facets and separate categories are conformant. A narrowed grant ([6.1.5.1](specification.md#6151-narrowed-grants)) can restrict a grant to one facet, for example `"narrowedTo": { "documentType": ["prescription"] }`. Pilots should record which approach they took and whether people wanted finer control than it gave them ([G1.2](#g12-what-pilots-should-record)).

## G3.4 Clinical Assertions and the Person's Own Statements

A model's inference about the person's health is not disclosed to any client until the person confirms it ([16.2](specification.md#162-health-context-profile)). A deployment that infers, for example, that a patient stopped a medication writes the inference as `model-inferred` and asks the person to confirm it, as Turn.io's maternal-health pilot does.

What a clinician or a clinical system records for a clinic is `issuer-attested`, with the clinic as its asserter ([4.4](specification.md#44-declaration-types), [3.2.6](specification.md#326-context-asserter)). Where it contradicts an unconfirmed inference, the inference is held back ([4.7](specification.md#47-conflicts)). Where it contradicts something the person has declared, neither is held back and the conflict is never settled by the provider: it is shown to the person, who decides what to do ([4.4](specification.md#44-declaration-types)). Which should prevail is a domain judgment, and this is the case most likely to matter in health pilots. Evidence from them is the intended input to automated resolution ([P1](path-to-v2-final.md#p1-roadmap)).

## G3.5 Credentials

v1 committed that VC Evidence would be required for health pilots at v2. The Health Context Profile meets it: a clinic's assertion carries a credential, as its content or in support, and its status is checked at least hourly ([16.2](specification.md#162-health-context-profile), [14.7](specification.md#147-credential-status)), unless the clinic writes for itself, as below. What the person says about their own health does not need one.

- **A clinic with no means to sign.** A nurse who signs in to the provider's own inbox, under an account her clinic authorized, can record a referral as `issuer-attested` with no credential ([16.5](specification.md#165-when-an-issuer-writes-for-itself)). The entry names the clinic as its asserter, with assurance `authenticated`. The provider should be able to show how it established that the account is the clinic's.
- **Everyone else needs a credential.** A clinical system or an application that writes on a clinic's behalf carries one, even where the clinic authorized it. Pilots that depend on such systems should plan for issuance early.
- **Signing is still worth planning for.** An unsigned record can be checked only by asking the provider that recorded it. A signed one can be checked by any clinic, employer or insurer the person shows it to, and still verifies after the person moves to another provider.
- Every VC Evidence implementation verifies `eddsa-rdfc-2022` ([14.5](specification.md#145-securing-credentials)). An issuer that secures credentials with VC-JOSE-COSE, which avoids RDF canonicalization, should check that the providers its pilots use declare it in `vc_securing` ([19](specification.md#19-discovery-document)).

## G3.6 HIPAA

HIPAA compliance requirements sit outside the scope of this specification and must be addressed at the implementation layer.

## G3.7 Records, Erasure and Residency

Three questions recur in health pilots: what a clinic keeps, how data is erased, and where it lives.

- **Clinical records.** A clinic that must keep what it receives in its medical record declares that obligation at registration. The person is told before approving, and again at revocation, that revoking will not remove it ([6.2.5](specification.md#625-copies-kept-under-a-legal-obligation)). Declare it; an undeclared retention is not covered.
- **Erasure.** Hard deletion removes an entry for good ([5.4.2](specification.md#542-hard-deletion)). Destroying the keys under which an entry is encrypted meets it, provided the entry can no longer be recovered from any replica or backup.
- **Residency.** Where the person's context must be stored and processed in their jurisdiction, that is a property of the deployment, and nothing in this specification prevents it. Pilots should record residency requirements they met ([G1.2](#g12-what-pilots-should-record)).

For payloads inside health entries, established code systems such as HL7 FHIR resources and terminology and SNOMED CT should be considered before anything bespoke. Pilots should record which they used; they are inputs to a dimension vocabulary ([P1](path-to-v2-final.md#p1-roadmap)).
# G4. Authorization Interaction Patterns

Nothing in this section is a conformance requirement, and an implementation satisfying 6.1.4 and 6.1.6 by other means is fully conformant. It exists because those sections state requirements as outcomes, and implementers reasonably ask what satisfying them looks like.

In every modality, what the Authorizing Principal is told before they act is set by 6.1.6, and the patterns below say "the disclosure" for all of it: not only the categories, actions, duration, client and Client Operator, but also the purposes, the longest time a disclosed copy may be used, the entry ceiling, whether the client claims to follow directives, and every conditional notice that applies, such as declared legal retention, a standing rule's exclusion, provenance or policy access, a governance attestation, and onward sharing. The list in 6.1.6 is the complete one; a pattern that speaks or shows less does not satisfy it.

**Graphical**

*Satisfying:* a two-step flow in which the person confirms the grant and is then separately offered persistence; a single screen on which the person must choose how long access lasts, temporary among the choices and none selected, before the confirm control can be used; or a control defaulting to off, labelled with the consequence rather than the mechanism — "Keep access until I turn it off" rather than "Elect persistent grant."

*Not satisfying:* a pre-checked box; persistence bundled into the primary confirmation control; a label describing the protocol rather than the effect on the person.

**Messaging**

*Satisfying:* the grant is confirmed by an explicit reply, and persistence is offered afterwards as a distinct question requiring its own reply.

*Not satisfying:* a single reply carrying both, such as "reply YES to allow access and remember this next time."

**Voice**

*Satisfying:* the system speaks the disclosure and takes confirmation; persistence is asked separately.

*Not satisfying:* a single affirmative accepted at the end of a long combined disclosure.

*Spoken agreement on a voice call.* The system speaks the disclosure, pauses, and asks the person to say a word or phrase to confirm the grant. Persistence, if offered, is a second spoken question after the grant is confirmed. The spoken confirmation is recorded as the affirmative act, and the modality is recorded in the `grant.issued` event ([6.1.6](specification.md#616-authorization-is-distinct-from-authentication)).

*Voice call paired with a messaging channel.* The disclosure is spoken, and confirmation is completed by a reply in an associated messaging channel — a two-tap confirm-and-then-persist in the messaging thread — so the person has a written record of what they agreed to alongside the spoken disclosure. Grant and persistence remain two distinct acts across the two moments.

*Plain-phone keypad.* Where the person has only a basic handset, the disclosure is spoken and confirmation is a keypad entry: one key to confirm the grant, and, only if persistence is offered, a separate subsequent key-press for persistence after a distinct spoken prompt. A single key-press never confirms both, because 6.1.4 does not permit a single act to both authorize access and elect persistence.

**LLM-mediated**

*Satisfying:* the assistant states what is being requested and for what purpose, obtains confirmation, and then in a separate turn asks whether access should persist beyond the current interaction.

*Not satisfying:* inferring persistence from the person's enthusiasm, from a general instruction such as "you can remember things about me," or from prior grants to other clients. A model's reading of the person's intent does not satisfy an authorization requirement ([3.11](specification.md#311-actor-invariants), invariant 6).

**Entries in more than one category.** An entry can be in several categories ([4.5](specification.md#45-category-vocabulary)), and a standing rule reaches it through any of them ([6.3](specification.md#63-standing-rules)). An entry in both `work_context` and `health_context` is therefore withheld from an operator the person has denied health context, even under a grant for work context alone. A person may not expect this, and the screens where it matters can say so:

- *Setting the rule:* "This also hides anything that is partly about your health, even from apps you let see your work context."
- *Approving a grant the rule partly covers:* "Some of your work context is also about your health. Because of your rule, this app will not see those parts."

Saying so does not change what is withheld; it lets the person understand why an application sees less than the grant's categories suggest.

**Confirming an inference in conversation.** Confirming an entry is a governance operation ([3.8](specification.md#38-confirmation)), so a client cannot record the person's answer as a confirmation. It records what they said instead:

- *Assistant:* "I noted you prefer morning meetings. Is that right?" *Person:* "Yes, mornings are better."
- The client creates "Prefers meetings before noon" as a `person-declared` entry that `supersedes` its inference, where its grant lets it replace that entry ([4.2.6](specification.md#426-use-policy-and-permitted-purposes)). The inference becomes `deprecated` ([4.2.3](specification.md#423-relationships)).
- Where the person corrects it ("only on Mondays"), the new entry states the correction.

The new entry is `unverified` unless the Authorization Service obtained the person's confirmation when it was written ([3.7](specification.md#37-statements-attributed-to-the-context-subject)). To give it standing in a conflict, the person confirms it through a Management Client ([3.8](specification.md#38-confirmation)).

**The person's own language.** A client registered its purposes in English, and the person reads Spanish. The purpose code stays the same, and the description is what the person must understand ([6.1.5.2](specification.md#6152-purposes)).

- **Who translates.** Either side can. The client can send a description in the language the person uses with it, or the Authorization Service can translate the one it received.
- **What was approved.** The person approved the wording they saw. The grant's `description` for the purpose holds that wording, and not the original it was translated from ([6.1.5](specification.md#615-grant-representation)).
- **Same meaning.** A translation that says more, or less, than the original misleads the person. Where the Authorization Service cannot translate a purpose reliably, it is better to refuse the request than to show a description the person cannot read.
- **Everything else too.** Category names, durations and warnings in the disclosure ([6.1.6](specification.md#616-authorization-is-distinct-from-authentication)) need the same care. A translated purpose among English warnings is not informed approval.

A grant carries one description for each purpose. Carrying several languages is later work ([P1.4](path-to-v2-final.md#p14-later)).

**Something another person said.** What a private person tells a client about the Context Subject is recorded only once the Context Subject states or confirms it ([3.7](specification.md#37-statements-attributed-to-the-context-subject)). Sam's flatmate tells Sam's household assistant that Sam is away every second weekend. The assistant records nothing yet, and asks Sam:

- *Assistant:* "I heard you're away every second weekend. Should I remember that?" *Sam:* "Yes, until June."
- The client creates "Away every second weekend until June" as a `person-declared` entry. It is Sam's statement, `unverified` as in the pattern above.
- Where Sam says no, or does not answer, nothing is recorded.

**A test across modalities.** Could a person who wanted temporary access end up with persistent access without having done something specifically to choose it? If so, the pattern does not satisfy 6.1.4, whatever its form.

**Use-policy outcomes.** The rules in 4.2.6, with those on conflicts ([4.7](specification.md#47-conflicts)), issuer policy access ([5.2.9](specification.md#529-issuer-policy-access)), completion ([5.6](specification.md#56-completion-and-response-disclosure)) and delegated scope ([17.4](specification.md#174-scope-and-grants-under-a-delegation)), produce the following outcomes. They are worked cases, useful as tests; the requirements are those in the sections cited.

| Case | Outcome |
|---|---|
| Old assertion is care-only; a separately authorized correction uses a disjoint execution purpose | The correction may commit; content disclosure still requires all applicable limits. |
| Principal or issuer rule is empty | No content disclosure; otherwise-authorized content mutation and targeted policy administration remain possible. |
| App has write authority for only one of two current categories | Whole-entry revision/withdrawal is denied without revealing the hidden category. |
| An issuer has write authority over a person's entry and tries to revise it into its own attestation | Denied; the attestation must be a separate entry. |
| Person creates an explicit superseding correction to a care-only principal rule | The correction inherits care-only; an issuer rule on the old assertion is not copied. |
| Replacement supersedes two targets, one care-only and one research-only | The principal intersection is empty; the authorized write may commit but no content disclosure is allowed. |
| Replacement targets include an already deprecated entry whose principal rule is care-only | Its care-only rule still contributes; prior deprecation does not bypass inheritance. |
| Target policy narrows before replacement commit | The replacement inherits the narrowed current rule; a later target change does not alter it. |
| App can read a partial-category target but cannot write all its categories | An informational relationship may be accepted; every `supersedes` is denied, even if the target's status would not change. |
| Same model writes a contradictory correction without an authorized `supersedes` | Ordinary conflict handling applies; the newer inference does not automatically replace the older one. |
| Authorized replacement also contradicts its target | That pair does not quarantine the replacement; unrelated conflicts still apply. |
| Client guesses the target's asserter ID while asserting `supersedes` | Matching and nonmatching IDs have the same replacement authority, inheritance and lifecycle rules. |
| Target is superseded while suspended, or suspended after deprecation | `record.deprecated: true` travels with it; lifting suspension cannot revive the superseded entry, including after export/import. |
| Replacement was conflicted only because of the pair it supersedes | It becomes active when no other unresolved conflict or lifecycle restriction remains. |
| Person confirms an entry already deprecated by a replacement, with no unresolved conflict | Confirmation is recorded without clearing deprecation, making the entry active, or reapplying the resolved pair's status effects. |
| A revision or superseding write cannot establish a required inherited principal restriction | The whole write is denied; unknown does not mean unrestricted. |
| Person accepts an inference in an unresolved conflict with an issuer attestation | Acceptance deprecates neither entry; other conflicts and lifecycle limits still apply. The remaining disagreement may be closed by keeping both or by an ended-resolution transition. |
| Education delegate's confirmation would deprecate a health-only peer | The whole confirmation is denied without changing either entry or revealing the peer. |
| Delegate imports education-only data using an ID held with health categories | Scope is checked before duplicate/content/policy comparison; the entry is opaquely rejected. |
| Delegate covers education but an entry also has health context | Policy access, whole-entry inspection/export and recategorization cannot reach it through that delegation. Removing the health category is not a bypass. |
| Issuer identity is recorded with unverified assurance | Its restrictions still inherit by exact recorded issuer ID; this grants no direct policy authority. |
| Detailed version 1 is care-only; version 2 permits research | Research may reach version 2, not version 1. |
| Person narrows the latest principal rule and later restores it | Historical access narrows; affected retained responses never revive, although fresh requests can become eligible. |
| Issuer policy change commits before its grant is revoked, but reply follows revocation | Only original-channel completion may be returned; no rule state or resource headers. |
| Two policy edits leave the content version unchanged, or rule values go A to B to A | The old rule-change token fails after current authorization; no stale overwrite. |
# G5. Deployment Patterns

This section is informative. Each pattern describes a setting, how the specification applies there, and what remains open.

## G5.1 Health Workers Recording for People

A community health worker visits many households and records what she learns into each person's context, from one tablet.

- **One grant for each person.** Her application is a Context Client holding a separate grant from each person it serves, never one grant for all of them. Where the application is an institutional integration, it requests each token under the grant of the person it is serving ([13.2](specification.md#132-grant-types)).
- **Approval from the person.** The person approves the grant, not the health worker. Where the person has a phone, approval can come by a messaging reply or a short code on their own handset ([G4](#g4-authorization-interaction-patterns)). Where the person has no device, a spoken disclosure and confirmation in the health worker's presence is a pattern this draft does not yet specify ([P1.4](path-to-v2-final.md#p14-later)); the identity questions in 21.3 apply to it with particular force.
- **Whose statement it is.** What the person tells her is recorded as the person's statement, `unverified` until the person confirms it ([3.7](specification.md#37-statements-attributed-to-the-context-subject)). What she observes or measures in her work is a statement of the clinic or the health ministry she works for. It is `issuer-attested`, with that institution as its asserter, and it is written under an attestation authorization the institution gave her application ([14.10](specification.md#1410-attestation-authorizations)), or by the institution itself. In `health_context` it carries a credential, unless the institution writes for itself ([16.5](specification.md#165-when-an-issuer-writes-for-itself)). What a neighbor or a relative tells her about the person is recorded only once the person confirms it ([3.7](specification.md#37-statements-attributed-to-the-context-subject)).
- **Health inferences.** An inference her application makes is held back from other clients until the person confirms it ([16.2](specification.md#162-health-context-profile)).

## G5.2 Shared Devices

Several people may use one phone, and in some households one phone number serves the family.

- **Each person has their own context.** An HCP instance belongs to one person. On a shared device, each person signs in separately, and a Management Client acts only for the person who authenticated ([3.2.3](specification.md#323-hcp-client)).
- **A phone number is not a person.** Sign-in through a messaging application identifies a number, not who is holding the phone ([21.3](specification.md#213-grants)). Before a grant reaches a category of High sensitivity, the Authorization Service asks for more than that sign-in ([6.1.6](specification.md#616-authorization-is-distinct-from-authentication)), such as a PIN the person alone knows.
- **Prefer temporary grants, and end them with the interaction.** A temporary grant ends at the absolute expiry fixed when it was approved ([6.1.4](specification.md#614-grant-distinction-temporary-vs-persistent)), which may be hours after the conversation that needed it. It limits how long access lasts, but it does not keep the next user of the phone out on its own: that takes separate sign-in and token storage for each person. A deployment that wants access to end with the interaction relinquishes the grant when the interaction ends ([5.2.7](specification.md#527-relinquish-own-grant)). One that offers persistent grants on shared phones explains what that means for whoever uses the phone next.
- **Copies on the device.** A client that keeps disclosed context on the phone discards it at its use-until time ([7.6](specification.md#76-use-until)), and before then keeps it where another user of the phone cannot read it.

## G5.3 Low Connectivity

- **Reads need the provider.** A query reaches the provider when it is made. A client working offline relies on what it was disclosed earlier, within its use-until time ([7.6](specification.md#76-use-until)). A deployment that expects long offline periods sets use-until accordingly, within the floor and ceilings that apply ([7.6](specification.md#76-use-until)).
- **Writes can wait.** A client can hold a write and submit it when it reconnects. The provider records when it received the entry ([3.5](specification.md#35-provenance-layers)); the time of the observation belongs in the content.
- **Revocation arrives late.** A client that is offline learns of a revocation when it reconnects, and the person is told when notification does not succeed ([6.2.4](specification.md#624-when-notification-fails)).
- **Encrypted storage.** Where the component that reads the context runs on a phone that is often out of coverage, queries fail until it returns ([G1.4](#g14-end-to-end-encrypted-deployments)).
- **Approval over thin channels.** The Device Authorization Grant ([13.2](specification.md#132-grant-types)), a messaging reply, or a keypad entry on a basic handset ([G4](#g4-authorization-interaction-patterns)) need less bandwidth than a browser redirect.

## G5.4 Mediated Access Where Data Stays Put

Some records cannot leave the institution that holds them, by law or by policy: a national health record, a school system's records.

- **The institution as provider.** The institution can operate an HCP Provider over the records it holds ([3.2.4](specification.md#324-hcp-provider)). The records stay where they are; the person approves each grant, clients receive only what a grant covers, reduced to what the request needs ([7](specification.md#7-disclosure-and-minimization)), and every access is in the person's log ([8](specification.md#8-audit)).
- **Several providers for one person.** A person may then have context with more than one provider: the institution's, and one of their own choosing. HCP does not yet let one provider act as a client of another on the person's behalf; that is the cross-HCP federation item ([P1.4](path-to-v2-final.md#p14-later)).
- **Processing in place.** Where the institution runs a model over the records itself and releases only results, the results are entries the institution asserts, with the records as their source ([3.5](specification.md#35-provenance-layers)).

## G5.5 The Workplace

An organization with many agents and many staff may hold context about its own staff, so that its agents can draw on it.

- **The employee is still the Context Subject.** Each member of staff approves the grants on their context, can read their log, and can withdraw access ([6](specification.md#6-authorization), [8](specification.md#8-audit)). The employer, as Provider Operator, does not approve grants on their behalf.
- **The imbalance of power.** Approval given to an employer is not freely given in the way approval given to an assistant one chose is. A deployment can limit what it asks for to `work_context`, keep a person's own context apart, and say plainly what happens if they decline. Unless storage is end-to-end encrypted, the operator can read what it stores ([4.8](specification.md#48-encrypted-storage)). An employer that has bound itself under a governance scheme can publish an attestation saying so, with `actsFor` `organization`, which the Management Client shows to each member of staff ([6.5.7](specification.md#657-the-provider-operators-attestation)). It tells them what the employer has undertaken, and who checks it; it does not change who holds the context.
- **Between the employer's own agents.** Within one operator, HCP allows a client to pass context to the operator's own components ([3.12](specification.md#312-onward-disclosure)). What a person tells one agent can therefore reach others unless the deployment prevents it. A deployment that wants what is said to one agent to stay there gives each agent its own client and grant, records each statement with the agent that heard it, and lets the person set a directive that forbids passing on ([6.4](specification.md#64-directives)).
- **Leaving.** When a member of staff leaves, they can export their context ([5.4.1](specification.md#541-export)). What the employer itself attested about them, such as a completed training, travels as an attested entry; what the employer may keep is a matter for its legal obligations ([6.2.5](specification.md#625-copies-kept-under-a-legal-obligation)).

## G5.6 Inclusive Access

- **Every modality.** Approval works by voice, by messaging and by keypad, as well as on a screen ([G4](#g4-authorization-interaction-patterns)). A person who cannot use one is offered another.
- **Language and literacy.** What the person is told before approving ([6.1.6](specification.md#616-authorization-is-distinct-from-authentication)) is given in a language they read or hear comfortably, and in plain words. A disclosure that is accurate but not understood does not inform anyone.
- **Help without handing over control.** Someone helping a person, such as a relative or a health worker, can read the screen aloud; the approval remains the person's own act. Where another person is to decide for them, that is a delegation ([17](specification.md#17-delegated-authorization-profile)), recorded as one.
- **Cost.** Data costs money. Approval and queries that need little bandwidth ([G5.3](#g53-low-connectivity)) keep HCP usable where data is expensive.

## G5.7 Plugins in an Agent Host

A person uses an agent host run by Host Co, and installs a plugin published by Plugin Co that needs some of their context.

- **The plugin requests its own grant.** The plugin is the HCP Client, and Plugin Co, which registered it, is the Client Operator. The person is shown Plugin Co's registered name when the grant is requested and wherever it is listed. Host Co's runtime carries the plugin but is not its operator, much as a cloud provider is not the operator of the services it hosts.
- **The host's integration holds the grant.** Host Co's HCP integration is the client, and holds the grant for the plugins it runs ([10.5](specification.md#105-who-holds-the-grant)). Host Co is the Client Operator, and answers for what its plugins receive through it.

In both, the name shown is the one registered, never one the request supplies ([3.2.8](specification.md#328-client-operator-and-provider-operator)). A deployment claims the First-Party Profile only where that operator is also the Provider Operator ([12.1](specification.md#121-scope)); a person who runs both the host and the provider for themselves can be both.

## G5.8 Shopping Agents

A shopping agent buys for a person from merchants it finds, and often tells a merchant something about them, such as a size or a preferred material.

- **What it may pass on.** Under a grant with onward sharing, the agent may tell a merchant what the task needs from a `shopping_preferences` entry, in its own words ([3.12](specification.md#312-onward-disclosure)). A `purchase_history` entry is Medium, so it is never disclosed with `onwardSharing` ([4.5](specification.md#45-category-vocabulary), [7.4](specification.md#74-disclosures-to-context-clients)).
- **Inferences from purchases.** What a person bought can reveal far more than a preference. Unscented lotion, prenatal vitamins and a larger size of the same brand, bought over a few months, suggest a pregnancy. An agent that draws an inference from purchases writes it to `purchase_history`, even where it reads like a preference. An agent that may not write `purchase_history` does not record the inference under `shopping_preferences` instead. Where the inference is a health fact, the person can add `health_context` to the entry ([4.5](specification.md#45-category-vocabulary)). What reaches a merchant is then what the person stated, or what they chose to move to `shopping_preferences`.
- **Which merchant it is telling.** A merchant on a commerce platform is often reached at the platform's hosts, and its payment step at a processor's. The agent identifies the merchant from a statement the merchant serves from its own domain, such as a commerce profile, and otherwise from the registrable domain of the endpoint ([3.12](specification.md#312-onward-disclosure)). A platform's shared host identifies no single merchant, so the agent cannot share through it alone. The processor is a separate organization: telling it something is a separate share, and the agent tells it only what payment needs.
- **What the person sees.** Each share is reported with how the recipient was identified, and the statement relied on where there was one ([5.2.8](specification.md#528-report-onward-sharing)). The person's log shows which merchant was told, and on what basis.

## G5.9 Clients That Use a Hosted Model

Example Travel runs a trip-planning assistant. It reads the person's preferences under a grant, and puts them in a prompt to a language model that Model Co hosts.

- **Check the terms before naming the processor.** Model Co is a processor only where its agreement with Example Travel meets every condition in 3.12. Many hosted model services keep prompts and outputs for a period by default, often to detect abuse. A service on those terms does not meet the conditions, whatever it says about training. Example Travel needs terms under which nothing is kept, and settings that match them: stored conversations, batch files and logs can each keep a copy.
- **What the person sees.** Example Travel names Model Co at registration. The person sees at approval, and wherever the grant is listed, that Example Travel uses Model Co to process what it reads.
- **Changing models.** Example Travel may move to another of Model Co's models without asking again, so long as the same conditions hold. Moving to a model that another company hosts needs a new approval.
- **Models reached through another service.** Where Example Travel reaches Model Co through a gateway that another company runs, and the gateway handles the prompt, both are processors, and both are named.
- **A model Example Travel runs itself.** A model that Example Travel runs on rented infrastructure is its own component. It names no processor for it.
# G6. Carrying HCP as Trust Task Documents

This section is informative. It shows how HCP's Core operations, results, errors and revocation notification map onto Trust Task documents, for implementers who carry HCP that way rather than over the HTTP or MCP Binding, for example between parties that reach each other by DID over TSP or DIDComm. Nothing in it is a requirement of this specification.

A carriage of this kind is not a binding. It is outside HCP's two bindings ([1.5](specification.md#15-bindings-and-transports)), it claims no binding identifier ([1.7](specification.md#17-conformance-identifiers), [18.1](specification.md#181-claims)), and every Core rule applies to it in full. Where the HTTP Binding states a rule only for HTTP, such as the `Idempotency-Key` header ([9.6](specification.md#96-idempotency)) or SET push delivery ([9.9](specification.md#99-revocation-notification-delivery)), the carriage meets the Core requirement behind it by its own means. G6.4 to G6.8 say how.

The task specifications described here form the `hcp` family of the Trust Task registry (https://trusttasks.org/). An implementer drafted them from Draft 3, and they carry `2.0-draft-3`; HCP's editors have not reviewed them. They are drafts and may change. Where they and this specification differ, this specification governs.

## G6.1 The Carriage

A Trust Task document (Trust Tasks §4) is one JSON object. Its `type` is a Type URI naming the task specification and version it conforms to, and its `payload` carries the task's fields. Framework members around the payload carry what a binding would carry in its protocol: `issuer` and `recipient` identify the parties, `id` identifies the document, `threadId` correlates a reply with its request, `issuedAt` and `expiresAt` bound when it may be accepted, and `proof` is a Data Integrity proof by the issuer. A success reply has the request's Type URI with the fragment `#response`. A failure is a separate document of type `trust-task-error`.

The family follows the framework's rules for a carried protocol (Trust Tasks §9.4):

- **One task per operation.** Each HCP operation has its own task specification, with its own Type URI, payload schema and error codes. No task defines an operation HCP does not define.
- **A field mapping, and no new meaning.** Each task states the payload member that carries each HCP field. It may rename a field, and says so where it does. It does not change what any field means.
- **Answers are outcomes.** Every answer the operation can give, a negative one included, is in the success reply. An error reply says only that the operation was not performed.
- **Versions move together.** Each task names the HCP draft it carries. A later HCP draft that changes an operation's fields or answers is carried by a new version of the task.

The planes are unchanged ([1.6](specification.md#16-context-plane-and-governance-plane)). A governance task is performed only for a Management Client acting for the Authorizing Principal, and any other caller receives not authorized ([6.1.9](specification.md#619-governance-operations)). A grant held by a Context Client never authorizes a governance task.

## G6.2 Type URIs

A Type URI has the form `https://trusttasks.org/spec/hcp/<operation>/<version>`. The version is the task specification's version, not HCP's; each version names the HCP draft it carries. It takes the place of the `HCP-Version` header ([9.3](specification.md#93-general-requirements)), and a provider that does not serve the version a request names answers with unsupported version ([G6.6](#g66-errors)).

The table lists the latest version of each task when this guide was written. Every request from a client also carries `accessToken`, except where G6.4 says otherwise. The revocation notification carries none.

| Operation | Plane | `type`, under `https://trusttasks.org/spec/` | Request payload | Success reply payload |
|-----------------------------|------------|------------------------------------|---------------------------------------------|---------------------------------------------|
| Query ([5.2.1](specification.md#521-query)) | Context | `hcp/entries/query/0.1` | The fields of 5.2.1 | The fields of 5.2.1, with `timestamp` named `respondedAt` |
| Get entry ([5.2.2](specification.md#522-get-entry)) | Context | `hcp/entries/get/0.3` | `ref` or `entryId`, `purpose`, `purposeDescription`, `version` | `entry`, `retrievalId`, `minimization`, `directives`, `respondedAt` |
| Create ([5.2.3](specification.md#523-create)) | Context | `hcp/entries/create/0.2` | The fields of 5.2.3 | `entry`, or `completion` ([5.6](specification.md#56-completion-and-response-disclosure)) |
| Revise ([5.2.4](specification.md#524-revise)) | Context | `hcp/entries/revise/0.3` | The fields of 5.2.4 | `entry`, or `completion` |
| Withdraw ([5.2.5](specification.md#525-withdraw)) | Context | `hcp/entries/withdraw/0.3` | `ref` or `entryId`, `reason`, `purpose` | `ref` or `entryId`, `status`, `respondedAt`; or `completion` |
| Read own grant ([5.2.6](specification.md#526-read-own-grant)) | Context | `hcp/grants/read-own/0.1` | `accessToken` alone | `grant`, `directives` |
| Relinquish own grant ([5.2.7](specification.md#527-relinquish-own-grant)) | Context | `hcp/grants/relinquish/0.1` | `grantId` | Empty |
| Report onward sharing ([5.2.8](specification.md#528-report-onward-sharing)) | Context | `hcp/shares/report/0.1` | `recipient`, `refs`, `purpose`, `sharedAt` | Empty |
| List grants ([5.4](specification.md#54-governance-operations), [6.1.5](specification.md#615-grant-representation)) | Governance | `hcp/grants/list/0.1` | `status`, `cursor`, `limit` | `grants`, `nextCursor` |
| Revoke grant ([6.2](specification.md#62-revocation)) | Governance | `hcp/grants/revoke/0.1` | `grantId` | Empty |
| Read audit log ([8.3](specification.md#83-access-to-the-audit-log)) | Governance | `hcp/audit/read/0.1` | `client`, `category`, `eventType`, `from`, `to`, `cursor`, `limit` | `events`, `nextCursor` |
| Export ([5.4.1](specification.md#541-export)) | Governance | `hcp/export/0.1` | `excludeDeleted`, `includeVersions`, `includeAudit` | `export`, the document of 5.4.1 |
| Import ([5.4.3](specification.md#543-import)) | Governance | `hcp/import/0.2` | `export`, `dryRun`, `categoryMap` | `outcomes`, `dryRun`; or `completion` |
| Disclosure summary ([8.6](specification.md#86-disclosure-summary)) | Governance | `hcp/disclosures/summary/0.2` | `client`, `category`, `from`, `to`, `cursor`, `limit` | `clients`, `nextCursor` |
| Hard delete ([5.4.2](specification.md#542-hard-deletion)) | Governance | `hcp/entries/hard-delete/0.1` | `entryId` | `entryId`, `hardDeleted`, `respondedAt` |
| Confirm or reject ([3.8](specification.md#38-confirmation)) | Governance | `hcp/entries/confirm/0.1` | `entryId`, `disposition`, `expectedVersion` | `entry` |
| Keep both ([4.7.3](specification.md#473-resolution)) | Governance | No task yet | `entries`, each an `entryId` and `expectedVersion` | Empty |
| Decline a proposal ([4.7.4](specification.md#474-proposals)) | Governance | No task yet | `entries`, `proposalEventId` | Empty |
| Change categories ([4.2.1](specification.md#421-mutability)) | Governance | `hcp/entries/set-categories/0.1` | `entryId`, `categories`, `expectedVersion` | `entry` |
| Restrict purposes (Draft 3, [4.2.6](specification.md#426-use-policy-and-permitted-purposes)) | Governance | `hcp/entries/restrict-purposes/0.1` | `entryId`, `permittedPurposes`, `expectedVersion` | `entry` |
| List standing rules ([6.3](specification.md#63-standing-rules)) | Governance | `hcp/rules/list/0.1` | Nothing else | `rules` |
| Set a standing rule ([6.3](specification.md#63-standing-rules)) | Governance | `hcp/rules/set/0.1` | `operators`, `requires`, `categories` | `rule` |
| Remove a standing rule ([6.3](specification.md#63-standing-rules)) | Governance | `hcp/rules/remove/0.1` | `ruleId` | Empty |
| List directives ([6.4](specification.md#64-directives)) | Governance | `hcp/directives/list/0.1` | Nothing else | `directives` |
| Set a directive ([6.4](specification.md#64-directives)) | Governance | `hcp/directives/set/0.1` | `action`, `effect`, `text`, `categories`, `operators` | `directive` |
| Remove a directive ([6.4](specification.md#64-directives)) | Governance | `hcp/directives/remove/0.1` | `directiveId` | Empty |
| List delegations ([17.2](specification.md#172-delegations)) | Governance | `hcp/delegations/list/0.1` | `status` | `delegations` |
| Relinquish or end a delegation ([17.6](specification.md#176-ending-a-delegation)) | Governance | `hcp/delegations/end/0.1` | `delegationId` | Empty |
| Revocation notification ([6.2.3](specification.md#623-revocation-notification)) | Provider to client | `hcp/grants/revoked/0.1` | `noticeId`, `grantId`, `revokedAt`, `reason` | Empty |

The family's tasks carry 2.0-draft-3. Draft 4 replaces the purpose restriction of 4.2.6 with versioned use policy: principal policy access ([5.4.4](specification.md#544-principal-policy-access)) and issuer policy access ([5.2.9](specification.md#529-issuer-policy-access)) have no task yet, though a carriage may carry both ([1.6](specification.md#16-context-plane-and-governance-plane)), and `hcp/entries/restrict-purposes` corresponds to no Draft 4 operation. Keeping both entries in a conflict and declining a proposal are new operations in Draft 4, and the family defines no task for them yet; the table shows the fields a task would carry.

The family also has tasks that carry no HCP operation, and so declare none: a grant request and the person's election of persistence ([G6.4](#g64-parties-and-authentication)), token renewal, and the chunked transfer of an export or import too large for one document ([G6.9](#g69-transports)). They meet requirements HCP states as outcomes, and are not part of this mapping.

## G6.3 Fields

The same conventions hold across the family:

- **Path and query parameters** become payload members of the same name: `{entryId}` becomes `entryId`, and `{grantId}` becomes `grantId`. Body fields are carried unchanged, in HCP's shapes. Entries, disclosures, grants, directives, standing rules, delegations, audit events and the export document keep their HCP structure ([4.2](specification.md#42-entry), [7.4](specification.md#74-disclosures-to-context-clients), [6.1.5](specification.md#615-grant-representation), [6.4](specification.md#64-directives), [6.3](specification.md#63-standing-rules), [17.2](specification.md#172-delegations), [8.2](specification.md#82-log-entry-structure), [5.4.1](specification.md#541-export)).
- **Export options** ([5.4.1](specification.md#541-export)) are three booleans named after the options, in place of the HTTP Binding's `include` and `exclude` parameters ([9.4.8](specification.md#948-export)).
- **The response time** `timestamp` is named `respondedAt`, with the same meaning.
- **An empty result**, such as the HTTP Binding's 204 with no body, is a success reply whose payload is `{}`. It is sent even where it carries nothing, so that the client knows the operation was performed.
- **The completion-only result** ([5.6](specification.md#56-completion-and-response-disclosure)) is the member `completion`, holding `{ "outcome": "committed", "representation": "not-included" }`. Where it is sent, it is the payload's only member.
- **Pagination** ([9.5](specification.md#95-pagination)) is carried in the payload as `cursor`, `limit` and `nextCursor`. On the last page, `nextCursor` is absent rather than null.
- **The top level of each payload is closed.** A top-level member outside the mapping is refused, and each task sets size bounds of its own. The HCP shapes nested within stay open, as HCP's are ([A.3](specification.md#a3-extension-points)).

## G6.4 Parties and Authentication

| HCP role | Request | Success or error reply |
|------------------------------------|-------------------|-------------------|
| HCP Client, as a Context Client or a Management Client | `issuer` | `recipient` |
| HCP Provider | `recipient` | `issuer` |

For a revocation notification, the provider is the `issuer` and the client the `recipient` ([G6.8](#g68-revocation-notification)).

Each party is named by a verifiable identifier, usually a DID. Every request carries a `proof` made with a key the `issuer` controls, and names its `recipient`, so that the proof binds the request to the provider it was meant for. The proof establishes who sent the request and that it is unaltered. It is not authorization, just as authentication is not authorization in HCP ([6.1.6](specification.md#616-authorization-is-distinct-from-authentication)).

**Authorization evidence.** The access token that the HTTP Binding carries in the `Authorization` header ([9.3](specification.md#93-general-requirements)) is carried as the payload member `accessToken`. The provider validates it as it would over HTTP, and determines the grant's current status on every request ([6.2.2](specification.md#622-revocation-propagation)). The family adds one check: the provider refuses a token issued to a client other than the one the `issuer` identifies, so that a token copied from a stored or forwarded document is of no use to anyone else. 9.3 allows a provider to bind a token to the client it was issued to in this way, and to refuse it with unauthenticated when any other client presents it.

**A Management Client without a token.** The family also lets a Management Client present no token. The provider then authenticates the `issuer` by the request's proof, as a Management Client the Authorizing Principal enrolled by authenticating for that purpose ([3.2.3](specification.md#323-hcp-client)), and refuses any other `issuer` with not authorized.

**Where the token goes.** A client sends a token only to the provider identifier it obtained when the person connected it to the provider. The provider does not log the token, and where it keeps a request document as evidence, it replaces the token with its digest.

**Obtaining a grant.** How a grant is obtained is defined by the authorization profiles, not by Core ([6.1.2](specification.md#612-how-grants-are-obtained)). The family's grant request task is an authenticated channel in the sense of 6.1.6. A First-Party provider may use it as its channel ([12.2](specification.md#122-requirements)), and a provider claiming the OAuth Interop Profile may offer it beside 13.3 to any client, under 13.7. In it, the Authorizing Principal approves through their Management Client, the separate election of persistence ([6.1.4](specification.md#614-grant-distinction-temporary-vs-persistent)) is a task of its own, and the approval is recorded as `grant.issued` with its modality. Which authorization profile and package such a provider can claim is outside this guide ([G6.10](#g610-discovery-and-conformance)).

## G6.5 Correlation

Every document has its own `id`, which is never reused. A reply carries a `threadId` equal to the request's `threadId`, or to the request's `id` where the request carried none. The client matches a reply to its request by `threadId`, not by a connection, which may not exist on a store-and-forward transport.

A request that cannot be answered at once, such as a grant request waiting for the Authorizing Principal, is answered with a `trust-task-next-step` document, which leaves the exchange open. The client asks again on the same thread. An error reply names the document it answers in `inResponseTo`, so that a retained error can be attributed without the exchange.

## G6.6 Errors

The provider does not send HCP's error object ([5.5](specification.md#55-errors)) or the HTTP Binding's problem details ([9.7](specification.md#97-errors)). It sends a `trust-task-error` document whose `code` is the Trust Task code below, whose `message` is subject to the same limits as the error's `detail`, and whose `retryable` says whether the same document may be sent again.

| Core error ([5.5](specification.md#55-errors)) | Code | Trust Task error |
|-----------------------|------------------------|------------------------------------------------------------------|
| invalid request | `malformed-request` | `malformedRequest` |
| unauthenticated | `invalid-token` | `hcp:invalidToken`, not retryable. A request presenting evidence issued under a revoked grant also receives it ([6.2.2](specification.md#622-revocation-propagation)). A token presented by a client other than the one it was issued to also receives it, where the provider binds tokens to their clients ([9.3](specification.md#93-general-requirements)). |
| not authorized | `scope-denied` | `permissionDenied`, with one fixed `message` whatever the reason, so that it does not disclose which ([5.5](specification.md#55-errors)) |
| conflict | `idempotency-conflict` | `idConflict`: a document `id` reused with different content ([G6.7](#g67-retries-and-idempotency)) |
| version conflict | `version-conflict` | `hcp:versionConflict`, not retryable |
| credential invalid | `credential-invalid` | `hcp:credentialInvalid`, not retryable |
| subject unavailable | `subject-unavailable` | `unavailable`, retryable |
| rate limited | `rate-limited` | `unavailable`, with `retryAfter`. Never sent for a revocation ([6.2.1](specification.md#621-revocation-by-the-authorizing-principal)). |
| unsupported version | `unsupported-version` | `unsupportedVersion` |

The three `hcp:` codes are defined once for the whole family. A party that does not recognize one reads it as `taskFailed` and still honors `retryable`. The HTTP Binding's `idempotency-unresolved` condition ([9.6](specification.md#96-idempotency)) has no counterpart.

The framework also refuses a document for reasons of its own, before any HCP rule is applied: a proof that is missing or does not verify (`proofRequired`, `proofInvalid`), a document addressed to another party (`wrongRecipient`), or a document outside the provider's acceptance window. Each of these says that the operation was not performed. None is a Core error.

## G6.7 Retries and Idempotency

The document's `id` does the work of the `Idempotency-Key` header ([9.6](specification.md#96-idempotency)), and it does so for every operation, not only create, revise and withdraw. Every request carries `issuedAt`.

- **A retry is the same document.** A client that has no reply sends the identical document again: the same `id`, payload and proof. The provider does not perform the operation a second time and does not append a second set of audit events. It answers from its record of the first request.
- **A different document under the same `id`** is refused with `idConflict`, HCP's conflict.
- **What the answer may disclose.** The original reply's entitlement ends with that reply ([5.6](specification.md#56-completion-and-response-disclosure)). A provider answering a repeated document applies current authentication and authorization first, as for any later retry, and never repeats a content-bearing result at or after its use-until time ([7.6](specification.md#76-use-until)); it answers with `completion` instead.
- **How long the record is kept.** The provider keeps its record of a request for at least as long as it would accept the request, which is set by the document's `issuedAt` and any `expiresAt`. A copy that arrives later is refused as stale, so it cannot be performed twice. A client that still needs the operation after that sends a new document, with a new `id`. That is a new request: a new create makes a further entry.

## G6.8 Revocation Notification

Core requires a notification where the client holds disclosed entries and has registered a notification endpoint ([6.2.2](specification.md#622-revocation-propagation), [6.2.3](specification.md#623-revocation-notification)). The HTTP Binding delivers it as a SET by push ([9.9](specification.md#99-revocation-notification-delivery)). The carriage delivers the same event as a signed `hcp/grants/revoked` document:

| SET ([9.9](specification.md#99-revocation-notification-delivery)) | Trust Task member |
|------------------------------|----------------------------------------------------------|
| `iss` | `issuer`: the provider |
| `aud` | `recipient`: the client |
| `jti` | `noticeId`, the same on every delivery attempt |
| `iat` | `issuedAt`, the time of each delivery attempt |
| event type `grant-revoked` | The Type URI |
| `grantId`, `revokedAt` | `grantId`, `revokedAt`, unchanged |
| JWS signature | `proof`, by a key the provider's DID document authorizes, and that its JSON Web Key Set publishes where it has a discovery document |
| 202 Accepted | An empty success reply |
| 400 with an RFC 8935 error code | A `trust-task-error`, not retryable |

- **The endpoint.** The client registers the identifier at which it receives notices, and the provider sends them there and nowhere else.
- **Attempts.** Each delivery attempt is a new document, with a fresh `id`, `issuedAt` and proof, and the same `threadId` and payload. A fresh `issuedAt` lets a client that missed the early attempts accept a later one within HCP's 300-second freshness check. The client deduplicates on `noticeId`, as it would on `jti`, and acknowledges a repeated notice without acting on it again.
- **Retry and audit.** The provider retries as 9.9 describes, for at least 5 attempts over at least 1 hour, and makes no attempt more than 24 hours after the first. It records `revocation.notified` on the first acknowledgement or on abandonment, and tells the Authorizing Principal of an abandoned notice ([6.2.3](specification.md#623-revocation-notification), [6.2.4](specification.md#624-when-notification-fails)).
- **A delegation that ends.** A grant that ends because its delegation ended ([17.6](specification.md#176-ending-a-delegation)) is announced with the same notice, carrying `reason: "delegation-ended"`.
- **Independence.** Revocation takes effect whether or not the notice arrives ([6.2.3](specification.md#623-revocation-notification)). A client that learns of it from `hcp:invalidToken` treats that as the notice ([6.2.2](specification.md#622-revocation-propagation)).

## G6.9 Transports

The same documents travel over any transport that has a Trust Task transport binding. Three are in use:

- **TSP**, directly between the two parties or routed through intermediaries.
- **DIDComm**, in an authenticated encrypted envelope.
- **HTTPS**, under the Trust Tasks HTTPS binding, which posts a document to an endpoint. It is not HCP's HTTP Binding: it has none of 9's endpoints, headers or problem types, and claims nothing under 18.

Because every request carries a proof, no request relies on the transport for its sender's identity or integrity. Where a transport does authenticate the sender, the receiver checks that it matches the `issuer`. Over a one-way transport, such as TSP without a return path, a reply may not arrive, and the sender retries as G6.7 and G6.8 describe.

A message on these transports is commonly limited to about 1 MiB. An export or import too large for one document is moved in chunks, with tasks that stage the same export document ([5.4.1](specification.md#541-export)), check each chunk against a signed manifest, and then run the import exactly as `hcp/import` does. The export and import operations, their audit events and their outcomes are unchanged.

## G6.10 Discovery and Conformance

The carriage claims nothing in `conformsTo`. A provider that serves HCP only this way has no binding to list in `bindings` ([19.3](specification.md#193-members)), and so publishes no discovery document ([19.1](specification.md#191-publication)). It lists the Type URIs it serves in reply to a `trust-task-discovery` request. A client's trust anchor is the provider identifier it obtained when the person connected the provider.

Some declarations Core places in the discovery document then have nowhere to go: among them the relevance method ([7.3](specification.md#73-relevance-ordering), `minimization_method`), the keys that sign revocation notifications (`jwks_uri`), the Provider Operator and its processors ([3.2.4](specification.md#324-hcp-provider)), the categories held, and audit durability and integrity. Identifying a carriage, discovery for a provider reached only by its DID, and binding a discovery document to a DID are planned for a later draft ([P1](path-to-v2-final.md#p1-roadmap)).

Conformance to HCP remains HCP's. The task specifications define the carriage, and say nothing about whether an implementation meets Core. Where a provider exposes a binding as well, the binding's claim and discovery document are unaffected by the carriage beside it. An independent suite, `dtgwg-conformance`, tests HCP carried this way ([20.1](specification.md#201-suites-and-their-scope)); its results are not HCP conformance claims.

## G6.11 What Stays the Same

Only the framing changes. The grant model ([6.1](specification.md#61-grant-model)), minimization and disclosure ([7](specification.md#7-disclosure-and-minimization)), use-until ([7.6](specification.md#76-use-until)), standing rules and directives ([6.3](specification.md#63-standing-rules), [6.4](specification.md#64-directives)), and the actor invariants ([3.11](specification.md#311-actor-invariants)) apply unchanged. Every operation produces the audit events of 8.1, with the structure of 8.2, exactly as over a binding. The audit log a Management Client reads through the carriage is the same log a binding would return, and `grant.issued` records the modality through which the grant was approved ([6.1.6](specification.md#616-authorization-is-distinct-from-authentication)).

## G6.12 Points Not Yet Settled

Where this guide describes a rule of the task family that HCP had not decided, the family took an assumption of its own and marked it as pending. Those this guide relies on are settled in this draft: binding a token to the client it was issued to ([9.3](specification.md#93-general-requirements)), and the grant request task as a channel ([12.2](specification.md#122-requirements), [13.7](specification.md#137-requests-decided-through-the-provider)). The family's other questions for HCP's editors are open in this specification's issue tracker (#89).

An answer that differs from the family's assumption changes the task specifications, and this guide with them.

---

The specification text is licensed under CC BY 4.0 ([LICENSE-SPEC.md](../../LICENSE-SPEC.md)). These pages are built from the same source as the Word document by `tools/make_pages.py`; where they differ, please report it as an issue.
