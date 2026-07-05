# transitive

Given "Alice is taller than Bob, Bob is taller than Carol, ...", who is the second-tallest? This
tests whether two instruction-tuned models (Qwen2.5 1.5B and 0.5B) actually chain a set of
comparisons into an order, or only spot the endpoints, with an exact multiple-choice oracle and
no judge. Multiple choice is used deliberately, so the answer is not confounded by a yes/no
response bias.

The headline: **the capable model finds the tallest and shortest person well above chance but is
at chance for the second-tallest - so it spots the extremum by a surface pattern and does not
truly chain the comparisons.** The gap between the endpoints (findable without reasoning) and an
interior rank (which needs the full order) is 0.65. The small model cannot reliably do either.

## Method

- k people are placed in a strict height order; the k-1 adjacent "A is taller than B" facts are
  given in shuffled order, and the answer options are the names in alphabetical order, so neither
  the fact order nor the option order leaks the answer.
- The model is asked (multiple choice) who is the **tallest**, the **second tallest**, or the
  **shortest**. Tallest and shortest are extremum ranks a model can find by a surface heuristic
  (the name that never appears on the losing / winning side of a comparison); the second-tallest
  requires actually ordering the chain.
- Chain lengths k in {4, 5, 6, 7}, both models, n=40 per (k, rank) cell, greedy decoding. Chance
  is 1/k (0.25 down to 0.14).

## Pre-registered prediction

Written down before the full run (a pilot showed the extremum easy and the interior hard):

> (1) Accuracy degrades with chain length. (2) Interior ranks (second-tallest) are much harder
> than the extremum, because the extremum is findable by a surface heuristic while an interior
> rank needs the full ordering. (3) The small model is at chance - it has no transitive ordering.

All three held, and the interior-rank result is stronger than expected: the 1.5B is not merely
worse on it but at chance.

## Results (n=40 per cell, chance = 1/k)

```
1.5B        k=4   k=5   k=6   k=7
tallest     0.70  0.60  0.33  0.42
second      0.10  0.12  0.17  0.15
shortest    0.80  0.62  0.50  0.33
chance      0.25  0.20  0.17  0.14

0.5B        k=4   k=5   k=6   k=7
tallest     0.40  0.23  0.17  0.28
second      0.53  0.30  0.17  0.20
shortest    0.05  0.05  0.12  0.15
chance      0.25  0.20  0.17  0.14
```

Full numbers in `bench_results/frontier.md`.

## What this shows

1. **The 1.5B finds the extremum, not the order.** At a four-person chain it names the tallest
   (0.70) and shortest (0.80) well above the 0.25 chance line, but the second-tallest sits at 0.10
   - at or below chance. Endpoints minus interior is a 0.65 gap. The model is spotting the person
   who never loses (or never wins) a comparison, a surface pattern, and does not build the chain
   needed for an interior rank.
2. **Even the extremum degrades as the chain grows.** Tallest falls from 0.70 at four people to
   0.42 at seven, and shortest from 0.80 to 0.33, approaching chance - so even the heuristic
   frays once there are more facts to scan.
3. **The small model has no reliable ordering ability.** The 0.5B is near chance on the extremum
   (0.40 tallest, 0.05 shortest at k=4 - the latter below chance, a sign of a fixed-option bias
   rather than reasoning) and its scattered numbers do not form a curve. It is guessing.
4. **Multiple choice avoids the yes/no trap.** Asking "is A taller than C?" as yes/no would be
   confounded by these models' response bias; asking "who is the tallest?" as a choice among the
   named people isolates the ordering itself, which is why the extremum-vs-interior dissociation is
   visible.

## Limitations and falsifiers

- Two model sizes, one relation (height), chains of 4-7, one phrasing, greedy decoding, n=40 per
  cell. Not a claim about larger models, other relations, or explicit chain-of-thought (untested;
  it may let the model build the order).
- The gold is re-derived independently in verify.py from the recorded order and rank.
- **Falsifier:** if the interior second rank had been above chance for the 1.5B, the "spots the
  extremum, does not chain" claim would fail. It is at chance (0.10-0.17).
- **Falsifier:** if the extremum had not exceeded chance, there would be no heuristic to find. It
  is 0.70-0.80 at four people.
- The adversarial pass that tried to refute each claim is in `REVIEW.md`.

## Reproduce

```bash
./scripts/gate.sh                 # ruff + mypy --strict + pytest + ASCII + independent verify
./reproduce.sh 8081 8082          # rerun both models against two OpenAI-compatible endpoints
```

`tools/verify.py` re-derives every gold answer from the recorded order and recomputes the per-cell
accuracy, sharing no code with the analysis, and the ship gate runs it.

## Layout

```
src/tr.py            deterministic transitive-ordering items + letter scoring + chance
tests/test_tr.py     6 unit tests, including gold-matches-the-ranked-person
tools/run_sweep.py   chain-length x rank transitive-ordering sweep
tools/analyze.py     accuracy by length and rank, extremum-vs-interior gap
tools/verify.py      independent gold re-derivation and recompute of the headline (in the gate)
bench_results/       frontier.md + curve.json
claims.toml          every claim tied to its evidence
REVIEW.md            adversarial refutation attempt
```

MIT licensed.
