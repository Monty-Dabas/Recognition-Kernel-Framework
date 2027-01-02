# Sovereign Curvature Safety — SCS-10 reference implementation
Monty | 2 January 2027 | Source-review SDK module; fictional units only.

**Proved scope:** computation-independent authorization integrity, conservation,
reserve protection and at-most-once authorized local settlement in the declared
finite reference, provided the independently protected trust boundary and atomic
append contract hold. No assumption about the hardness of public cryptography.
Not a proof of unbreakable encryption, universal cryptographic safety, physical
EMK isolation, availability, or a guarantee about deployed coins, wallets,
networks or financial systems. A public reference-only change leaves unchanged
security experiments unchanged; the present module is a separate operational
research example, not a change to existing cryptographic systems.

## Run and challenge
From a checkout containing this module (Python 3.12):
```sh
python3.12 -B -m recognition_sdk.sovereign_safety --verify
python3.12 -OB -m recognition_sdk.sovereign_safety --verify
PYTHONPATH="$PWD" python3.12 -B sdk/redteam_sovereign_safety.py
```
The module is also included in the local review wheel. Its verifier raises on
a failed obligation in both normal and optimized Python. The separate red-team
script is intentionally assertion-enabled and refuses -O. The exact quotient
check and software tests support the proof; they are not independent review,
a security audit, or proof of the Python/SQLite runtime.

## SCS-10A: native seam-memory carrier and zero specialization
Declare a typed carrier of commissioned scope s, initial ledger x0, and ordered
lawful event words J over three cuts (approve, revoke, submit). The source and
complementary channel are the current readout x and retained word J. Admit
operators A_t (protected approval), R (protected revoke), and P_b (public
bounded bytes); incompatible observations return a hold/stutter. Composition
is ordered append, not clock elapsed time. Recognition is exact scoped intent
equality; unresolved inputs produce a hold, not a transfer. Define the native
finite operator carrier as the free real linear span of lawful basis histories
with delta pairing; the deterministic append/readout operators extend linearly.
The zero-reading projection pi0 sends each history basis vector to its
deterministic state x and extends linearly. It forgets the word, not its effects.
Define E_e on histories as append e only for an admitted state change, and T_e
on states by the same typed transition. On every basis history,
pi0 E_e[J] = T_e pi0[J], hence on their linear span and every ordered composition
by induction. A rejected event is identity on the history and its state.
This is the declared finite recognition/seam carrier and its classical
specialization; no identification with physical EMK geometry, universal
lambda-space, or a specific hardware substrate is assumed.

## SCS-10B: full code-level transition refinement
Source: `recognition_sdk/sovereign_safety.py`. The following proof covers
the reference implementation by inspection and induction under explicit
language, storage and mediation contracts. It is not a mechanized proof of
CPython, SQLite, an OS, power-loss persistence or a hardware system.

Contracts:
1. The initial commissioned scope is unique across relevant independent
   instances, and genesis is authentic. Only the protected service can call
   initialize_journal, local_authorize, local_revoke, or the private transaction
   interface, select the root path/scope, and configure test hooks. All public
   inputs go solely to submit(bytes); no Python objects, database handles,
   service code execution or filesystem access are exposed there.
2. The protected storage serializes BEGIN IMMEDIATE writers, transaction
   commit is atomic and durable in the assumed fault model, and committed
   events cannot be silently modified, deleted, or rolled back. Missing or
   malformed state must not reinitialize. SQLite simulates the contract; an
   independent root is necessary in deployment, not supplied by this SDK.
3. The authoritative journal commit IS the modeled irreversible effect.
   No external actuator, token bridge, wallet, payment or second independent
   effect is part of this implementation. Mirror data never authorizes effects.
   Mirror destinations are supplied by trusted configuration; enforce OS
   isolation of root and public cache even against path races and privileged
   filesystem access. Crash recovery assumes the protected store is reachable.
4. The runtime implements ordinary Python integer/bytes semantics, JSON parsing,
   SQLite transaction and filesystem contracts. We do not assume integrity of
   attacker-supplied credentials, signatures, encryption or public hashes.

Let state x=(v,a,b,k,n,i); invariant v>=2, a,b>=0, v+a+b=8,
0<=k<=6, k<=a+b, k<=n<=2^63-1, and i absent or an allowed recipient
and positive integer m<=v-2. Version k counts completed settlements; n
counts all admitted state changes. Genesis (8,0,0,0,0,None) satisfies it.

**Exact public decoding.** submit rejects non-bytes and empty or oversized
outer byte strings. parse_scope checks strict UTF-8 JSON with duplicate-key
rejection, exactly instance and command, exact string scope, dictionary body,
no non-finite numbers; decode then enforces exact command fields, fixed ledger,
operation and source, known recipient, integer (not bool/float) amount,
version and epoch in range. Parsing errors hold. Every return is either no
command or the exact typed tuple (recipient,m,k,n); the original bytes need
not be canonical, and different valid encodings of the same tuple are the
same request. The proof covers all byte strings, not just fuzz samples.

**Case partition of the actual functions.** local_approve refuses invalid
amount/recipient or exhausted counter; otherwise only increments n and
replaces intent with a valid one. local_cancel only increments n and clears
intent (or stutters at exhaustion). request refuses invalid parse, exhausted
counter, unequal current intent, or insufficient reserve. On success m>=1
and m<=v-2, and it sets v'=v-m, transfers exactly m into the selected recipient,
k'=k+1, n'=n+1, clears intent. Thus conservation and nonnegativity are exact;
k'<=a'+b' by m>=1, and k'<=6 by reserve. k'<=n' and n'<=MAX_COUNTER.
Each admitted debit equals the protected intent; every subsequent public
replay of that tuple fails because n advanced and cannot wrap. A subsequent
new local approval creates a new authorization, not the same one. Wrong
instance holds even when all other fields match; uniqueness of scope is a
commissioning premise. No other transition debits the ledger.

**Refinement relation.** Relate concrete committed database D to abstract word J
iff the commissioned metadata agrees, ordered rows 1..n match lawful events and
their stored post-state encodings, and replay from genesis returns x and the
commit list. _replay reconstructs that relation at every transaction: scope,
contiguous sequence, nonstutter, invariant, exact post-state, intent equality
on commits and commit count. Its loop invariant is the relation for the
processed prefix; the empty prefix is genesis. _apply acquires a single writer
transaction, replays the old committed word, applies exactly one _event, and
checks the invariant. A stutter appends nothing. A nonstutter inserts exactly
one (n+1)-row and verifies the entire new word before commit; the admitted
event is the original trusted or public input. Under Contract 2 its commit
linearization point is that atomic append. Rejection or an aborted transaction
leaves the prior prefix; an exception after commit may report
UNKNOWN_RECONCILE but cannot undo the committed effect or permit replay.
Hence every concrete committed execution refines one abstract ordered
execution; interleavings serialize. _connect opens mode=rw; absence cannot
create a new journal. _replay rejects inconsistency. Ordinary update/delete
triggers are defense in depth, not an adversary-proof root.

**Recovery.** Before committed append, replay recovers old J; after committed
append, replay recovers extended J. A missing response is not evidence of
noncommit. Retry stale intent holds; inspect obtains authoritative state.
Counter-only recovery is insufficient: crash-before-commit and rollback-after-
commit can yield identical observed counter and old snapshot. The independent
ordered journal makes the modeled effect and its protected record one commit.
Changing/deleting/replacing the external mirror does not change this relation.
Rolling back the authoritative root itself breaks the premise; the negative
control deliberately demonstrates replay in that case. An unmediated external
effect would need a separate atomic or idempotent protocol.

## SCS-10C: quantum-adversary lift for the actual classical ingress
Admit finite-dimensional quantum channels as a **representation** of untrusted
state preparation, not a new native primitive. The public SDK only accepts a
classical byte string. A quantum adversary with arbitrary reference entanglement
may induce any distribution over strings at that boundary via an arbitrary
measurement or classical output operation. Conditional on every output b and
each safe protected history, SCS-10B yields a lawful transition, regardless of
its probability or provenance. Summing the conditional probabilities of a
forbidden commit gives zero. Induct over every adaptive invocation, including
unbounded computational power at each finite prefix. A countably infinite
sequence of invocations is safe in the sense that the union of all finite-prefix
violations has probability zero if the contracts always hold. This is authorization
integrity, not secret-message security; a public exact authorized tuple may be
submitted first by any sender. The theorem covers this SDK's actual byte port,
not a hypothetical directly coherent hardware control line.

For a separately defined coherent channel Phi with safe-input projector P
and forbidden-output projector Q, Gamma=P Phi*(Q) P satisfies
0<=Gamma<=P. With rank d and normalized maximally entangled probe supported
on P, p_Omega=Tr(Gamma)/d. Positivity yields
p_Omega<=||Gamma||<=min(1,d p_Omega), so exact zero iff Gamma=0.
This is an all-input certificate for that complete channel, including arbitrary
entrained reference memory. Every irreversible prefix must satisfy it or carry
a sticky forbidden-event flag. An endpoint can conceal a prior crossing.
An exact simulator can verify a specified ideal finite circuit, not prove that
the physical port matches it. The calculator's two-bit request predicate is a
small independent ideal witness, not the entire wire parser or storage system.

## Verification and deployment boundary
The exact finite quotient eliminates epoch magnitude away from the exhaustion
boundary (only equality/current vs stale matters). The checker enumerates all
reachable reduced states and fresh/mismatched versions and epochs; the exhausted
case stutters. The proof partitions all syntax and transition cases, beyond the
finite sample tests. Software tests exercise random bytes, mutations, races,
namespace replay, process crash boundaries, cache recovery, and the deliberately
failed root-rollback assumption. Tests are reproducible by third parties; no
independent audit is represented as completed. A full deployment claim requires
a checked implementation of the protected root, complete mediation, independent
physical qualification and verification of any new external effect protocol.
The source and theorem do not certify existing encryption or any deployed
financial or quantum hardware system. Existing notices and permissions unchanged.
