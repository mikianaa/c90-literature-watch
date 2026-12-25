"""Exact-arithmetic replay of DLLY arXiv:2611.15110v1 §6.1, eq. (51).

Component only: no assertion about the later stages or C90.
"""
import argparse
import hashlib
import json
import platform
import resource
import subprocess
import time
from fractions import Fraction as F
from math import prod
from pathlib import Path

PRIMES = (2, 3, 5, 7, 11, 13, 17, 19, 23)
K = 14000
PUBLISHED = F(183094911650617622458764685359451238903,
              1764570451786702440402513892265164800000)


def weights(primes=PRIMES, k=K):
    """Geometric-series sum per support, minus each excluded smooth modulus."""
    out = [F(0)] + [
        F(1, prod(p - 1 for i, p in enumerate(primes) if mask & (1 << i)))
        for mask in range(1, 1 << len(primes))
    ]
    for n in range(2, k):
        m, mask = n, 0
        for i, p in enumerate(primes):
            if m % p == 0:
                mask |= 1 << i
                while m % p == 0:
                    m //= p
        if m == 1:
            out[mask] -= F(1, n)
    return out


def independent_weights(primes=PRIMES, k=K):
    """Cross-check by recursively enumerating bounded prime-exponent vectors."""
    excluded = [F(0)] * (1 << len(primes))
    def visit(i, n, mask):
        if i == len(primes):
            if mask:
                excluded[mask] += F(1, n)
            return
        visit(i + 1, n, mask)
        p = primes[i]
        n *= p
        while n < k:
            visit(i + 1, n, mask | (1 << i))
            n *= p
    visit(0, 1, 0)
    return [F(0)] + [
        F(1, prod(p - 1 for i, p in enumerate(primes) if mask & (1 << i)))
        - excluded[mask] for mask in range(1, 1 << len(primes))
    ]


def subset_polynomials(w, highest=False):
    """Q recurrence with arbitrary pivot; all proper submasks already evaluated."""
    q = [F(1)]
    for u in range(1, len(w)):
        b = 1 << (u.bit_length() - 1) if highest else u & -u
        ans = q[u ^ b]
        s = u
        while s:
            if s & b:
                ans -= w[s] * q[u ^ s]
            s = (s - 1) & u
        q.append(ans)
    return q


def evaluate():
    w = weights()
    if w != independent_weights():
        raise ArithmeticError("support-weight implementations disagree")
    q = subset_polynomials(w)
    if q != subset_polynomials(w, highest=True):
        raise ArithmeticError("pivot evaluations disagree")
    if min(w) < 0 or min(q) <= 0:
        raise ArithmeticError("support weight or positivity check failed")
    union = sum(w)
    initial = 1 - q[-1]
    if initial != PUBLISHED:
        raise ArithmeticError("does not match published equation (51)")
    return {
        "weights": [str(x) for x in w],
        "Q": [str(x) for x in q],
        "positive_Q_count": len(q),
        "min_Q": str(min(q)),
        "I0": str(initial),
        "union_bound": str(union),
        "initial_loss_reduction_vs_union": str(union-initial),
        "published_I0_matches": True,
        "enumeration_and_pivot_cross_checks": True,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    t, c = time.perf_counter(), time.process_time()
    result = evaluate()
    wall, cpu = time.perf_counter()-t, time.process_time()-c
    record = {
        "schema_version": 1,
        "experiment_id": "dlly-initial-union-v1",
        "status": "completed",
        "scope": "component_only",
        "source": "https://arxiv.org/html/2611.15110v1#S6.SS1",
        "threshold": K,
        "primes": PRIMES,
        "base_code_commit": subprocess.check_output(["git","rev-parse","HEAD"], text=True).strip(),
        "implementation_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "resources": {"cpu_seconds": cpu, "wall_seconds": wall,
                      "peak_rss_bytes_process": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024,
                      "platform": platform.platform(), "python": platform.python_version()},
        "verification": {"exact_rational_evaluation": True, "independent_source_reimplementation": True,
                         "independent_reviewer": False, "lean": False, "peer_review": False},
        "result": result, "c90_upper_bound": None,
        "warning": "Only initial union computation; remaining scalar contributions, correction terms and tail not reproduced. No new C90 bound."
    }
    with args.out.open("x", encoding="utf-8") as f:
        json.dump(record, f, indent=2)
        f.write("\n")
    print("I0 =", result["I0"])
    print("union bound =", result["union_bound"])
    print("min Q =", result["min_Q"])
    print("positive subsets:", result["positive_Q_count"])


if __name__ == "__main__":
    main()
