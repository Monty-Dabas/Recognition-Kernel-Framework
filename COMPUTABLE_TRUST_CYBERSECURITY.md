# Computable trust for cybersecurity, banking and government continuity

**A valid login, a valid signature and a valid action are three different things.** Recognition makes the authorization of a specific action, the integrity of its context and the history of its execution independently checkable. The same RNKE, EMK and IEL architecture applies to digital transactions, documents, websites and critical services.

## Why this matters now — 27 December 2026

- [Bank of India exchange disclosure, 24 December 2026](https://nsearchives.nseindia.com/corporate/BANKINDIA2_24122026194751_SKM_36726122414200.pdf): the bank reported suspected compromise of some customer credentials in its application transaction flow and temporarily suspended transfers and addition of beneficiaries.
- [PTI, Rajasthan government websites, 24 December 2026](https://www.theweek.in/wire-updates/national/2026/12/24/rajasthan-govt-websites-taken-offline-after-suspected-ransomware-threat.amp.html): state portals were taken offline as a precaution following a suspected ransomware threat.
- [Reuters, Canada, 1 December 2026](https://www.reuters.com/world/canada-detects-unauthorized-network-activity-linked-ai-enabled-actors-2026-12-01/): unauthorized activity associated with suspected AI-enabled actors prompted possible temporary suspension of public-facing pages during patching.

These incidents motivate the applications below; none is evidence that the framework was deployed by the affected organizations or would have prevented the specific incident.

## Existing, executable components

| Component | Implemented verification |
| --- | --- |
| [SETU Mobile v2](https://github.com/Parveen117/Publications/tree/main/setu/mobile) | Hybrid ML-KEM-768/X25519 pairing, ML-DSA-65 signatures, authenticated messaging, EMK path checks, RNKE receipt chain and offline file proofs. Recorded 49 tests passed, 0 failed on 14 December. |
| [RNKE Gate](https://github.com/Parveen117/RNKE-GATE/blob/main/benchmark/README.md) | Default-deny tool-action authorization and signed offline-verifiable receipts. The 55-case benchmark blocked 35/35 designated hostile calls, allowed 16/16 legitimate calls and declared four gaps. Caller-to-resource binding, aggregate/rate controls and content inspection require additional controls. |
| [Information–Entropy Ledger](https://github.com/Parveen117/IEL-Information-Entropy-Ledger) | Replayable SHA-256 file commitments and ordered transitions. An authenticated independently retained checkpoint is required to detect a complete history rewrite. |
| [Recognition Operations](applications/recognition_ops/APPLICATION_VERIFICATION.md) | Local guarded import, exact input digest, atomic database commit and idempotent recovery. The 16 December record reports 195 Python test methods passed; concurrent acceptance at one checkpoint produced one commit and one conflict. |
| [Cryptography and recognition ledger systems](https://github.com/Parveen117/Cryptography-Recognition-Ledger-Systems) | Context, path, residue and certificate verification with conventional cryptographic anchors; this separate stack is post-quantum-ready. SETU is the specific implemented standardized post-quantum example. |

## 1. Banking — proof before money moves

Illustrative integration (not a connected bank or a tested banking product): a customer approves a transfer of INR 1,000 to beneficiary B. The bank independently authenticates the customer and confirms a signature over the canonical account, beneficiary, amount, currency, transaction identifier, expiry and policy version. It checks authorization, balance, sanctions and fraud rules, transaction freshness and cumulative limits against trusted current state. A change to INR 10,000, to the beneficiary or to a previously used transaction identifier fails the corresponding obligation.

A guarded atomic commit records the accepted action and receipt. A retry returns the existing outcome rather than transferring again. Independent authorization, caller/resource binding, step-up authentication and an atomic server-side replay check are essential; a stolen signing key or compromised approval device can still authorize fraud. SETU implements authenticated path checks, RNKE Gate implements policy-bound action receipts, and Recognition Operations implements guarded commit and retry in its own domain. The proposed bank integration combines these patterns.

## 2. Websites — verifiable publication and selective recovery

A service owner signs a manifest of approved build artifacts, configuration digests and release identifiers; a verifier compares each artifact with the manifest before deployment and verifies the previous independently anchored checkpoint. Administrative actions are subject to least privilege and explicit authorization. If one component fails verification, operators can quarantine it and restore a verified build from known-good immutable backups. Independently verifiable signed content can be served from an isolated, read-only mirror when a transaction service is unavailable.

These controls provide integrity, provenance and recovery checks; they do not prevent every vulnerability, malicious signed release, denial of service, ransomware infection or endpoint compromise. Retain ordinary security measures: timely patching, phishing-resistant MFA, network segmentation, WAF/rate limiting/DDoS mitigation, secrets management, monitoring and tested isolated backups. See [CISA recovery and segmentation guidance](https://www.cisa.gov/sites/default/files/2025-04/aa23-319a-stopransomware-rhysida-ransomware_2.pdf).

## 3. Government — offline verification without blind acceptance

An issuing authority signs a document, e.g. a land-record extract, educational certificate or license PDF. A verifier with the file, complete certificate and previously authenticated issuer key can independently check the digest, signature and path without contacting the issuing website. A cached copy can be used in a read-only continuity mode subject to freshness, expiration and revocation policy. Local requests can be queued with identifiers and reconciled against current authoritative state after connectivity returns; do not treat an offline queue as final settlement or a fresh revocation check.

[SETU's offline document proof](https://github.com/Parveen117/Publications/blob/main/setu/mobile/README.md#what-the-code-checks) already signs the file SHA-512 digest, metadata and EMK path using ML-DSA-65. Issuer identity and trustworthy time require separate authentication; offline verification cannot tell whether a document has been revoked after its last trusted status update.

## 4. Mathematics of quantum-resistant key establishment and signatures

Large fault-tolerant quantum computers threaten RSA and elliptic-curve public-key primitives because Shor's algorithm targets factorization and discrete logarithms. Post-quantum cryptography runs on ordinary computers and does not require a quantum processor. [NIST FIPS 203](https://csrc.nist.gov/pubs/fips/203/final) standardizes ML-KEM; [FIPS 204](https://csrc.nist.gov/pubs/fips/204/final) standardizes ML-DSA. These are designed to resist known large-scale quantum attacks, not proved secure against all possible future algorithms.

A simplified module-learning-with-errors relation is `b = A s + e (mod q)`, with public matrix A, secret vector s and small error e in the appropriate polynomial module. Recovering the secret or distinguishing these noisy samples is related to the hardness assumptions underlying ML-KEM. This is a conceptual equation, not an implementation of the standard. ML-DSA's lattice-based signature construction has its own short-vector/module-lattice assumptions.

SETU uses the library hybrid `ml_kem768_x25519` to obtain a shared secret, then derives domain-separated session and confirmation keys via HKDF-SHA256 with transcript binding. ML-DSA-65 signs pairing and submission data. Its document signatures separately commit to the file and the path. See [handshake implementation](https://github.com/Parveen117/Publications/blob/main/setu/mobile/lib/setu-pq/src/handshake.ts) and [document proofs](https://github.com/Parveen117/Publications/blob/main/setu/mobile/lib/setu-pq/src/proofs.ts). The initial hybrid exchange and document signature use standardized post-quantum primitives; subsequent ratchet updates use X25519, so a perpetual post-quantum forward-secrecy claim is not established. Deployment requires review of the protocol, algorithms, implementation, key lifecycle and side channels.

## 5. Framework mathematics — recognition before release

The general integration contract is an illustrative predicate, not a newly proved universal security theorem:

```
Accept(T) iff
    SignatureValid(T) AND KeyTrusted(T)
    AND ContextMatches(T, expected_context)
    AND Authorized(T, current_state, policy)
    AND Fresh(T, current_state)
    AND AtomicCommitSucceeds(T).
```

In SETU, five ordered SHA-256 stage digests represent protocol context. The sender and recipient independently obtain paths P_sent and P_expected. EMK compares their phases, curvature and residue, but exact matching of each digest and the overall commitment is mandatory. A zero curvature score cannot override a changed digest. When the outer delivery index changes while ciphertext stays fixed, the recipient withholds the message and can accept the original retry. The [one-file demonstration](https://github.com/Parveen117/Publications/raw/refs/heads/main/setu/mobile/index.html) and [EMK mathematics](https://github.com/Parveen117/Publications/blob/main/setu/mobile/EMK.md) make this concrete.

An illustrative chained receipt is `h_i = H(domain || h_(i-1) || canonical(record_i))`, where concatenation uses unambiguous encoding. IEL verifies linked transitions and compares against retained trusted anchors. Recognition is complementary to the cryptographic primitives: curvature and residue are diagnostic structures, not independent cryptographic hardness assumptions.

The native quantum calculator supports quantum-model simulation and verification in its declared domains; it does not supply evidence of RSA-breaking capability or prove new post-quantum cryptography. No new cryptographic hardness claim is made here.

## Reproduction and deployment

- Run SETU's [test instructions](https://github.com/Parveen117/Publications/tree/main/setu/mobile#clone-only-setu-and-run-the-tests).
- Run RNKE Gate's [55-case benchmark](https://github.com/Parveen117/RNKE-GATE/blob/main/benchmark/README.md).
- Replay [IEL file proof and ledger verification](https://github.com/Parveen117/IEL-Information-Entropy-Ledger#try-it).
- Follow [Recognition Operations verification](applications/recognition_ops/APPLICATION_VERIFICATION.md).

These are implemented components and concrete integration examples. The examples are not live deployments or independent production cybersecurity certification. A banking or government pilot must include threat modeling, secure key storage and rotation/revocation, independent security testing, audit anchoring, defense in depth, service continuity exercises and applicable regulatory controls. No new tests have been executed for this overview.
