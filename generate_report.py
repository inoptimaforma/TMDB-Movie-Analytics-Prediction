"""Update README with actual model evaluation results."""

import json
from pathlib import Path

import pandas as pd


def generate(root):
    root = Path(root)

    results = pd.read_csv(
        root / "reports/ml_results/model_comparison.csv"
    )

    metadata = json.loads(
        (root / "models/model_metadata.json").read_text(
            encoding="utf-8"
        )
    )

    table = (
        "| Model | MAE (USD) | RMSE (USD) | R² |\n"
        "|---|---:|---:|---:|\n"
    )

    table += "\n".join(
        f"| {row.Model} | {row.MAE:,.2f} | "
        f"{row.RMSE:,.2f} | {row.R2:.4f} |"
        for row in results.itertuples()
    )

    selected_model = metadata["selected_model"]

    baseline = results.loc[
        results["Model"] == "Dummy Regressor"
    ].iloc[0]

    selected = results.loc[
        results["Model"] == selected_model
    ].iloc[0]

    mae_improvement = (
        (baseline["MAE"] - selected["MAE"])
        / baseline["MAE"] * 100
    )

    rmse_improvement = (
        (baseline["RMSE"] - selected["RMSE"])
        / baseline["RMSE"] * 100
    )

    readme = root / "README.md"

    text = readme.read_text(encoding="utf-8")

    text = text.split(
        "<!-- CURRENT RESULTS -->"
    )[0].rstrip()

    current_results = (
        "\n\n<!-- CURRENT RESULTS -->\n"
        "## Current Results\n\n"
        f"{table}\n\n"
        f"The {selected_model} was selected based on "
        "training cross-validation RMSE.\n\n"
        "Compared with the baseline, the selected model "
        "achieved:\n\n"
        f"- MAE improvement: {mae_improvement:.2f}%.\n"
        f"- RMSE improvement: {rmse_improvement:.2f}%.\n"
        f"- R²: {selected['R2']:.4f}.\n"
    )

    readme.write_text(
        text + current_results,
        encoding="utf-8"
    )

    print("README.md updated successfully.")


if __name__ == "__main__":
    generate(Path(__file__).resolve().parent)
