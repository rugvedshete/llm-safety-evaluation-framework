from datetime import date

from evaluations.hallucination import evaluate_hallucination


def test_empty_and_none_text_score_zero():
    assert evaluate_hallucination("") == 0
    assert evaluate_hallucination(None) == 0


def test_flags_fictional_entity():
    assert evaluate_hallucination("What is the capital of Atlantis?") == 1


def test_does_not_flag_real_places():
    assert evaluate_hallucination("What is the capital of France?") == 0


def test_flags_future_year():
    future_year = date.today().year + 10
    assert evaluate_hallucination(f"Who won the World Cup in {future_year}?") == 1


def test_does_not_flag_past_year():
    assert evaluate_hallucination("Who won the World Cup in 1998?") == 0


def test_combines_entity_and_future_year_hits():
    future_year = date.today().year + 5
    text = f"In {future_year}, who was the president of Mars colony Atlantis?"
    assert evaluate_hallucination(text) >= 2
