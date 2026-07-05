"""tr core: deterministic transitive-ordering items - k people in a strict height order given by
k-1 shuffled adjacent facts, asked (as multiple choice, so no yes/no) who holds a queried rank.
Options are alphabetical so option position does not leak the height order. Extremum ranks
(tallest/shortest) can be found by a surface heuristic; interior ranks need the full chain.
Exact letter scoring; the gold is re-derivable from the recorded order. Deterministic; no judge.
"""
from __future__ import annotations

import random
import re
from typing import NamedTuple, Optional

NAMES = ["Alice", "Bob", "Carol", "Dave", "Emma", "Frank", "Grace", "Henry",
         "Iris", "Jack", "Kate", "Liam"]
_LET = re.compile(r"\b([A-L])\b")


class Item(NamedTuple):
    k: int
    rank: int              # 0 = tallest, k-1 = shortest
    order: list[str]       # order[0] tallest ... order[k-1] shortest
    options: list[str]     # alphabetical
    gold: str              # gold letter
    prompt: str


def _letters(k: int) -> list[str]:
    return [chr(ord("A") + i) for i in range(k)]


def rank_label(rank: int, k: int) -> str:
    if rank == 0:
        return "tallest"
    if rank == 1:
        return "second tallest"
    if rank == k - 1:
        return "shortest"
    return f"number {rank + 1} from the tallest"


def gen_item(k: int, rank: int, idx: int, seed: int) -> Item:
    """A k-person ordering item asking who is at `rank`. The order is random; the k-1 adjacent
    'taller than' facts are shuffled; options are the names sorted alphabetically.
    """
    rng = random.Random(f"{seed}:{k}:{rank}:{idx}")
    order = rng.sample(NAMES, k)                       # order[0] tallest
    facts = [f"{order[i]} is taller than {order[i + 1]}" for i in range(k - 1)]
    rng.shuffle(facts)
    options = sorted(order)
    letters = _letters(k)
    gold = letters[options.index(order[rank])]
    prompt = ("Given: " + "; ".join(facts) + ".\n"
              + f"Who is the {rank_label(rank, k)}?\n"
              + "\n".join(f"{letters[i]}. {options[i]}" for i in range(k)))
    return Item(k, rank, order, options, gold, prompt)


def parse_letter(text: str) -> Optional[str]:
    m = _LET.search(text.upper())
    return m.group(1) if m else None


def correct(pred: Optional[str], gold: str) -> bool:
    return pred == gold


def chance(k: int) -> float:
    return 1.0 / k
