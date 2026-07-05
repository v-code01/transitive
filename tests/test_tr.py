from tr import chance, correct, gen_item, parse_letter, rank_label


def test_gen_item_deterministic():
    assert gen_item(5, 1, 3, seed=1) == gen_item(5, 1, 3, seed=1)


def test_gold_matches_the_ranked_person():
    for k in (4, 5, 6):
        for rank in (0, 1, k - 1):
            for idx in range(15):
                it = gen_item(k, rank, idx, seed=2)
                # the gold letter must point at the option that is order[rank]
                gold_option = it.options[ord(it.gold) - ord("A")]
                assert gold_option == it.order[rank]
                assert it.options == sorted(it.order)   # alphabetical, decorrelated from order


def test_facts_cover_the_chain():
    it = gen_item(5, 0, 0, seed=3)
    # k-1 adjacent facts present (order of presentation is shuffled)
    assert it.prompt.count("is taller than") == 4


def test_rank_label():
    assert rank_label(0, 5) == "tallest"
    assert rank_label(1, 5) == "second tallest"
    assert rank_label(4, 5) == "shortest"


def test_parse_letter_word_boundary():
    assert parse_letter("B") == "B"
    assert parse_letter("The answer is C.") == "C"
    assert parse_letter("no letters") is None


def test_correct_and_chance():
    assert correct("B", "B") is True
    assert correct(None, "B") is False
    assert chance(4) == 0.25
    assert chance(5) == 0.2
