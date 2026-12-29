# Third-party HCP authorization over local MCP stdio

**Design note for [#114][issue].** For the Draft 5 discussion, using
[HCP 2.0-draft-4 at `e3490e19`][draft] as the baseline. This note leaves
Draft 4 unchanged. The proposed exchange and scenarios are untested.

## The gap between approval and the first read

Sam runs a local HCP provider. An independent company registers and operates
a writing assistant. When Sam opens the assistant, it starts the provider’s
MCP server over stdio. Sam wants to let the assistant read
`general_preferences` for 15 minutes to format a document.

The host can let the assistant call a tool, and Sam can approve an HCP grant.
On each read the provider still has to establish which client is calling
and which of that client’s grants applies.

| Step | Draft 4 | Proposed first stage |
| --- | --- | --- |
| Request access | Providers claiming Provider Interop can accept requests through another authenticated channel alongside OAuth under [§13.7][approval]. | Define how an outside client starts that exchange and learns the result over stdio. |
| Use the grant | [§10.1][scope] reserves stdio for First-Party. The outside client must switch to an eligible route, such as HTTP or MCP over Streamable HTTP. | The integration presents evidence on each stdio call. The provider checks it independently on both reads. |
| Operate the provider | [§12.1][first] and [§18.3][packages] require HTTP and OAuth Interop when accepting outside clients. | Keep both requirements initially. Decide separately whether a local provider can omit them. |

A client and provider can run on one computer under different operators.
If Sam actually operates both and serves only Sam’s own clients, First-Party
may already apply. If a bridge reads with its own credentials, the bridge
holds the grant under [§10.5][holder]. Its outer stdio connection gives
neither the assistant authority to read nor a remote provider an exemption.

## Seven outcomes to preserve

An **enrollment** here means a revocable association of a registered client
with one Context Subject at one provider. It can span process launches,
credential changes and several grants. Its representation is open.

1. **Obtain a grant interoperably.** With HCP and published setup instructions,
   an independent team can enroll, launch, discover the exchange before any
   grant exists, request access, learn the decision and retrieve the approved
   terms, including purposes. Two providers supporting this route share a
   baseline exchange that the same client can use by changing configuration.
2. **Exercise the grant over stdio.** The assistant can query and then get an
   entry over stdio under the same grant without switching to HTTP.
3. **Allow standalone deployment later.** An eligible provider serving outside
   clients directly and exclusively over local MCP stdio can do so without
   the HCP HTTP Binding or OAuth Interop. This is the longer-term objective.
4. **Establish accountability.** Authenticate the requester against its
   registration before prompting. Show the Client Operator that registered
   the client and answers for its handling of context. Apply equivalent
   accountability requirements across HTTP and stdio.
5. **Use exactly one applicable grant.** The client selects the grant or
   grant-bound evidence independently of model output. On each grant-authorized
   entry read or write, the provider authenticates the client, checks the
   evidence for this provider and matches one active grant to the client,
   enrollment and subject. Enforce action, scope, purpose and restrictions.
   Reject missing or conflicting evidence without substituting another grant.
6. **Support an existing host.** Demonstrate at least one complete path on an
   unmodified host using configured launch, provisioned credentials and
   ordinary MCP calls. Identify any added integration, who operates it and
   how it selects the grant. This compatibility goal is still open.
7. **Keep the person in control.** Authenticate the Authorizing Principal
   independently of the requester. Require [an affirmative decision][consent] on the
   displayed terms in the provider’s trusted interface or the person’s
   Management Client. Explain shared access, limit prompts and allow blocking
   across re-enrollment by the same client.

Preserve Core protections, including minimization, audit, expiry, revocation,
copy-use limits and [onward disclosure][sharing]. Keep [§18.4 controls][controls]
available if HTTP is absent. We also propose keeping export available to
the person if [#128][simplify] moves it out of Core.

## Three proposed changes

The numbers follow [the discussion on #114][proposal]. Following the
[editor’s preliminary feedback][editor], **start with change 3**, develop
change 1 alongside it and revisit change 2 with the package discussion.

| Change | Decision |
| --- | --- |
| **1. Provider-Mediated Authorization Profile** | Build on §13.7 with [Trust Tasks][trust-issue]. Share client authentication, request and decision semantics, delivery to the requester and prompt controls. The stdio work can begin before a new profile is finalized. |
| **2. Standalone eligibility** | Consider a package combining Core, General Context, the MCP Binding and the shared profile. Preserve First-Party’s same-operator restriction. [§19.1][publication] still requires an HTTPS discovery URL for MCP-only providers. Discovery without an HTTPS origin belongs with [#81][discovery-issue]. |
| **3. MCP stdio mapping** | Define discovery, grant requests, outcomes, approved terms, per-call evidence, denial and revocation signals. Choose one common exchange every implementation of this route supports. Optional alternatives require explicit agreement. |

### A package question even in the first stage

Suppose a provider already offers the HCP HTTP Binding and OAuth Interop.
It adds MCP over stdio only. What should clients infer from its discovery document?

[§19.3][discovery] pairs each exposed binding with its conformance identifier.
[§18.2][packages] permits MCP under Provider Interop and also defines Agent
Interop as Provider Interop plus the MCP Binding. Agent Interop requires
Streamable HTTP. If §10.1 changes, a client needs to distinguish this provider
from one offering MCP over Streamable HTTP. Preserve that guarantee for
Agent Interop and make the authorized stdio route discoverable. This question
arises even if the local-only package is deferred.

## What the integration presents

Let **C** be a copyable credential issued for this integration’s enrollment.
Issue a separate C per device so the person can rotate or disable each
independently. Possession cannot prove the physical device, application,
conversation or launch. Start with temporary grants.

```text
Assistant integration                  Local provider                    Sam
  Launch dedicated server with C  ───▶
  Discover and request access     ───▶ Verify C and registration
  Receive pending reference R     ◀─── Show R and requested terms  ───▶
                                       Record grant G1             ◀─── Approve
  Check R with C                  ───▶ Verify requester and outcome
  Learn approved terms            ◀─── Deliver evidence to integration
  Query under G1                  ───▶ Check C, evidence, grant and terms
  Get the returned entry by ref   ───▶ Repeat checks before disclosure
                                       Revoke G1                   ◀─── Revoke
  Retry under G1                  ───▶ Refuse, even on the original pipe
```

Discovery and listing tools have no approval side effects. The first-grant
exchange must remain discoverable even if the provider filters tools by grant.
If Sam chooses the purpose during approval, the client must learn the exact
approved purpose before reading. Reuse [Read Own Grant][own] for the terms
and applicable directives. [§10.3][tools] currently lists no tool for it.

[MCP recommends environment credentials for stdio][mcp-auth].
[MCP statelessness][stateless] precludes deriving identity from an earlier
request. In both candidates the provider checks C, supplied to the dedicated
server at launch, against the current enrollment on each protected call.
The launch credential supplies no fresh proof of who sent an individual message.

| Step | C plus grant ID | C plus grant-bound access token |
| --- | --- | --- |
| On approval | The integration learns the identifier G1. | The integration securely receives a short-lived token T1 for G1. |
| On each entry call | The integration supplies G1 outside model arguments. | The integration presents T1 outside model arguments. T1 selects G1. |
| If C is copied | Its holder can use active grants of that enrollment whose IDs it learns. The ID offers no protection. | A read requires matching C and T1. If C alone can collect or renew T1, a copy of C may still suffice in practice. |
| Main cost | Explain how this alternative fits the access-token rules and define its lifetime and failure behavior. | Protect delivery, storage and presentation. Define recovery after a lost response, expiry and restart. |

**Provisional preference for the first stage.** Compare both, starting with
T1. [§13.1][oauth] already represents §13.7 grants with access tokens, and
[§13.4][lifetimes] bounds their lifetimes. [Trust Tasks G6.4][tasks] also
carries a token and separately verifies the request issuer. A launch secret
does not establish the same proof.

Only issue T1 to the authenticated requester through a delivery path the
integration supports. Keep secrets out of model context, tool content and
logs. [MCP extension negotiation][extensions] can signal support. An agreed
metadata field could carry a value but cannot vouch for who chose it or keep
it confidential. Refuse unsupported delivery. Where approval is limited to
stdio, prevent T1 from bypassing that restriction on the same provider’s
HTTP endpoint. The final mapping must specify these protections.

**What Sam should see.** For C plus G1, show the operator, approved purpose,
duration and maximum copy-use time with a warning such as “Other launches
can use this access. Anyone who copies this integration’s credential could
use it too.” For T1, explain who can obtain or recover the token. Give the
same warning if C suffices to collect it.

## Who can make this work on an existing host?

[Claude Code documents configured stdio launches][host]. That supports the
launch step. We have yet to establish an accountable HCP registration or
independent grant selection for this deployment. Two arrangements are
worth distinguishing.

```text
Host’s own registered integration  ── HCP over stdio ──▶ Local provider

Unmodified host ── ordinary MCP ──▶ Registered adapter ── HCP over stdio ──▶ Local provider
```

The adapter is a candidate for outcome 6. It must select evidence independently,
even if the model suggests a different grant. If the adapter presents its own
credentials, it is the HCP client. Before it can disclose context to a separately
operated host in this example, the host must qualify as a [processor][sharing]
and be named at approval. An independent assistant needs its own grant. Installing
a plugin or supplying a host account does not establish a processing agreement.
[Local stdio assumes trust between peers][local-security]. The deployment must
protect the provider’s store, credentials and approval interface from unauthorized access.

**What if nobody has registered the assistant?** We favor refusing the
third-party request until an accountable operator is identified and the
requester is authenticated against its registration. A warning leaves
[actor invariant 3][actors] unresolved. Sam can run a client personally,
but cannot accept responsibility for a company Sam does not control.
[§3.2.8][operator] allows information from a fetched client metadata document.
What would link the caller to that registration? Would registering each
installation separately preserve prompt limits and blocks as well as a
shared client registration with individually managed enrollments?

## Proposed acceptance scenarios

These are design checks for the candidate exchange. An integration’s
selection and a provider’s enforcement need separate observations.

| Exercise | Expected result |
| --- | --- |
| A second team starts without a grant and connects the same client to two providers using published instructions. | Only configuration changes. Both support the same request, decision, terms and evidence path. A discovery-only launch neither prompts nor spends a one-time code. |
| Someone supplies a product label, a copied pairing code or a real company’s name for unrelated software. | No automatic enrollment or grant. A code can locate a request. Replay confers no authority. |
| The requester tries self-approval using C or an unauthenticated local interface. Sam separately declines and blocks the client. | Neither attempt creates a grant. Replacing C or re-enrolling the same client does not restore prompts. |
| The first reply is lost before the client learns R. Retry using the same client-generated request reference, then change the terms and reuse that reference. | Recover one logical request and one prompt. Reject conflicting terms. Keep pending, declined, expired and approved outcomes distinct. |
| Another enrollment checks R, or G1 ends before the first poll. | Disclose nothing about another enrollment. An old decision cannot revive a grant or release a usable token. |
| Sam chooses a formatting purpose. The client queries, retrieves a result, then asks for work context or a different purpose. | Both authorized reads succeed. Refuse the out-of-scope request. |
| The model suggests a broader active G2 while the task is using G1. | The integration never switches grants on the model’s instruction, even by copying the ID into metadata. A provider seeing valid G2 alone cannot tell who selected it. |
| Present enrollment A’s credential with enrollment B’s grant ID or token. Also try missing evidence and conflicting selectors on a write. | Refuse before reading or committing. Do not disclose another grant’s existence. Address [§10.2’s rule for ignored write arguments][arguments] explicitly. |
| A second launch shares C and knows G1. Close the first launch and restart the server. | Closing the first launch leaves G1 active. C plus G1 can work on the ID route. The token route still requires T1. No automatic choice of the latest grant. |
| On the token route, the requester lacks protected delivery support, T1 expires, or a local-only token is presented over HTTP. | Withhold unsafe delivery or deny the call. Never silently fall back to the ID route. Check where tokens appear, including logs. |
| Two launches share C. One loses the reply delivering T1, and the other tries to collect it using C and R. | Determine whether both can recover T1. The approval must describe that reach. A different enrollment cannot collect it. |
| Rotate or disable C on one device. | Old C fails even on an open pipe. Other device credentials are unaffected. A failed credential check alone reveals no grant state. |
| Revoke G1 before a read result is handed to transport. Retry after G2 is approved. | Recheck immediately before handoff, withhold the result and reject G1 retries without substituting G2. |
| The client has copies and a read fails because G1 was revoked. Compare rotation and expiry. | The integration recognizes revocation notice and stops using affected copies, subject to the legal-retention exception. Grant expiry alone ends new access. Enforce each copy’s [use-until][copies] separately. |
| A write and its audit are durable before revocation. A sharing report remains due. | Preserve [completion-only acknowledgement][completion] on the original response path and [limited reporting][report] under their respective conditions. Neither restores read access. |
| In the later standalone case, repeat without HTTP or OAuth. | Sam can still inspect grants and the audit log, revoke access and exercise the other required controls. Check the proposed export path separately. |

A request denied because its grant was revoked counts as [notice under §6.2.2][revoke].
[§5.5][errors] groups several causes under `invalid-token`. The
[stdio error mapping][stdio-errors] needs a way for an entitled integration
to recognize revocation without disclosing grant state to other callers.
Displaying an error to the model alone cannot meet that obligation.

We propose initially excluding High-sensitivity access, including
[entries with both High and lower-sensitivity categories][categories]. Should this be a
restriction on either mechanism? What additional assurance would justify
lifting it?

[issue]: https://github.com/loyalagents/hcp-spec/issues/114
[proposal]: https://github.com/loyalagents/hcp-spec/issues/114#issuecomment-8172099492
[editor]: https://github.com/loyalagents/hcp-spec/issues/114#issuecomment-8173085977
[trust-issue]: https://github.com/loyalagents/hcp-spec/issues/101
[simplify]: https://github.com/loyalagents/hcp-spec/issues/128
[discovery-issue]: https://github.com/loyalagents/hcp-spec/issues/81
[draft]: https://github.com/loyalagents/hcp-spec/blob/e3490e195d910df5a4a625e9bb2d807a15809ac6/spec/2.0-draft-4/specification.md
[tasks]: https://github.com/loyalagents/hcp-spec/blob/e3490e195d910df5a4a625e9bb2d807a15809ac6/spec/2.0-draft-4/guides.md#L516-L533
[operator]: https://github.com/loyalagents/hcp-spec/blob/e3490e195d910df5a4a625e9bb2d807a15809ac6/spec/2.0-draft-4/specification.md#L404-L413
[actors]: https://github.com/loyalagents/hcp-spec/blob/e3490e195d910df5a4a625e9bb2d807a15809ac6/spec/2.0-draft-4/specification.md#L603-L623
[sharing]: https://github.com/loyalagents/hcp-spec/blob/e3490e195d910df5a4a625e9bb2d807a15809ac6/spec/2.0-draft-4/specification.md#L634-L650
[categories]: https://github.com/loyalagents/hcp-spec/blob/e3490e195d910df5a4a625e9bb2d807a15809ac6/spec/2.0-draft-4/specification.md#L1187-L1197
[own]: https://github.com/loyalagents/hcp-spec/blob/e3490e195d910df5a4a625e9bb2d807a15809ac6/spec/2.0-draft-4/specification.md#L1523-L1525
[report]: https://github.com/loyalagents/hcp-spec/blob/e3490e195d910df5a4a625e9bb2d807a15809ac6/spec/2.0-draft-4/specification.md#L1535-L1554
[errors]: https://github.com/loyalagents/hcp-spec/blob/e3490e195d910df5a4a625e9bb2d807a15809ac6/spec/2.0-draft-4/specification.md#L1802-L1816
[completion]: https://github.com/loyalagents/hcp-spec/blob/e3490e195d910df5a4a625e9bb2d807a15809ac6/spec/2.0-draft-4/specification.md#L1818-L1833
[consent]: https://github.com/loyalagents/hcp-spec/blob/e3490e195d910df5a4a625e9bb2d807a15809ac6/spec/2.0-draft-4/specification.md#L2072-L2104
[revoke]: https://github.com/loyalagents/hcp-spec/blob/e3490e195d910df5a4a625e9bb2d807a15809ac6/spec/2.0-draft-4/specification.md#L2140-L2173
[copies]: https://github.com/loyalagents/hcp-spec/blob/e3490e195d910df5a4a625e9bb2d807a15809ac6/spec/2.0-draft-4/specification.md#L2482-L2495
[scope]: https://github.com/loyalagents/hcp-spec/blob/e3490e195d910df5a4a625e9bb2d807a15809ac6/spec/2.0-draft-4/specification.md#L3523-L3534
[arguments]: https://github.com/loyalagents/hcp-spec/blob/e3490e195d910df5a4a625e9bb2d807a15809ac6/spec/2.0-draft-4/specification.md#L3563-L3571
[tools]: https://github.com/loyalagents/hcp-spec/blob/e3490e195d910df5a4a625e9bb2d807a15809ac6/spec/2.0-draft-4/specification.md#L3573-L3591
[stdio-errors]: https://github.com/loyalagents/hcp-spec/blob/e3490e195d910df5a4a625e9bb2d807a15809ac6/spec/2.0-draft-4/specification.md#L3881-L3909
[holder]: https://github.com/loyalagents/hcp-spec/blob/e3490e195d910df5a4a625e9bb2d807a15809ac6/spec/2.0-draft-4/specification.md#L3911-L3919
[first]: https://github.com/loyalagents/hcp-spec/blob/e3490e195d910df5a4a625e9bb2d807a15809ac6/spec/2.0-draft-4/specification.md#L4028-L4032
[oauth]: https://github.com/loyalagents/hcp-spec/blob/e3490e195d910df5a4a625e9bb2d807a15809ac6/spec/2.0-draft-4/specification.md#L4055-L4059
[lifetimes]: https://github.com/loyalagents/hcp-spec/blob/e3490e195d910df5a4a625e9bb2d807a15809ac6/spec/2.0-draft-4/specification.md#L4089-L4097
[approval]: https://github.com/loyalagents/hcp-spec/blob/e3490e195d910df5a4a625e9bb2d807a15809ac6/spec/2.0-draft-4/specification.md#L4122-L4131
[packages]: https://github.com/loyalagents/hcp-spec/blob/e3490e195d910df5a4a625e9bb2d807a15809ac6/spec/2.0-draft-4/specification.md#L4700-L4727
[controls]: https://github.com/loyalagents/hcp-spec/blob/e3490e195d910df5a4a625e9bb2d807a15809ac6/spec/2.0-draft-4/specification.md#L4729-L4747
[publication]: https://github.com/loyalagents/hcp-spec/blob/e3490e195d910df5a4a625e9bb2d807a15809ac6/spec/2.0-draft-4/specification.md#L4773-L4782
[discovery]: https://github.com/loyalagents/hcp-spec/blob/e3490e195d910df5a4a625e9bb2d807a15809ac6/spec/2.0-draft-4/specification.md#L4844-L4857
[mcp-auth]: https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization
[stateless]: https://modelcontextprotocol.io/specification/2026-07-28/basic#statelessness
[extensions]: https://modelcontextprotocol.io/specification/2026-07-28/basic/versioning#extension-negotiation
[local-security]: https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/local-server-security#the-stdio-trust-model
[host]: https://code.claude.com/docs/en/mcp#option-3-add-a-local-stdio-server
