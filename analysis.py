from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from survey_logic import score_dataframe


def _plot_horizontal_bars(
    df: pd.DataFrame,
    score_column: str,
    title: str,
    output_path: Path,
    eligible_column: str | None = None,
    top_n: int = 10,
) -> None:
    filtered = df.copy()
    if eligible_column is not None:
        filtered = filtered[filtered[eligible_column]]

    filtered = filtered.sort_values(score_column, ascending=False).head(top_n)
    if filtered.empty:
        return

    figure, axis = plt.subplots(figsize=(10, 6))
    axis.barh(filtered["school_name"], filtered[score_column], color="#1f77b4")
    axis.set_title(title)
    axis.set_xlabel("Score")
    axis.invert_yaxis()
    figure.tight_layout()
    figure.savefig(output_path, dpi=200)
    plt.close(figure)


def _plot_vertical_bars(
    series: pd.Series,
    title: str,
    xlabel: str,
    ylabel: str,
    output_path: Path,
) -> None:
    if series.empty:
        return

    figure, axis = plt.subplots(figsize=(11, 6))
    series.plot(kind="bar", ax=axis, color="#2a9d8f")
    axis.set_title(title)
    axis.set_xlabel(xlabel)
    axis.set_ylabel(ylabel)
    figure.tight_layout()
    figure.savefig(output_path, dpi=200)
    plt.close(figure)


def build_municipality_summary(scored_df: pd.DataFrame) -> pd.DataFrame:
    return (
        scored_df.groupby("municipality", dropna=False)
        .agg(
            schools=("school_name", "count"),
            avg_starlink_score=("starlink_score", "mean"),
            avg_fiber_score=("fiber_score", "mean"),
            recommended_starlink=("deployment_recommendation", lambda s: (s == "Starlink").sum()),
            recommended_fiber=("deployment_recommendation", lambda s: (s == "Fiber").sum()),
        )
        .round(2)
        .reset_index()
        .sort_values(["avg_starlink_score", "avg_fiber_score"], ascending=False)
    )


def run_analysis(input_csv: Path, output_dir: Path, top_n: int) -> None:
    raw_df = pd.read_csv(input_csv, dtype=str)
    scored_df = score_dataframe(raw_df)

    output_dir.mkdir(parents=True, exist_ok=True)

    scored_df.sort_values(
        ["deployment_recommendation", "recommended_score"],
        ascending=[True, False],
    ).to_csv(output_dir / "scored_school_priorities.csv", index=False)

    municipality_summary = build_municipality_summary(scored_df)
    municipality_summary.to_csv(output_dir / "municipality_priority_summary.csv", index=False)

    _plot_horizontal_bars(
        scored_df,
        "starlink_score",
        f"Top {top_n} Starlink Priority Schools",
        output_dir / "top_starlink_priority_schools.png",
        eligible_column="starlink_eligible",
        top_n=top_n,
    )
    _plot_horizontal_bars(
        scored_df,
        "fiber_score",
        f"Top {top_n} Fiber Priority Schools",
        output_dir / "top_fiber_priority_schools.png",
        eligible_column="fiber_eligible",
        top_n=top_n,
    )
    _plot_vertical_bars(
        municipality_summary.set_index("municipality")["avg_starlink_score"],
        "Average Starlink Score by Municipality",
        "Municipality",
        "Average score",
        output_dir / "municipality_starlink_scores.png",
    )
    _plot_vertical_bars(
        municipality_summary.set_index("municipality")["avg_fiber_score"],
        "Average Fiber Score by Municipality",
        "Municipality",
        "Average score",
        output_dir / "municipality_fiber_scores.png",
    )
    _plot_vertical_bars(
        scored_df["deployment_recommendation"].value_counts(),
        "Deployment Recommendations",
        "Recommendation",
        "Schools",
        output_dir / "deployment_recommendations.png",
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Score DICT Wi-Fi prioritization survey data and create charts."
    )
    parser.add_argument("--input", required=True, help="Path to the survey CSV file.")
    parser.add_argument(
        "--output-dir",
        default="outputs",
        help="Folder where scored CSVs and charts will be written.",
    )
    parser.add_argument(
        "--top-n",
        type=int,
        default=10,
        help="Number of schools to show in the top priority charts.",
    )
    args = parser.parse_args()

    run_analysis(Path(args.input), Path(args.output_dir), args.top_n)


if __name__ == "__main__":
    main()

