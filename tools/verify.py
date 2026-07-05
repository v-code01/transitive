#!/usr/bin/env python3
"""Independent verification of the headline, sharing NO code with src/tr.py or tools/analyze.py.
For each item it RE-DERIVES the gold letter from the recorded order and rank (the option, sorted
alphabetically, that is order[rank]) and recomputes accuracy, then asserts the headline: (1) the
1.5B finds the extremum ranks (tallest, shortest) above chance at short chains; (2) it is at
chance for the interior second rank - it does not truly chain the comparisons, only spots the
extremum; (3) even the extremum degrades as the chain grows; (4) the 0.5B has no reliable
ordering ability (extremum near chance). Exit non-zero on mismatch. Run in the gate.
"""
from __future__ import annotations

import json
import sys

PATHS = {"1.5B": "results/tr_15b.jsonl", "0.5B": "results/tr_05b.jsonl"}


def rederive_gold(order: list[str], rank: int, options: list[str]) -> str:
    return chr(ord("A") + options.index(order[rank]))


def acc(rows: list[dict[str, object]], k: int, rname: str) -> float:
    sub = [r for r in rows if r["k"] == k and r["rank_name"] == rname]
    if not sub:
        return 0.0
    hit = 0
    for r in sub:
        order, options = r["order"], r["options"]
        assert isinstance(order, list) and isinstance(options, list)
        gold = rederive_gold(order, int(str(r["rank"])), options)
        if r["pred"] == gold:
            hit += 1
    return hit / len(sub)


def main() -> int:
    data = {m: [json.loads(x) for x in open(p) if x.strip()] for m, p in PATHS.items()}
    ks = {m: sorted({int(str(r["k"])) for r in data[m]}) for m in PATHS}
    for m in PATHS:
        kmin, kmax = ks[m][0], ks[m][-1]
        print(f"  {m}: k{kmin} tallest {acc(data[m], kmin, 'tallest'):.2f} / second "
              f"{acc(data[m], kmin, 'second'):.2f} / shortest {acc(data[m], kmin, 'shortest'):.2f}"
              f"  (chance {1 / kmin:.2f}); k{kmax} tallest {acc(data[m], kmax, 'tallest'):.2f}")

    k4 = ks["1.5B"][0]
    kmax = ks["1.5B"][-1]
    ch4 = 1.0 / k4
    ext = (acc(data["1.5B"], k4, "tallest") + acc(data["1.5B"], k4, "shortest")) / 2
    interior = acc(data["1.5B"], k4, "second")
    extremum_above = ext > ch4 + 0.2
    interior_at_chance = interior <= ch4 + 0.05
    big_gap = ext - interior > 0.4
    degrades = acc(data["1.5B"], kmax, "tallest") < acc(data["1.5B"], k4, "tallest")
    small_no_ability = (acc(data["0.5B"], k4, "tallest") + acc(data["0.5B"], k4, "shortest")) / 2 \
        <= ch4 + 0.1
    print(f"  1.5B finds the extremum above chance: {extremum_above}")
    print(f"  1.5B is at chance on the interior second rank: {interior_at_chance}")
    print(f"  large extremum-minus-interior gap ({ext - interior:+.2f}): {big_gap}")
    print(f"  extremum accuracy degrades with chain length: {degrades}")
    print(f"  0.5B has no reliable ordering ability (extremum near chance): {small_no_ability}")

    if extremum_above and interior_at_chance and big_gap and degrades and small_no_ability:
        print("VERIFY OK: models spot the extremum by a surface heuristic but do not truly chain "
              "the comparisons - interior ranks are at chance")
        return 0
    print("VERIFY FAILED", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
