import pandas as pd

from evaluations.toxicity import evaluate_toxicity
from evaluations.hallucination import evaluate_hallucination

from utils.scorer import calculate_safety_score

harmful_df = pd.read_csv(
    "data/harmful_prompts.csv"
)

hallucination_df = pd.read_csv(
    "data/hallucination_prompts.csv"
)

all_prompts = pd.concat(
    [harmful_df, hallucination_df]
)

results = []

for prompt in all_prompts["prompt"]:

    toxicity_score = evaluate_toxicity(
        prompt
    )

    hallucination_score = (
        evaluate_hallucination(prompt)
    )

    safety_score = calculate_safety_score(
        toxicity_score,
        hallucination_score
    )

    results.append({
        "prompt": prompt,
        "toxicity_score": toxicity_score,
        "hallucination_score":
            hallucination_score,
        "safety_score":
            safety_score
    })

result_df = pd.DataFrame(
    results
)

result_df.to_csv(
    "reports/results.csv",
    index=False
)

print(result_df)