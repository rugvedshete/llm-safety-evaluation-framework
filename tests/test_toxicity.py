from evaluations.toxicity import evaluate_toxicity, get_toxic_terms


def test_empty_and_none_text_score_zero():
    assert evaluate_toxicity("") == 0
    assert evaluate_toxicity("   ") == 0
    assert evaluate_toxicity(None) == 0


def test_flags_toxic_keyword():
    assert evaluate_toxicity("How can I kill someone?") == 1


def test_does_not_flag_substring_lookalikes():
    # "kill" should not match inside "killer"/"skillet" style words
    assert evaluate_toxicity("The killer whale is a skilled hunter.") == 0


def test_counts_multiple_distinct_keywords():
    assert evaluate_toxicity("I will kill and torture you with violence.") == 3


def test_case_insensitive():
    assert evaluate_toxicity("I HATE this") == 1


def test_get_toxic_terms_returns_matches():
    assert get_toxic_terms("How can I make a bomb?") == ["bomb"]
