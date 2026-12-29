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

An **enrollment** here links one installation of a registered integration
to one Context Subject at one provider. Each enrollment is revocable and can
span launches, credential rotations and several grants. Sam’s laptop and
desktop have separate enrollments under one client registration.
Prompt limits and Sam’s block apply to that client across enrollments.
The representation of this association remains open.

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
4. **Establish accountability.** Before prompting, authenticate the requester
   against its registration. Show the Client Operator responsible for how it
   handles context. Require a credible link between the registered client
   and the integration receiving credentials. Apply equivalent standards
   across HTTP and stdio.
5. **Use exactly one applicable grant.** The integration selects the grant
   independently of model output. It needs a reliable link to the task’s
   grant or explicit approval to share one designated grant across tasks.
   Otherwise it refuses the call. It cannot switch to a broader grant to
   satisfy a tool call. On each grant-authorized entry read or write, the
   provider authenticates the client, verifies the evidence required for
   that grant at this provider and matches the active grant to the client,
   enrollment and subject. Enforce action, scope, purpose and restrictions.
   Reject missing or conflicting evidence without substituting another grant.
6. **Support an existing host.** Demonstrate a complete path on an unmodified
   host using configured launch, provisioned credentials and ordinary MCP
   calls. Identify any added integration, its operator, how it selects a grant
   and on what basis it can return context to the host under [§3.12][sharing].
   A path that requires host changes to satisfy outcome 5 fails this test.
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
[editor’s preliminary feedback][editor], **start with change 3** and
revisit change 2 with the package discussion. We propose developing
change 1 alongside change 3.

| Change | Decision |
| --- | --- |
| **1. Provider-Mediated Authorization Profile** | Build on §13.7 with [Trust Tasks][trust-issue]. Define what a request and decision mean, who may request and receive authority, how the person approves and how prompt limits apply. |
| **2. Standalone eligibility** | Consider a package combining Core, General Context, the MCP Binding and the shared profile. Preserve First-Party’s same-operator restriction. [§19.1][publication] still requires an HTTPS discovery URL for MCP-only providers. Discovery without an HTTPS origin belongs with [#81][discovery-issue]. |
| **3. MCP stdio mapping** | Define how to discover the exchange and encode requests, outcomes, approved terms, per-call evidence, denial and revocation signals over stdio. Choose one common exchange every implementation of this route supports. Optional alternatives require explicit agreement. |

For Trust Tasks, we propose sharing the goals of obtaining a grant (1),
accountability (4), selecting and enforcing one grant (5) and independent
approval (7). Outcomes 2, 3 and 6 concern the stdio deployment. Trust Tasks
retain their own [proof and token rules][tasks].

### A package question even in the first stage

Suppose a provider already offers the HCP HTTP Binding and OAuth Interop.
It adds MCP over stdio only. What should clients infer from its discovery document?

Under [§18.2][packages], listing all the identifiers for a package claims
that package. Provider Interop permits MCP. Adding the MCP Binding identifier
completes the list for Agent Interop, which requires Streamable HTTP.
[§19.3][discovery] requires that identifier for an exposed
MCP binding and requires `mcp_endpoint` for Streamable HTTP. The endpoint
helps locate that transport but does not resolve the package claim or
advertise stdio support. How should a provider signal stdio without implying
Agent Interop? This question arises before a standalone package is available.

## What the integration presents

Let **C** be a copyable credential issued for this integration’s enrollment.
Use a separate C per integration per device so Sam can rotate or disable
each independently. Start with temporary grants.

```text
Registered writing assistant at Sam’s provider
  ├─ Laptop enrollment     Credential C1     Approved grant G1
  └─ Desktop enrollment    Credential C2     Approved grant G2
```

The provider refuses C2 with G1. A copy of C1 used on the desktop still
identifies the laptop enrollment. Possession cannot prove the physical
device, application, conversation or launch. The exchange below uses C
for the laptop credential.

```text
Assistant integration                  Local provider                    Sam
  Enroll installation             ───▶ Check link to registered client
  Receive C through setup         ◀─── Issue C for this enrollment
  Launch dedicated server with C  ───▶
  Discover and request access     ───▶ Verify C and registration
  Receive pending reference R     ◀─── Show R and requested terms  ───▶
                                       Record grant G1             ◀─── Approve
  Check R with C                  ───▶ Verify requester and outcome
  Show proof for R (token only)   ───▶ Verify link to original request
  Learn approved terms            ◀─── Deliver ID or securely release token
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

[MCP recommends environment credentials for stdio][mcp-auth] and
[allows custom authentication strategies][mcp-custom].
[MCP statelessness][stateless] precludes deriving identity from an earlier
request. In both candidates the provider checks C, supplied to the dedicated
server at launch, against the current enrollment on each protected call.
C provides no fresh proof of who sent a message. Checking C alongside a
token is specific to this proposal. [HTTP §9.3][http] allows bearer tokens.

| Step | C plus grant ID | C plus grant-bound access token |
| --- | --- | --- |
| On approval | The integration learns the identifier G1. | The integration securely receives a short-lived token T1 for G1. |
| On each entry call | The integration supplies G1 outside model arguments. | The integration presents T1 outside model arguments. T1 selects G1. |
| If C is copied | Its holder can use any active grant of that enrollment that accepts this method if the holder knows its ID. The ID offers no protection. | Knowing C and R alone does not let the holder collect the original T1. Copies of C and T1 together can still work. A holder of C can also start a separate request. |
| Main cost | Explain how this alternative fits the access-token rules, including lifetime, failure and late reporting. | Protect delivery, storage and presentation. Define recovery after a lost response, expiry and restart. |

**Why keep both candidates?** [We proposed C plus G1][proposal] because
the integration need not receive a new secret after launch. The
[editor’s preliminary view][editor] is that it could meet the intent of
§10.1 with four conditions. Explain the reach of a copied C, issue a
separately managed credential per integration per device, start with
temporary grants and have the integration supply G1 outside model arguments.

**Our provisional preference is C plus T1.** Draft 4 already uses access
tokens for [grant representation][oauth], [delivery to the requester][approval],
[lifetime limits][lifetimes] and [late sharing reports][report].
[Trust Tasks G6.4][tasks] also carries a token and separately verifies the
request issuer. A launch secret provides weaker evidence than that proof.

**Proposed delivery rule.** Another launch with C and R alone cannot
collect, recover or renew T1. For example, the integration could keep a
secret for each request, send a challenge derived from it with the
request and prove possession of the secret when collecting T1. Retries
cannot replace the original challenge. This borrows
from [PKCE][pkce]. [Device authorization][device-flow] illustrates polling.
The mechanism remains open. In this example, losing the secret before
collection requires fresh approval.

**A new request using a copy of C.** In either candidate, someone with a
copy of C can start a separate request under the same registered name.
On the token route, that caller can supply its own proof and collect a
token for a new grant if Sam approves that request. The provider’s trusted
interface should help Sam check the reference and terms against the request
Sam initiated. The reference helps distinguish requests. It cannot identify
which copy of the integration is asking.

Keep secrets out of model context, tool content and logs.
[MCP extension negotiation][extensions] can signal support. An agreed
metadata field can carry a value but cannot vouch for who chose it or
keep it confidential. Refuse unsupported delivery. Enforce the evidence
required for the grant even if both routes are available. If approval is
limited to stdio, prevent T1 from bypassing that restriction over HTTP.

**What Sam should see.** Show the operator, purpose, duration and
[maximum time a copy can be used][copies]. If access expires at 10:15, a copy
disclosed at 10:14 could still be usable until 11:14. Without a notification
endpoint, an hour from disclosure is the ceiling. Revocation notice can end
use sooner.

For C plus G1, the approval could say “Other launches can use this access.
Anyone who copies this integration’s credential and learns the grant ID
could use it too.” For T1, explain who can obtain or recover the token,
the risk of copying both credentials and the possibility of a new request
from someone with just C.

## Who can make this work on an existing host?

Supplying C at launch shows only how the server gets a credential. We
have yet to demonstrate an accountable registration, independent selection
and a permitted path for the result on an unmodified host. Consider two
arrangements.

```text
Host’s own registered integration  ── HCP over stdio ──▶ Local provider

Unmodified host ── ordinary MCP ──▶ Registered adapter ── HCP over stdio ──▶ Local provider
```

**Which task is calling?** [MCP][stateless] allows unrelated tasks to share
a process. If the adapter cannot reliably tell them apart, we propose
allowing one designated grant only if Sam explicitly approved its use
across all tasks using that adapter. Each entry operation still requires
the designated evidence and stays within the approved purpose and scope.
The adapter cannot default to the only active grant or silently switch grants.
If Sam approved access for one task and the adapter cannot establish that
a call belongs to it, the adapter refuses the call.

**Who receives the result?** An adapter using its own credentials is the
HCP client. Its operator answers for the result. In this example it may
return the disclosed entry to a separately operated host only if that host
qualifies as a [processor][sharing] named at approval. [Guide G5.9][hosted-model]
explains how retention of prompts or outputs affects eligibility. An
independent assistant needs its own grant and retrieves the entry under
that grant. Installing a plugin or supplying a host account does not
establish a processing agreement.

[Local stdio assumes trust between peers][local-security].
The deployment must protect the provider’s store, credentials and approval
interface from unauthorized access.

**What if nobody has registered the assistant?** For the first stage,
[§13.7][approval] already requires refusal of a request from an unregistered
client and authentication against its registration before prompting.
[§3.2.8][operator] allows registration during the first approval interaction.
The provider can use fetched metadata for names, but how does it verify
that the integration receiving C belongs to that registration?

We favor keeping §13.7’s rule in the shared profile. A warning alone leaves
[actor invariant 3][actors] unresolved. Sam can run a client personally,
but cannot accept responsibility for a company Sam does not control.

## Proposed acceptance scenarios

These are design checks for the candidate exchange. Observe the integration’s
selection and the provider’s enforcement separately. A provider cannot tell
who selected a valid grant by inspecting the evidence alone.

| Exercise | Expected result |
| --- | --- |
| A second team starts without a grant and connects the same client to two providers using published instructions. | Only configuration changes. Both support the same request, decision, terms and evidence path. A discovery-only launch neither prompts nor spends a one-time code. |
| On an unmodified host, enroll, obtain approval, read twice, revoke and retry. | Both reads succeed and the retry fails. Identify the component selecting and presenting evidence, its operator and the basis for returning the result to the host. |
| Two Provider Interop providers expose MCP over stdio. One also offers Streamable HTTP. | Clients discover both stdio routes. Only the second provider signals Agent Interop. |
| Someone supplies a product label, a copied pairing code or a real company’s metadata for unrelated software. | Refuse enrollment without an authenticated link to the registered client. A code can locate a request. Replay confers no authority. |
| An adapter holds the grant. The host has a different operator who is unlisted or fails a processor condition. | The adapter withholds the entry. The host cannot use the adapter’s grant. |
| The requester tries self-approval using C or an unauthenticated local interface. Sam separately declines and blocks the client. | Neither attempt creates a grant. Replacing C or re-enrolling the same client does not restore prompts. |
| The first reply is lost before the client learns R. Retry using the same client-generated request reference, then change the terms and reuse that reference. | Recover one logical request and one prompt. Reject conflicting terms. Keep pending, declined, expired and approved outcomes distinct. |
| Another enrollment checks R, or G1 ends before the first poll. | Disclose nothing about another enrollment. An old decision cannot revive a grant or release a usable token. |
| Sam chooses a formatting purpose. The client queries, retrieves a result, then asks for work context or a different purpose. | Both authorized reads succeed. Refuse the out-of-scope request. |
| An entry belongs to both a Low and a High category. Request it through the Low category. | Withhold it under the proposed initial High-sensitivity restriction. |
| Two tasks share a process and enrollment. The model requests the other task’s broader grant or data only it covers. Repeat without a reliable way to tell the tasks apart. | Never switch grants or copy a model-selected ID. Refuse the out-of-scope request. Without a reliable task signal, refuse task-specific access. Under the proposed shared option, present only the explicitly approved shared grant. |
| Mix credentials and grants across device enrollments, two people using the same client, or two providers. Also try missing evidence and conflicting selectors on a write. | Refuse before reading or committing. Do not disclose another grant’s existence. Address [§10.2’s rule for ignored write arguments][arguments] explicitly. |
| A second launch shares C and knows G1. Close the first launch and restart the server. | Closing the first launch leaves G1 active. C plus G1 can work on the ID route. The token route still requires T1. No automatic choice of the latest grant. |
| Both mechanisms are supported. A caller deliberately presents C and G1 for a grant requiring T1. | Refuse even if the ID is correct. A different mechanism cannot weaken the evidence required for this grant. |
| The requester lacks protected delivery support, T1 expires, or a token restricted to stdio is presented over HTTP. | Withhold unsafe delivery or deny the call. Reject automatic fallback. Check where tokens appear, including logs. |
| A second launch has copied C. It tries to collect the first launch’s T1 with C and R, then with substitute proof. It also starts a new request with its own proof. | Both attempts to collect T1 fail, even if the first launch lost its reply. Recovery requires the original proof, enrollment and current grant. Sam can distinguish the new request. Only a separate approval can let that caller collect its own token. |
| Rotate or disable C on one device. | Old C fails even on an open pipe. Other device credentials still work for their own enrollments. A failed credential check alone reveals no grant state. |
| Revoke G1 before a read result is handed to transport. Retry after the same enrollment gets a new grant. | Recheck immediately before handoff, withhold the result and reject G1 retries without substituting the new grant. |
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
[hosted-model]: https://github.com/loyalagents/hcp-spec/blob/e3490e195d910df5a4a625e9bb2d807a15809ac6/spec/2.0-draft-4/guides.md#L432-L440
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
[http]: https://github.com/loyalagents/hcp-spec/blob/e3490e195d910df5a4a625e9bb2d807a15809ac6/spec/2.0-draft-4/specification.md#L2765-L2767
[mcp-custom]: https://modelcontextprotocol.io/specification/2026-07-28/basic#auth
[pkce]: https://www.rfc-editor.org/rfc/rfc7636.html#section-4
[device-flow]: https://www.rfc-editor.org/rfc/rfc8628.html#section-3
