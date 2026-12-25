# Baseline digest: finite initial union

AI-assisted source reading and exact arithmetic; not a new bound.

## Source map

- [BBMST, arXiv:1811.03547v1, §8, Theorem 8.1](https://arxiv.org/html/1811.03547v1#S8):
  exclusion threshold 616000 for finite systems with distinct moduli.
  The first 51 prime coordinates use zero distortion; (26) estimates
  remaining mass by the reciprocal sum of admissible smooth moduli.
  Next, second-moment control yields the finite mass recurrence through
  prime index 51000. Equation (27) is evaluated with the two-threshold
  smooth-divisor recurrence; geometric tails close the exponent sums.
  Corollary 6.3 closes the prime tail. This digest does not reproduce
  those numerical values. The moment estimates are in §3.1 of v1.
- [DLLY, arXiv:2611.15110v1, §3](https://arxiv.org/html/2611.15110v1#S3):
  Lemma 3.1 replaces the vector of nonnegative weighted residue-class
  indicators by a common random divisor vector under the conditional
  prime-power density bounds of Theorem 2.6; the functional must be
  increasing and directionally convex. Lemma 3.2 retains the smaller
  conditional density multiplier via a capped correction. For uniform
  cap c, actual bound kappa(a), and B(A) the weighted future increments,
  the correction is (c-kappa(a))*min(B(A),theta); theta <= 1/c is needed
  at the hinge to preserve convexity. Do not optimize it by dropping the
  cap without a replacement argument. Lemma 3.3 propagates reductions
  through a common positive kernel.
- [DLLY §6.1](https://arxiv.org/html/2611.15110v1#S6.SS1):
  threshold K=14000; all moduli assumed at least K and pairwise distinct.
  Nine primes through 23 are unmodified uniform coordinates. The initial
  union bound is followed by the scalar bound, admissibility savings,
  conditional-density savings, and directed-rounded/untruncated-moment
  tail estimates. Only the initial term is replayed here.

## Exact replay (equation 51)

For each nonempty support S of the nine primes, subtract the finite
reciprocal sum of S-supported integers below K from the geometric
reciprocal sum over all positive exponents. These are valid upper bounds
on the probabilities of the grouped initial events by distinctness and
the union bound. Events on disjoint supports have independent coordinates.
The dependency-graph polynomial Q_U obeys the subset recurrence in §6.1.
Compute all 512 rational values and verify positivity. For coordinates
of event weights ranging from 0 to their upper bounds, the partial
derivative with respect to a support weight equals minus the lower-
dimensional complementary polynomial. Induction establishes positivity
and monotonicity throughout this box; Lemma 2.11 then gives the initial
loss bound. No numerical rounding is necessary in this component.

Run from repository root:

```sh
python3 -m unittest -v
python3 -m benchmarks.dlly_initial_union --out /tmp/dlly-initial-replay.json
```

Both direct trial division and smooth-number exponent enumeration
agree on every weight; evaluating the recurrence with opposite pivot
choices agrees on every Q. All 512 are strictly positive. The published
fraction for I0 is exactly recovered. Against the ordinary union bound
on the same nine coordinates, initial loss changes from approximately
0.1041431738264 to 0.1037617463589, a reduction of 0.0003814274675.
This measures a known technique, not a novel improvement.

Next: reproduce one finite scalar-stage computation at the same K
and fixed parameter schedule before attempting a parameter change.
Later terms of the full theorem, statement correspondence, external
review, and independent Lean replay remain unverified here.
