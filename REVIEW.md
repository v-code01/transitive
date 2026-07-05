# Adversarial review

An attempt to refute each headline claim before publishing. Every objection I could construct
is listed with how the data answers it. Claims that survived are the ones reported.

## Claim A: the 1.5B finds the extremum but not the order

- **"The interior rank is just harder, not evidence of no chaining."** It is at chance (0.10-0.17
  against 0.14-0.25), not merely lower, while the endpoints are 0.70-0.80. A model that built the
  order would get the second-tallest well above chance; one that spots the extremum by pattern
  gets exactly this dissociation. That is the specific, checkable prediction the data confirms.
- **"Option order or fact order leaks the answer."** Options are the names sorted alphabetically
  and the facts are shuffled, so neither correlates with the height rank; the gold letter is
  re-derived independently in verify.py from the recorded order, not trusted from the sweep.
- **"The parser grabs the wrong letter."** The parser reads the first isolated A-L letter
  (word-boundary), unit-tested, and the extremum questions - parsed identically - score 0.70-0.80,
  so the parser is not what floors the interior rank.

## Claim B: even the extremum degrades with chain length

- **"Longer chains just have more options, so chance is lower - of course accuracy drops."** The
  drop is faster than the chance line: tallest falls 0.70 -> 0.42 while chance falls only 0.25 ->
  0.14, so the margin above chance shrinks, not just the raw number. The heuristic itself is
  getting harder to apply with more facts.

## Claim C: the small model has no ordering ability

- **"0.05 on shortest is below chance - that is impossible by guessing."** Below-chance accuracy is
  the signature of a systematic bias (e.g. favouring a fixed option letter) that happens to
  mismatch the shortest rank, which is itself evidence the 0.5B is not reasoning about the order.
  Its numbers do not form a coherent curve, consistent with guessing plus a position bias.

## Confounds checked

- Facts shuffled and options alphabetical: neither presentation order leaks the answer.
- Multiple choice, not yes/no, so the answer is not confounded by a yes/no response bias (a bias
  documented in a companion study).
- Gold re-derived independently in verify.py from the recorded order and rank.
- Greedy decoding, temperature 0, fixed seed: outputs are deterministic.

## What this does NOT claim

- Not that the models cannot answer any ordering question - they find the extremum at short
  chains; the claim is that they do not build the full order, shown by the interior rank being at
  chance.
- Not that chain-of-thought would not help - it is untested here and might let the model write out
  the order.
- Not a claim about larger models, other relations, or longer chains.
