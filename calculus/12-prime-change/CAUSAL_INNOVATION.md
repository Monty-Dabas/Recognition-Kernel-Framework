# Development 01 — actual prime causal memory and return-relative innovation

29 December 2026 (IST) · Exact written development. [Collection](../README.md) · [Core multi-cut law](../00-recognition-residue/MULTICUT_COMPOSITION.md). Prior sources and their claim boundaries are retained; no new certificate replay or physical validation.

Use exactly the unnormalized actual Möbius cut-cube coefficient C_(P,T)(t) of [TCM-6](https://github.com/Parveen117/Publications/blob/54393ba33e8de6af08a0e32e189bfd9971c39961/papers/layered-shunya/prime-gamma-flux/TWO_SIDED_CHANGE_AND_PRIME_MEMORY.md#tcm-6--actual-divisibility-cut-cube-and-unnormalized-signed-refinement). All functions vanish for t<0. For a next actual prime q write L=log q, A_q f(t)=f(t-L)/q, C=C_(P,T), C_new=C_(P union q,T union q). TCM-6 proves C_new=-(Iop+A_q)(Iop-A_q)^(-1) C. The inverse is pointwise finite at each cutoff. There is no prime distribution assumption.

## CPI-1 — Separate necessary sign-return memory from new innovation

By the algebra Iop+A_q=(Iop-A_q)+2A_q,

    C_new = -C + J_q,
    J_q = C_new+C
        = -2 A_q (Iop-A_q)^(-1) C
        = -2 sum_{k=1}^{floor(t/L)} q^(-k) C(t-kL).

The -C term is exactly the old signed channel carried forward under new-cut reversal. J_q is the added causal innovation; this decomposition is fixed by the inherited sign convention and the demand that the added term be this explicit causal delay, not by fitting a cancellation. The old unsigned-in-q reading C_(P union q,T) equals C. For t<L, J_q=0 and C_new=-C exactly. The new signed channel is thus not simply the new innovation.

## CPI-2 — Exact nonvanishing initial causal innovation on actual arithmetic

For 0≤u<log 2, only integer n=1 contributes to the actual arithmetic. Its I(1)=-1 and all divisibility labels are absent, so C(u)=(-1)^(|T|+1). For L≤t<L+log 2, only the k=1 delay contributes (L≥log 2). Consequently

    J_q(t) = -2 (-1)^(|T|+1)/q = 2 (-1)^|T|/q.

This exact nonzero plateau exists for every next actual prime q and every old sign subset T. It is a raw arithmetic innovation, not a numerical failure of cancellation and not an off-axis spectral witness. For q=2, T empty, C(log 2)=-1/2, C_new(log 2)=3/2, and J_q(log 2)=1, in agreement. In particular an attempted inference that all raw signed innovations must vanish is false even at the first actual scale. A map to an adverse radial spectral quantity must distinguish this necessary causal memory.

## CPI-3 — Finite-depth stability of the causal readout

For any finite t-horizon [0,R] use the essential sup norm (or any L^p norm, 1≤p≤infinity) with zero extension before t=0. A_q is a truncated delay with norm at most 1/q; the inverse (Iop±A_q)^(-1) is a finite Neumann sum on the horizon since some power of A_q is zero almost everywhere. (For pointwise sup choose a power with kL>R.) Hence each inverse has norm at most q/(q-1). For T_q=(Iop+A_q)(Iop-A_q)^(-1) and its inverse the triangle inequality gives

    ||T_q||, ||T_q^(-1)|| ≤ (q+1)/(q-1).

In particular

    (q-1)/(q+1) ||C|| ≤ ||C_new|| ≤ (q+1)/(q-1) ||C||,
    ||J_q|| ≤ 2/(q-1) ||C||.

These are exact uniform-in-finite-horizon bounds on unnormalized raw functions. They do not assume a decay rate for C, nor constitute an estimate on the full depth product. They show that a new signed interaction is near the negative of the old one in these norms, rather than necessarily contractive. On any horizon with nonzero C, the new C also cannot vanish identically. This rules out treating raw signed sector memory as a vanishing adverse quantity. The same proof works for every finite q-set refinement, by composition, with product bounds; no uniform infinite product bound is claimed.

## CPI-4 — Precise open bridge

MCC-4 gives a positive comparison defect only for actual typed adjoint arrows on a declared positive carrier. The present C,J are causal signed scalar arithmetic functions, not those arrows and not the spectral RPT H. We have separated carried sign-return memory from explicit new causal innovation directly from actual primes; neither is automatically identical to an adverse radial residue. To advance RH, a source-faithful map must show which arithmetic combination is the RPT adverse channel, and prove that it vanishes on its actual faithful seed. CPI-2 is a direct obstruction to equating the unwanted radial residue with the raw new innovation without such a map. No RH proof, new positivity conjecture or normalization is introduced.
