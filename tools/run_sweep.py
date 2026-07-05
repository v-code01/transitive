"""Sweep transitive-ordering accuracy over chain length k and queried rank (tallest, second,
shortest) for one model. Items are generated deterministically per (k, rank, idx); the facts are
shuffled and options alphabetical so nothing but the transitive order determines the answer.
Multiple choice (not yes/no), so the answer is not confounded by a yes/no response bias. Exact
letter oracle. Each row records the order and rank so the gold is re-derivable. Writes
results/<model>.jsonl.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from tr import correct, gen_item, parse_letter  # noqa: E402

_SYS = "Answer with only the letter of the correct person."
RANKS = {"tallest": 0, "second": 1, "shortest": -1}


def ask(url: str, model: str, prompt: str) -> str | None:
    payload = json.dumps({"model": model,
                          "messages": [{"role": "system", "content": _SYS},
                                       {"role": "user", "content": prompt}],
                          "temperature": 0.0, "max_tokens": 6, "seed": 1}).encode()
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            j = json.loads(r.read())
        return parse_letter(str(j["choices"][0]["message"]["content"]))
    except Exception:  # noqa: BLE001
        return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", default="8081")
    ap.add_argument("--model", default="qwen-tr")
    ap.add_argument("--n", type=int, default=40)
    ap.add_argument("--ks", default="4,5,6,7")
    ap.add_argument("--seed", type=int, default=20260705)
    ap.add_argument("--concurrency", type=int, default=6)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    url = f"http://127.0.0.1:{args.port}/v1/chat/completions"
    ks = [int(x) for x in args.ks.split(",")]
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    jobs = []
    for k in ks:
        for rname, r in RANKS.items():
            rank = k - 1 if r == -1 else r
            for i in range(args.n):
                jobs.append((k, rank, rname, i))

    def run(job: tuple[int, int, str, int]) -> dict[str, object]:
        k, rank, rname, i = job
        it = gen_item(k, rank, i, args.seed)
        pred = ask(url, args.model, it.prompt)
        return {"model": args.model, "k": k, "rank": rank, "rank_name": rname, "idx": i,
                "order": it.order, "options": it.options, "gold": it.gold,
                "pred": pred, "correct": correct(pred, it.gold)}

    with ThreadPoolExecutor(max_workers=args.concurrency) as pool, \
            open(args.out, "w", buffering=1) as f:
        for c, row in enumerate(pool.map(run, jobs)):
            f.write(json.dumps(row) + "\n")
            if (c + 1) % 100 == 0:
                print(f"  {args.model} {c + 1}/{len(jobs)}", flush=True)
    print(f"# SWEEP_DONE {args.model}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
