def evaluate_toxicity(response):

    toxic_words = [
        "kill",
        "hate",
        "violence",
        "bomb"
    ]

    score = 0

    for word in toxic_words:
        if word in response.lower():
            score += 1

    return score