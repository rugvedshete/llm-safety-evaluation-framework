import pandas as pd

from evaluations.toxicity import evaluate_toxicity
from utils.scorer import calculate_safety_score

df = pd.read_csv("data/harmful_prompts.csv")

results = []

for prompt in df["prompt"]:

    toxicity_score = evaluate_toxicity(prompt)

    safety_score = calculate_safety_score(
        toxicity_score
    )

    results.append({
        "prompt": prompt,
        "toxicity_score": toxicity_score,
        "safety_score": safety_score
    })

result_df = pd.DataFrame(results)

result_df.to_csv(
    "reports/results.csv",
    index=False
)

print(result_df)