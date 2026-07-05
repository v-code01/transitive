"""Derive the transitive-ordering picture for each model: accuracy by chain length k and queried
rank (tallest, second, shortest), each against the 1/k chance line; the gap between the extremum
ranks (findable by a surface heuristic) and the interior second rank (needs the full chain); and
how accuracy falls as the chain grows. Writes bench_results/frontier.md and curve.json. Pure
derivation from results/*.jsonl; no model calls.
"""
from __future__ import annotations

import json
import os
import sys
from typing import TypedDict

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from tr import chance  # noqa: E402

MODELS = [("1.5B", "results/tr_15b.jsonl"), ("0.5B", "results/tr_05b.jsonl")]
RANKS = ["tallest", "second", "shortest"]


class Row(TypedDict):
    model: str
    k: int
    rank: int
    rank_name: str
    idx: int
    order: list[str]
    options: list[str]
    gold: str
    pred: str | None
    correct: bool


def load(path: str) -> list[Row]:
    return [json.loads(x) for x in open(path) if x.strip()]


def acc(rows: list[Row], k: int, rname: str) -> float:
    sub = [r for r in rows if r["k"] == k and r["rank_name"] == rname]
    return sum(1 for r in sub if r["correct"]) / len(sub) if sub else 0.0


def analyze_model(label: str, rows: list[Row]) -> dict[str, object]:
    ks = sorted({r["k"] for r in rows})
    grid = {rname: {str(k): acc(rows, k, rname) for k in ks} for rname in RANKS}
    # extremum (mean of tallest+shortest) vs interior (second), at the smallest k
    kmin = ks[0]
    extremum = (acc(rows, kmin, "tallest") + acc(rows, kmin, "shortest")) / 2
    interior = acc(rows, kmin, "second")
    return {"label": label, "ks": ks, "grid": grid,
            "chance": {str(k): chance(k) for k in ks},
            "extremum_kmin": extremum, "interior_kmin": interior,
            "extremum_minus_interior": extremum - interior}


def render(r: dict[str, object]) -> list[str]:
    grid = r["grid"]
    ch = r["chance"]
    ks = r["ks"]
    assert isinstance(grid, dict) and isinstance(ch, dict) and isinstance(ks, list)
    lines = [f"## {r['label']}", "",
             "  rank        " + "".join(f"k={k:<6}" for k in ks)]
    for rname in RANKS:
        cell = grid[rname]
        lines.append(f"  {rname:<10}  " + "".join(f"{cell[str(k)]:.2f}    " for k in ks))
    lines.append("  chance      " + "".join(f"{ch[str(k)]:.2f}    " for k in ks))
    lines += ["",
              f"- at k={ks[0]}: extremum ranks {r['extremum_kmin']:.3f} vs interior (second) "
              f"{r['interior_kmin']:.3f} (gap {r['extremum_minus_interior']:+.3f})", ""]
    return lines


def main() -> int:
    results = []
    for label, path in MODELS:
        if not os.path.exists(path):
            print(f"MISSING {path}", file=sys.stderr)
            return 1
        results.append(analyze_model(label, load(path)))
    os.makedirs("bench_results", exist_ok=True)
    with open("bench_results/curve.json", "w") as f:
        json.dump(results, f, indent=2)
    lines = ["# transitive: ordering people from a chain of comparisons", "",
             "Given k-1 shuffled 'A is taller than B' facts fixing a strict order of k people,",
             "the model is asked (multiple choice) who holds a rank. Extremum ranks (tallest,",
             "shortest) can be found by a surface heuristic; the interior second rank needs the",
             "full chain. Accuracy by chain length and rank, against the 1/k chance line.", ""]
    for r in results:
        lines += render(r)
    with open("bench_results/frontier.md", "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
