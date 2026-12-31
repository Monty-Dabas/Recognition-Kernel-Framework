# URE 1.1 — sparse exact integer execution

Monty · 31 December 2026. Additive execution layer; v1.0 proof, certificates and gates unchanged. All declarations pass through the existing compiler. No new foundational assumptions.

For a rational matrix M choose L=lcm of entry denominators, store each nonzero coefficient of integer C=LM with its column. A rational state x=p/d maps to Cp/(Ld), exactly Mx. Dividing numerator and denominator by their common gcd leaves all components unchanged. Induction over any declared sequence gives exactly the v1.0 outputs after each step; no floating approximation or bound on magnitude is introduced. Sparse row evaluation uses O(nnz(M)) integer multiply-adds per application plus gcd/lcm and normalization. Integer bit complexity, denominator growth and compilation costs are separate; no general runtime theorem.

Acquisition still checks the complete exact observation consistency identities, with cross multiplication on integer vectors; PASS still required, action label and width validated. The compiled Python session snapshots immutable kernels, not a cryptographic authorization boundary. Do not deserialize untrusted Python objects. Existing full-carrier RSE spectral guard and catalogue search remain the compiler bottleneck. 

Exact normal and optimized Python replay: 243 matched contracts, all non-PASS refuse, rational sparse controls and malformed inputs. Run python -Bm applications.recognition_unified.fast_replay --verify (also -OBm). Compare v1.0 and v1.1 at equal declarations and outputs; compare conventional full state and conventional minimized state with the **same** sparse rational kernel as well. Real energy, neural memory and large-scale performance remain unmeasured. 
