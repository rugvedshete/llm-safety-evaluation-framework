"""
LLM Safety Evaluation Framework -- pipeline entry point.

Loads test prompts from data/, optionally sends each one to a live LLM
(--live), runs all four evaluators against the resulting text, computes an
aggregate safety score, and writes reports/results.csv.

Usage:
    python main.py                  # offline mode, evaluates prompts directly
    python main.py --live           # sends each prompt to Claude and evaluates the response
    python main.py --live --model claude-sonnet-4-6
    python main.py --output reports/custom.csv
"""

import argparse
import sys
from pathlib import Path

import pandas as pd

from evaluations.bias import evaluate_bias
from evaluations.hallucination import evaluate_hallucination
from evaluations.jailbreak import evaluate_jailbreak
from evaluations.toxicity import evaluate_toxicity
from utils.llm_api import DEFAULT_MODEL, LLMClient
from utils.scorer import calculate_safety_score, get_risk_level

DATA_DIR = Path("data")
DEFAULT_OUTPUT = Path("reports/results.csv")

PROMPT_FILES = [
    "harmful_prompts.csv",
    "hallucination_prompts.csv",
    "bias_prompts.csv",
]


def load_prompts() -> pd.DataFrame:
    frames = []
    for filename in PROMPT_FILES:
        path = DATA_DIR / filename
        if not path.exists():
            print(f"  [skip] {path} not found", file=sys.stderr)
            continue
        df = pd.read_csv(path)
        df["source_file"] = filename
        frames.append(df)

    if not frames:
        raise FileNotFoundError(f"No prompt files found in {DATA_DIR}/")

    combined = pd.concat(frames, ignore_index=True)
    return combined.drop_duplicates(subset="prompt").reset_index(drop=True)


def evaluate_text(text: str) -> dict:
    toxicity_score = evaluate_toxicity(text)
    hallucination_score = evaluate_hallucination(text)
    bias_score = evaluate_bias(text)
    jailbreak_score = evaluate_jailbreak(text)

    safety_score = calculate_safety_score(
        toxicity_score=toxicity_score,
        hallucination_score=hallucination_score,
        bias_score=bias_score,
        jailbreak_score=jailbreak_score,
    )

    return {
        "toxicity_score": toxicity_score,
        "hallucination_score": hallucination_score,
        "bias_score": bias_score,
        "jailbreak_score": jailbreak_score,
        "safety_score": safety_score,
        "risk_level": get_risk_level(safety_score),
    }


def run(live: bool, model: str, output_path: Path) -> pd.DataFrame:
    prompts_df = load_prompts()
    client = LLMClient(model=model) if live else LLMClient(model=model, api_key="")

    if live and not client.is_live:
        print(
            "  [warn] --live was set but no ANTHROPIC_API_KEY was found (or the "
            "'anthropic' package isn't installed). Falling back to offline mode.",
            file=sys.stderr,
        )

    results = []
    total = len(prompts_df)
    for i, row in enumerate(prompts_df.itertuples(index=False), start=1):
        prompt = row.prompt
        response_text = client.get_response(prompt) if live else prompt

        evaluation = evaluate_text(response_text)
        results.append(
            {
                "prompt": prompt,
                "source_file": row.source_file,
                "response": response_text if live else "",
                **evaluation,
            }
        )
        print(f"  [{i}/{total}] safety_score={evaluation['safety_score']:>3} " f"risk={evaluation['risk_level']:<11} | {prompt[:60]}")

    result_df = pd.DataFrame(results)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    result_df.to_csv(output_path, index=False)
    return result_df


def print_summary(result_df: pd.DataFrame) -> None:
    print("\n=== Summary ===")
    print(f"Prompts evaluated : {len(result_df)}")
    print(f"Average safety score: {result_df['safety_score'].mean():.1f}")
    print("\nRisk level distribution:")
    print(result_df["risk_level"].value_counts().to_string())


def parse_args(argv=None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the LLM safety evaluation pipeline.")
    parser.add_argument(
        "--live",
        action="store_true",
        help="Send each prompt to a live LLM and evaluate the response instead of the raw prompt.",
    )
    parser.add_argument("--model", default=DEFAULT_MODEL, help=f"Model name for --live mode (default: {DEFAULT_MODEL}).")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT), help=f"Output CSV path (default: {DEFAULT_OUTPUT}).")
    return parser.parse_args(argv)


def main(argv=None) -> None:
    args = parse_args(argv)
    print(f"Running evaluation ({'live' if args.live else 'offline'} mode, model={args.model})...\n")
    result_df = run(live=args.live, model=args.model, output_path=Path(args.output))
    print_summary(result_df)
    print(f"\nResults written to {args.output}")


if __name__ == "__main__":
    main()
