# C90 Autonomous Research Loop

Goal: evaluate how proof techniques improve upper bounds for C90 as a function
of search and verification cost, rather than only tracking the record itself.
Inspired by [Champions of the Riemann zeta function](https://arxiv.org/abs/2612.39589).
The analogy is methodological: proof performance depends on the proof family,
search policy and resources, not merely on the mathematical constant.

## Current implementation (Phase 1)

- Existing `watch.py` and daily schedule are the only discovery producer.
- `literature/ledger.py` consumes its JSON and maintains stable work identifiers,
  explicit URL/DOI cross-post aliases, observed versions, timestamps and source health.
  Title similarity alone does not imply identity. Repository hits may describe
  multiple bounds. A missing hit never deletes a previous entry.
- The same GitHub Actions workflow restores the previous same-branch ledger and
  uploads `c90-research-ledger` (ledger and delta); the original candidate artifact
  is unchanged. No additional scheduled search, credentials, or repository write
  permission. Development pushes test without repeating discovery.
- `digest/initial-graph.json` is a deliberately incomplete source index, not a
  machine-verified proof graph.
- `benchmarks/distortion.py` gives a tiny exact-arithmetic component experiment.
  Its input is a fixed fiber profile, and it compares hinge expectation and
  moment majorants for rational delta values. The second-moment bound follows
  from (a-2d)^2 >= 0 when a >= d; it is trivial when a < d. The first-moment
  bound follows from 0 <= a <= 1. The toy future penalty is illustrative only.
  Neither the input profile nor this comparison proves a general C90 bound.

Run locally:

```sh
python3 -m unittest -v
python3 watch.py --out reports
python3 -m literature.ledger --snapshot reports/candidates.json --out reports/research
# On the next snapshot, use --previous path/to/previous/ledger.json.
python3 -m benchmarks.distortion --config experiments/single-stage-distortion-v1.json --out reports/benchmark/run-1.json
```

The ledger is a rolling artifact, not permanent archival storage: GitHub retains
it for at most 90 days per run. Archive reviewed snapshots as versioned data
before expiry; if restoring an expired artifact, stop and recover rather than
silently overwrite it. If no ledger is found among the last 30 successful runs,
the workflow reports a bootstrap. Back up the ledger before long pauses.

## Next phases

1. Digest BBMST (Theorem 8.1) and DLLY (Lemmas 3.1–3.2, Theorem 1.3(i)).
   Mark exact hypotheses, conclusion, ref dependencies, error/rounding policy,
   source versions, and the distinction between a theorem and a numerical
   assertion. Then reproduce one accessible, pinned upper-bound certificate
   (e.g. Iqbal) using independently inspected code. Do not automatically execute
   third-party repositories or retrieved metadata.
2. Fix one baseline threshold and compare the per-stage loss under one change
   at a time, with same parameter domain and search/verification budget:
   parameter tuning, inequality substitution, higher moments, tail estimates,
   then changed measures. Record failures, timeouts and no-improvement runs.
3. For every full attempt record source/commit, inputs, random seed or
   deterministic search policy, hardware, CPU/wall time, peak RAM, AI model
   and tokens where measurable, each stage bound, total loss/margin, output
   certificate hashes, and independent verifier versions. Do not guess missing
   historical compute costs. Reserve 30 CPU-minute research trials initially,
   one at a time; larger budgets are a separate decision.
4. Verification stages: numerical candidate, exact certificate arithmetic,
   independent replay, theorem-statement/encoding correspondence, Lean kernel
   checking including axiom audit, and peer review are independent attributes.
   A total upper bound L(m)<1 yields C90<=m-1 only when a valid universal
   noncoverage theorem supplies that implication for the unrestricted family.
   A float result or a passing unrelated test is not the theorem.
5. Generate public summaries and progress curves from reviewed runs. Separate
   reported literature records from locally attempted and independently
   verified bounds. Compare equal budgets and record rejected attempts in the
   denominator. Make proof strategy, compute, and time distinct axes.
   Track changes in per-stage loss and use Pareto comparisons for bound,
   compute, proof complexity and verification cost.

## Operating policy

Keep the existing discovery schedule; the research loop consumes its outputs.
No automated external PRs, comments, record promotion or paid API calls.
Public repository records must not include credentials or private research data.
Before public mathematical claims, review source validity and precise scope.
AI assistance is disclosed; the code and initial index do not establish new
mathematical results. A separate, durable reviewed run archive and full
baseline certificate reproduction are still open.
