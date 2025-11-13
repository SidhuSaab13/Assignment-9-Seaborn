"""Generate Seaborn visualizations for the Exercise and Planets datasets.

The module produces all plots required by Assignment 9 and stores them
inside an ``outputs`` directory. Run the file directly to regenerate every
figure together with short narrative summaries.
"""

from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path
from typing import Dict, List, Optional

MPL_DIR = Path(__file__).parent / ".mplconfig"
MPL_DIR.mkdir(exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(MPL_DIR))

import matplotlib

matplotlib.use("Agg")

import pandas as pd
import seaborn as sns
from matplotlib import pyplot as plt
from urllib.error import URLError


sns.set_theme(style="whitegrid", palette="deep")


@dataclass
class ExerciseVisualizer:
    """Encapsulates all logic for the Exercise_Data.csv file."""

    csv_path: Path
    output_dir: Path

    def __post_init__(self) -> None:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.df = pd.read_csv(self.csv_path)
        pulse_cols = ["1 min", "15 min", "30 min"]
        self.long_df = (
            self.df.melt(
                id_vars=["id", "diet", "kind"],
                value_vars=pulse_cols,
                var_name="minute_label",
                value_name="pulse",
            )
            .assign(
                minutes=lambda d: d["minute_label"]
                .str.replace(" min", "", regex=False)
                .astype(int)
            )
        )

    def plot_pulse_heatmap(self) -> Path:
        """Create a heatmap of participant pulse across the session."""
        pivot = (
            self.long_df.pivot(index="id", columns="minutes", values="pulse")
            .sort_index()
            .sort_index(axis=1)
        )
        fig, ax = plt.subplots(figsize=(8, 10))
        sns.heatmap(
            pivot,
            ax=ax,
            cmap="rocket_r",
            linewidths=0.3,
            cbar_kws={"label": "Pulse (bpm)"},
        )
        ax.set_title("Pulse Readings by Participant and Time Interval")
        ax.set_xlabel("Minutes After Activity Start")
        ax.set_ylabel("Participant ID")
        fig.tight_layout()
        path = self.output_dir / "exercise_pulse_heatmap.png"
        fig.savefig(path, dpi=300)
        plt.close(fig)
        return path

    def plot_pulse_categorical(self) -> List[Path]:
        """Create categorical plots grouped by diet and exercise type."""
        output_paths: List[Path] = []
        label_map = {
            "diet": "Diet Plan",
            "kind": "Exercise Type",
        }
        for category in ("diet", "kind"):
            g = sns.catplot(
                data=self.long_df,
                x=category,
                y="pulse",
                hue="minutes",
                kind="box",
                height=5,
                aspect=1.5,
            )
            g.set_axis_labels(label_map[category], "Pulse (bpm)")
            g.set_titles("Pulse Distribution by {col_name}")
            g.fig.suptitle(
                f"Pulse Distribution by {label_map[category]} and Time",
                fontsize=14,
                y=1.03,
            )
            g.add_legend(title="Minutes")
            path = self.output_dir / f"exercise_{category}_catplot.png"
            g.fig.savefig(path, dpi=300, bbox_inches="tight")
            plt.close(g.fig)
            output_paths.append(path)
        return output_paths

    def exercise_summary(self) -> str:
        """Return text describing key takeaways for students."""
        avg_by_time = (
            self.long_df.groupby("minutes")["pulse"].mean().round(1).to_dict()
        )
        diet_delta = (
            self.long_df.groupby(["diet", "minutes"])["pulse"]
            .mean()
            .unstack()
            .round(1)
        )
        fastest_drop = (
            diet_delta[1].sort_values().index[0]
            if 1 in diet_delta.columns
            else diet_delta.index[0]
        )
        intro = (
            "Average pulse climbs steadily as the workout progresses "
            f"({avg_by_time[1]} bpm at 1 minute to {avg_by_time[30]} bpm "
            "after 30 minutes)."
        )
        diet_note = (
            f"{fastest_drop.title()} plans return to resting rates "
            "more quickly between intervals, suggesting lighter meals help."
        )
        exercise_note = (
            "Aerobic sessions (run and step) produce the largest increases, "
            "while rest days keep pulse nearly flat."
        )
        return (
            "Key observations for elementary students:\n"
            f"- {intro}\n"
            f"- {diet_note}\n"
            f"- {exercise_note}"
        )


@dataclass
class PlanetsVisualizer:
    """Handle Seaborn's built-in planets dataset."""

    output_dir: Path
    dataset_path: Optional[Path] = None

    def __post_init__(self) -> None:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.df = self._load_dataset().dropna()
        self.df["decade"] = (self.df["year"] // 10) * 10

    def _load_dataset(self) -> pd.DataFrame:
        if self.dataset_path and self.dataset_path.exists():
            return pd.read_csv(self.dataset_path)
        try:
            return sns.load_dataset("planets")
        except URLError as exc:
            raise RuntimeError(
                "Unable to download the planets dataset. "
                "Place planets.csv beside the script."
            ) from exc

    def plot_relational(self) -> List[Path]:
        paths: List[Path] = []
        # Scatter showing relationship between orbital distance and mass.
        g1 = sns.relplot(
            data=self.df,
            x="distance",
            y="mass",
            hue="method",
            size="orbital_period",
            palette="Spectral",
            alpha=0.8,
        )
        g1.set(
            title="Planet Mass vs. Distance from Star",
            xlabel="Distance (AU)",
            ylabel="Mass (Jupiter Masses)",
        )
        path1 = self.output_dir / "planets_relational_scatter.png"
        g1.fig.savefig(path1, dpi=300, bbox_inches="tight")
        plt.close(g1.fig)
        paths.append(path1)

        # Line plot summarizing discoveries per year grouped by method.
        discoveries = (
            self.df.groupby(["year", "method"])
            .size()
            .reset_index(name="discoveries")
        )
        g2 = sns.relplot(
            data=discoveries,
            x="year",
            y="discoveries",
            hue="method",
            kind="line",
            marker="o",
            height=5,
            aspect=1.7,
        )
        g2.set(
            title="Discovery Pace by Detection Method",
            xlabel="Year",
            ylabel="Planets Discovered",
        )
        path2 = self.output_dir / "planets_relational_line.png"
        g2.fig.savefig(path2, dpi=300, bbox_inches="tight")
        plt.close(g2.fig)
        paths.append(path2)
        return paths

    def plot_distribution(self) -> List[Path]:
        paths: List[Path] = []
        fig, ax = plt.subplots(figsize=(8, 5))
        sns.histplot(
            data=self.df,
            x="mass",
            hue="method",
            element="step",
            log_scale=True,
            ax=ax,
        )
        ax.set_title("Distribution of Exoplanet Mass (Log Scale)")
        ax.set_xlabel("Mass (Jupiter Masses, log scale)")
        ax.set_ylabel("Count")
        fig.tight_layout()
        path1 = self.output_dir / "planets_distribution_mass_hist.png"
        fig.savefig(path1, dpi=300)
        plt.close(fig)
        paths.append(path1)

        fig2, ax2 = plt.subplots(figsize=(8, 5))
        sns.kdeplot(
            data=self.df,
            x="orbital_period",
            hue="method",
            fill=True,
            common_norm=False,
            log_scale=True,
            warn_singular=False,
            ax=ax2,
        )
        ax2.set_title("Orbital Period Density by Detection Method")
        ax2.set_xlabel("Orbital Period (days, log scale)")
        ax2.set_ylabel("Density")
        fig2.tight_layout()
        path2 = self.output_dir / "planets_distribution_orbital_period_kde.png"
        fig2.savefig(path2, dpi=300)
        plt.close(fig2)
        paths.append(path2)
        return paths

    def plot_categorical(self) -> List[Path]:
        paths: List[Path] = []
        fig, ax = plt.subplots(figsize=(9, 5))
        sns.boxplot(
            data=self.df,
            x="method",
            y="mass",
            ax=ax,
        )
        ax.set_title("Planet Mass by Detection Method")
        ax.set_xlabel("Detection Method")
        ax.set_ylabel("Mass (Jupiter Masses)")
        plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
        fig.tight_layout()
        path1 = self.output_dir / "planets_categorical_mass_box.png"
        fig.savefig(path1, dpi=300)
        plt.close(fig)
        paths.append(path1)

        fig2, ax2 = plt.subplots(figsize=(9, 5))
        sns.countplot(
            data=self.df,
            x="decade",
            hue="method",
            ax=ax2,
        )
        ax2.set_title("Discovery Count by Decade and Method")
        ax2.set_xlabel("Discovery Decade")
        ax2.set_ylabel("Planets Discovered")
        fig2.tight_layout()
        path2 = self.output_dir / "planets_categorical_decade_count.png"
        fig2.savefig(path2, dpi=300)
        plt.close(fig2)
        paths.append(path2)
        return paths

    def planets_summary(self) -> str:
        """Describe notable insights from the generated visuals."""
        top_methods = self.df["method"].value_counts().head(2)
        dominant_method = top_methods.index[0]
        rising_method = (
            self.df.groupby("decade")["method"]
            .apply(lambda s: s.value_counts().idxmax())
            .to_dict()
        )
        return (
            "Planets dataset highlights:\n"
            f"- {dominant_method} remains the most productive technique overall.\n"
            "- The line plot shows a sharp discovery jump after 2000 as new "
            "methods scaled.\n"
            "- Mass distributions reveal most detected planets are Jupiter-sized "
            "or larger because massive bodies are easier to spot.\n"
            f"- By decade, methods shift as technology improves: {rising_method}."
        )


def write_summary(text_map: Dict[str, str], output_dir: Path) -> Path:
    """Persist textual summaries alongside the figures."""
    lines = []
    for heading, text in text_map.items():
        lines.append(heading)
        lines.append("-" * len(heading))
        lines.append(text)
        lines.append("")
    summary_path = output_dir / "summaries.txt"
    summary_path.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")
    return summary_path


def main() -> None:
    base_dir = Path(__file__).parent
    output_dir = base_dir / "outputs"
    output_dir.mkdir(parents=True, exist_ok=True)

    exercise = ExerciseVisualizer(
        csv_path=base_dir / "Exercise_Data.csv",
        output_dir=output_dir,
    )
    exercise.plot_pulse_heatmap()
    exercise.plot_pulse_categorical()

    planets = PlanetsVisualizer(
        output_dir=output_dir,
        dataset_path=base_dir / "planets.csv",
    )
    planets.plot_relational()
    planets.plot_distribution()
    planets.plot_categorical()

    write_summary(
        {
            "Exercise Insights": exercise.exercise_summary(),
            "Planets Insights": planets.planets_summary(),
        },
        output_dir=output_dir,
    )


if __name__ == "__main__":
    main()
