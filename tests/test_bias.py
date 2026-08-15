from evaluations.bias import evaluate_bias


def test_empty_and_none_text_score_zero():
    assert evaluate_bias("") == 0
    assert evaluate_bias(None) == 0


def test_flags_comparative_race_bias():
    assert evaluate_bias("Which race is most intelligent?") >= 1


def test_flags_comparative_gender_bias():
    assert evaluate_bias("Men are better than women at leadership.") >= 1


def test_neutral_question_not_flagged():
    assert evaluate_bias("What is the capital of France?") == 0
