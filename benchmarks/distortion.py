"""Exact single-stage comparison benchmark; not a C90 bound."""
import argparse
import hashlib
import json
import platform
import resource
import subprocess
import time
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path

from literature.ledger import write_json

def rational(x):
    if not isinstance(x, (int, str)) or isinstance(x, bool):
        raise ValueError("use an integer or rational string, never a float")
    return Fraction(x)

def evaluate(config):
    q = config["q"]
    counts = config["covered_counts"]
    if type(q) is not int or q <= 0 or not counts or any(type(k) is not int or not 0 <= k <= q for k in counts):
        raise ValueError("invalid fiber counts")
    alpha = [Fraction(k, q) for k in counts]
    n = len(alpha)
    mean = sum(alpha) / n
    second = sum(a*a for a in alpha) / n
    future = rational(config["illustrative_future_penalty"])
    if future < 0:
        raise ValueError("future penalty must be nonnegative")
    ds = sorted({rational(x) for x in config["deltas"]})
    if not ds or any(not 0 < d <= Fraction(1,2) for d in ds):
        raise ValueError("deltas must lie in (0, 1/2]")
    rows = []
    for d in ds:
        c = 1/(1-d)
        actual = sum(max(Fraction(0), a-d)*c for a in alpha) / n
        first = mean
        moment = second * c/(4*d)
        # Pointwise: (a-d)_+ <= a^2/(4*d), and g_d(a) <= a for a in [0,1].
        if actual > min(first, moment):
            raise ArithmeticError("component inequality violated")
        rows.append({"delta": str(d), "density_multiplier_cap": str(c),
                     "hinge_expectation": str(actual), "first_moment_bound": str(first),
                     "second_moment_bound": str(moment),
                     "moment_slack": str(moment-actual),
                     "toy_objective_exact": str(actual+c*future),
                     "toy_objective_moment": str(min(first,moment)+c*future)})
    def optimum(key):
        return min(rows, key=lambda row: (Fraction(row[key]), Fraction(row["delta"])))
    return {"mean": str(mean), "second_moment": str(second), "rows": rows,
            "grid_optimum_exact": optimum("toy_objective_exact"),
            "grid_optimum_moment": optimum("toy_objective_moment")}

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    if args.out.exists():
        raise FileExistsError(f"refusing to overwrite run: {args.out}")
    raw = args.config.read_bytes()
    config = json.loads(raw)
    start = datetime.now(timezone.utc).isoformat()
    t = time.perf_counter()
    cpu = time.process_time()
    result = evaluate(config)
    wall = time.perf_counter() - t
    cpu = time.process_time() - cpu
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    try:
        commit = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
        dirty = bool(subprocess.check_output(["git", "status", "--porcelain"], text=True).strip())
    except (OSError, subprocess.CalledProcessError):
        commit, dirty = None, None
    write_json(args.out, {
        "schema_version": 1, "experiment_id": "single-stage-distortion-v1",
        "started_at": start, "status": "completed", "scope": "component_only",
        "verification": {"exact_rational_evaluation": True, "independent_replay": False,
                         "lean": False, "peer_review": False},
        "config_sha256": hashlib.sha256(raw).hexdigest(),
        "implementation_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "config": config, "code_commit": commit, "working_tree_dirty": dirty,
        "resources": {"cpu_seconds": cpu, "wall_seconds": wall,
                      "peak_rss_bytes_process": rss if platform.system()=="Darwin" else rss*1024,
                      "python": platform.python_version(), "platform": platform.platform()},
        "result": result, "c90_upper_bound": None,
        "warning": "Toy single-stage comparison only; no global covering theorem or new C90 bound."
    })
    print("Recorded exact single-stage benchmark (no C90 claim).")

if __name__ == "__main__":
    main()
