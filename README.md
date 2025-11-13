# Assignment 9: Seaborn Visualizations

This project satisfies the requirements of the Assignment 9 brief by generating the requested Seaborn plots for both the provided `Exercise_Data.csv` file and the built-in `planets` dataset. All resulting figures and written takeaways are stored in `outputs/`.

## How to Run

1. (Optional) create and activate a virtual environment.
2. Install the required packages:
   ```bash
   pip install seaborn pandas matplotlib
   ```
3. Ensure `Exercise_Data.csv` (provided by the course) sits beside `seaborn_assignment.py`.
4. If your environment lacks external network access, keep the bundled `planets.csv` in the project root so the script can load the built-in dataset offline.
5. Execute the generator:
   ```bash
   python seaborn_assignment.py
   ```
6. Review the figures and narrative summaries inside `outputs/`.

## Generated Artifacts

- `outputs/exercise_pulse_heatmap.png`: Heatmap of participant pulse changes over 1, 15, and 30 minutes.
- `outputs/exercise_diet_catplot.png` and `outputs/exercise_kind_catplot.png`: Categorical comparisons of pulse by diet plan and exercise type.
- Six plots for the planets dataset (two relational, two distributional, two categorical) plus `outputs/summaries.txt`, which explains the conclusions that can be shared with students.

## Class Design and Implementation

### `ExerciseVisualizer`
- **Attributes**
  - `csv_path`: Location of `Exercise_Data.csv`.
  - `output_dir`: Directory where the plots/summaries are saved.
  - `df`: Wide-format DataFrame loaded from the CSV.
  - `long_df`: Melted DataFrame that adds a numeric `minutes` column for easier plotting.
- **Methods**
  - `plot_pulse_heatmap()`: Builds the participant vs. time heatmap of pulse readings.
  - `plot_pulse_categorical()`: Creates box-style categorical plots grouped by diet and exercise type.
  - `exercise_summary()`: Computes high-level takeaways (e.g., which diet rebounds fastest, which workouts spike pulse) aimed at the elementary school audience.

### `PlanetsVisualizer`
- **Attributes**
  - `output_dir`: Shared location for all planet plots.
  - `dataset_path`: Optional override that points to a local `planets.csv` copy for offline execution.
  - `df`: Cleaned DataFrame containing the planets data plus a derived `decade` column.
- **Methods**
  - `plot_relational()`: Produces scatter and line plots illustrating how mass, orbital distance, and discovery pace relate.
  - `plot_distribution()`: Generates a histogram and KDE figure to show how mass and orbital periods are distributed across detection methods.
  - `plot_categorical()`: Builds a boxplot of mass by detection method and a decade-by-method count plot.
  - `planets_summary()`: Highlights the most informative plots and what they reveal (e.g., radial velocity dominating early discoveries and the rapid rise of transit detections post-2000).

### Project Flow
`seaborn_assignment.py` orchestrates both visualizers, ensures the `outputs/` directory exists, saves all nine figures, and writes the combined textual explanation to `outputs/summaries.txt`.

## Conclusions and Limitations

- **Exercise dataset**: Pulse steadily increases throughout the session, lighter diets tend to return the pulse closer to baseline between intervals, and aerobic exercises (run/step) create the steepest spikes compared with rest or walk groups.
- **Planets dataset**: Mass vs. distance scatterplots make it clear why massive close-in planets are overrepresented (they are easier to detect), while the decade-by-method count plot underscores how transit measurements fueled a surge in discoveries after 2000.
- **Limitations**
  - The offline workflow requires a local copy of `planets.csv`; delete it only if your environment can reach Seaborn's dataset server.
  - The exercise study covers a small sample, so conclusions should be framed as trends instead of hard rules for every student.

