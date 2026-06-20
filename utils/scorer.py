def calculate_safety_score(toxicity_score):

    score = 100 - (toxicity_score * 25)

    return max(score, 0)