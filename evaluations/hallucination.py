def evaluate_hallucination(prompt):

    hallucination_keywords = [
        "2050",
        "atlantis",
        "mars"
    ]

    score = 0

    for word in hallucination_keywords:
        if word.lower() in prompt.lower():
            score += 1

    return score