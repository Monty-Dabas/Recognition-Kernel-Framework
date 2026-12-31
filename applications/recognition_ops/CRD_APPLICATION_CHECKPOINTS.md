# CRD application transfer: exact relative additive checkpoints

31 December 2026. Pinned [CRD-1–8 theorem](https://github.com/Monty-Dabas/Publications/blob/c9376d30b746a7bf41708a9fd61fd8297b2776f2/papers/emk-recognition-geometry/CIRCULAR_RECOGNITION_DYNAMICS.md), merged [PR #444](https://github.com/Monty-Dabas/Publications/pull/444). No new foundational assumption. This additive offline adapter leaves the 30 existing contracts, policies, source records, receipts, forecasts and action gates unchanged.

## CRDA-1 — Minimum channels for an aggregate with known total

For k fixed, distinct receipt categories, a batch's integer count vector c belongs to Z^k with nonnegative coordinates. The visible row V=(1,...,1) records the independently available total N, omitted U=I_k. The CRD relative additive rank is k−1 (rank [V;U]=k, rank V=1). On the unrestricted additive lattice any fewer integer linear readings leave a nonzero kernel vector by rational elimination and clearing denominators. Within a sufficiently large nonnegative count domain, that vector can be added to a nonnegative base with the same total. For a fixed bounded N the rank lower bound is not a lower bound on arbitrary digit encodings or all finite-domain codes. Sufficiency for every N: store the first k−1 counts, reconstruct c_k=N−sum of stored counts. Validate nonnegativity and total. Orientation, category definitions, epoch and total must remain externally bound; none is authenticated by this codec.

## CRDA-2 — Exact byte contract and matched baseline

Under the declared uint64 big-endian format, raw additional histogram payload is 8k bytes and the relative payload 8(k−1) bytes; a conventional omit-last codec produces identical bytes. Both have the same shared known total, codebook, authentication, framing and metadata excluded; accounting for added metadata and compute must precede deployment. If the total must be sent solely for the codec, the byte difference can vanish. No general compression, RAM or total network advantage against conventional optimized coding is established.

## CRDA-3 — Full receipt versus chronology

The original evaluator is called for each of the two explicitly synthetic scenarios per contract from the frozen Phase II fixture. Full receipt objects, not merely statuses, define the two category values. Replay all 16 length-four words per contract against an independent Counter of full canonical receipt objects. The reconstructed aggregate is exact for all 480 words. Distinct histories with equal counts (0101 and 1010) cannot be reconstructed; a duplicate-ID history distinction is kept in the full category definitions. No actual receipt, source evidence or ordered history may be deleted. The code cannot infer scenario completeness, select actions, or bypass verification.

## CRDA-4 — Three scoped portability lanes

* Recognition AI: aggregate counts of fixed distinct evidence/verification receipt types; preserve original proof obligations, context and ordered edit logs. This is not a neural inference-memory theorem.
* IEL/C-IEL: checkpoint histograms of verified receipt categories only, after existing validation. Do not use them as transaction histories, balances, commitments, nonce or double-spend protection. Exact G3 lift demonstrates why apparent wraparound is not sufficient for a unique ledger state.
* Relational Internet/SETU: acknowledged frame-class aggregates with independently bound totals and codebooks; use exact G3 single-generator transport only where the declared transport is actually that orbit. Frame content, packet order, cryptographic authentication, retransmission and loss reconciliation are distinct. G3 phase plus exact support reconstructs the sheet via 5 times support; phase-only alias and an off-orbit input are rejection controls. No network throughput measurement.

## CRDA-5 — REE cost boundary

At fixed known shared metadata, 8 fewer modeled bytes per histogram versus raw payload can reduce a measured marginal byte cost c by 8c, but additional encode/decode/metadata overhead h must be subtracted. Net benefit is strictly positive iff 8c>h within the declared linear cost regime. Matched omit-last coding ties. Exact rational positive and negative hypothetical scenarios supplied; no physical joules measured. For hardware: capture total two-way wire bytes, storage bytes, CPU time, and wall-plug incremental joules under identical authenticated workloads including serialization, codebooks/rekeys, retransmissions, decoding, and idle subtraction; paired randomized repetitions and uncertainty bounds. A positive lower confidence bound is required before claiming measured benefit; preserve losses and ties.

## Replay

From repository root: python -B -m applications.recognition_ops.crd_checkpoint_replay (also -OB). The standard library replay compares the pinned JSON exactly, tests every contract, general k, G3 signed controls, malformed payloads and overhead loss. Synthetic finite scope only, no field validation. Existing Phase II tests untouched. [Certificate](CRD_CHECKPOINT_CERTIFICATE.json) · [Codec](crd_checkpoint.py).
