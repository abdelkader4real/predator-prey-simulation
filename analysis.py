
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

from model import EcosystemModel


# ==================================================
# 1. EXPERIMENT CONFIGURATION
# ==================================================

NUMBER_OF_STEPS = 100

# Independent simulation runs.
SEEDS = list(range(1, 11))

# Initial ecosystem configuration.
MODEL_PARAMETERS = {
    "width": 40,
    "height": 40,
    "initial_sheep": 180,
    "initial_wolves": 36
}


# ==================================================
# 2. PROJECT DIRECTORIES
# ==================================================

BASE_DIR = Path(__file__).resolve().parent

RESULTS_DIR = BASE_DIR / "results"
PLOTS_DIR = BASE_DIR / "plots"

# Create output directories if they do not exist.
RESULTS_DIR.mkdir(parents=True, exist_ok=True)
PLOTS_DIR.mkdir(parents=True, exist_ok=True)


# ==================================================
# 3. DATA COLLECTION CONFIGURATION
# ==================================================

POPULATION_COLUMNS = [
    "Sheep Population",
    "Wolf Population"
]

EVENT_COLUMNS = [
    "Sheep Births",
    "Wolf Births",
    "Sheep Hunted",
    "Sheep Deaths",
    "Wolf Deaths"
]

ENERGY_COLUMNS = [
    "Average Sheep Energy",
    "Average Wolf Energy"
]

GRASS_COLUMN = "Average Grass"


# ==================================================
# 4. RUN ONE SIMULATION
# ==================================================

def run_simulation(seed):
    """
    Create and execute one independent simulation.

    Args:
        seed: Random seed for reproducibility.

    Returns:
        A DataFrame containing the model statistics
        recorded at every simulation step.
    """

    print(f"Running simulation with seed {seed}...")

    # Initialize a new ecosystem.
    model = EcosystemModel(
        **MODEL_PARAMETERS,
        rng=seed
    )

    # Execute the simulation.
    model.run_for(NUMBER_OF_STEPS)

    # Retrieve collected statistics.
    df = model.datacollector.get_model_vars_dataframe()

    # Associate each observation with its random seed.
    df.insert(0, "Seed", seed)

    return df


# ==================================================
# 5. RUN MULTIPLE SIMULATIONS
# ==================================================

def run_multiple_simulations():
    """
    Execute independent simulations using different seeds.

    Returns:
        One DataFrame containing all simulation results.
    """

    simulation_results = []

    for seed in SEEDS:

        df = run_simulation(seed)

        simulation_results.append(df)

    # Combine all independent runs.
    all_results = pd.concat(
        simulation_results,
        ignore_index=True
    )

    return all_results


# ==================================================
# 6. CALCULATE EXPERIMENTAL SUMMARY
# ==================================================

def calculate_summary(all_results):
    """
    Calculate mean and standard deviation for each
    recorded measurement at every simulation step.

    The calculations are performed across independent runs.
    """

    measurement_columns = [
        column
        for column in all_results.columns
        if column not in ("Seed", "Step")
    ]

    grouped = all_results.groupby("Step")[measurement_columns]

    # Calculate average values.
    mean_results = grouped.mean().add_suffix("_Mean")

    # Calculate standard deviations.
    std_results = grouped.std(ddof=1).fillna(0).add_suffix("_Std")

    # Combine both statistics.
    summary = pd.concat(
        [mean_results, std_results],
        axis=1
    ).reset_index()

    return summary


# ==================================================
# 7. EXPORT RESULTS
# ==================================================

def export_results(all_results, summary):
    """
    Export raw simulation observations and
    aggregated experimental statistics.
    """

    raw_path = RESULTS_DIR / "simulation_runs.csv"

    summary_path = RESULTS_DIR / "simulation_summary.csv"

    all_results.to_csv(
        raw_path,
        index=False
    )

    summary.to_csv(
        summary_path,
        index=False
    )

    print("\nRESULTS EXPORTED")
    print("----------------")

    print(f"Raw results: {raw_path}")
    print(f"Summary results: {summary_path}")


# ==================================================
# 8. COMMON GRAPH SETTINGS
# ==================================================

def configure_plot(
    ax,
    title,
    xlabel,
    ylabel,
    upper_limit=None
):
    """Apply common formatting to graphs."""

    ax.set_title(title, fontweight="bold")

    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)

    ax.set_ylim(bottom=0)

    if upper_limit is not None:
        ax.set_ylim(0, upper_limit)

    ax.grid(
        True,
        alpha=0.3
    )

    ax.legend()


# ==================================================
# 9. PLOT MEAN AND STANDARD DEVIATION
# ==================================================

def plot_mean_with_std(
    ax,
    summary,
    column,
    label,
    upper_limit=None
):
    """
    Plot the mean trajectory and its ±1 standard
    deviation interval across independent runs.
    """

    steps = summary["Step"]

    mean = summary[f"{column}_Mean"]

    std = summary[f"{column}_Std"]

    lower = (mean - std).clip(lower=0)

    upper = mean + std

    if upper_limit is not None:
        upper = upper.clip(upper=upper_limit)

    # Plot the average trajectory.
    ax.plot(
        steps,
        mean,
        label=label,
        linewidth=2
    )

    # Shade the variability between runs.
    ax.fill_between(
        steps,
        lower,
        upper,
        alpha=0.18
    )


# ==================================================
# 10. POPULATION EVOLUTION GRAPH
# ==================================================

def plot_population_evolution(summary):
    """
    Compare average sheep and wolf populations
    across independent simulation runs.
    """

    fig, ax = plt.subplots(figsize=(10, 5))

    plot_mean_with_std(
        ax,
        summary,
        "Sheep Population",
        "Sheep"
    )

    plot_mean_with_std(
        ax,
        summary,
        "Wolf Population",
        "Wolves"
    )

    configure_plot(
        ax,
        "Average Predator–Prey Population Evolution",
        "Simulation Step",
        "Average Population"
    )

    fig.tight_layout()

    fig.savefig(
        PLOTS_DIR / "population_evolution.png",
        dpi=300
    )

    plt.close(fig)


# ==================================================
# 11. REPRODUCTION AND PREDATION GRAPH
# ==================================================

def plot_population_events(summary):
    """
    Display average births, predation and
    energy-based deaths at every simulation step.
    """

    fig, ax = plt.subplots(figsize=(11, 5))

    for column in EVENT_COLUMNS:

        mean_column = f"{column}_Mean"

        ax.plot(
            summary["Step"],
            summary[mean_column],
            label=column
        )

    configure_plot(
        ax,
        "Average Births, Predation and Deaths",
        "Simulation Step",
        "Average Number of Events"
    )

    fig.tight_layout()

    fig.savefig(
        PLOTS_DIR / "population_events.png",
        dpi=300
    )

    plt.close(fig)


# ==================================================
# 12. ENERGY EVOLUTION GRAPH
# ==================================================

def plot_energy_evolution(summary):
    """
    Display the average energy evolution
    of sheep and wolves.
    """

    fig, ax = plt.subplots(figsize=(10, 5))

    plot_mean_with_std(
        ax,
        summary,
        "Average Sheep Energy",
        "Sheep",
        upper_limit=100
    )

    plot_mean_with_std(
        ax,
        summary,
        "Average Wolf Energy",
        "Wolves",
        upper_limit=100
    )

    configure_plot(
        ax,
        "Average Animal Energy Evolution",
        "Simulation Step",
        "Average Energy",
        upper_limit=105
    )

    fig.tight_layout()

    fig.savefig(
        PLOTS_DIR / "energy_evolution.png",
        dpi=300
    )

    plt.close(fig)


# ==================================================
# 13. GRASS AVAILABILITY GRAPH
# ==================================================

def plot_grass_evolution(summary):
    """
    Display the average quantity of grass
    available across the grid.
    """

    fig, ax = plt.subplots(figsize=(10, 5))

    plot_mean_with_std(
        ax,
        summary,
        GRASS_COLUMN,
        "Average Grass",
        upper_limit=10
    )

    ax.axhline(
        y=10,
        linestyle="--",
        color="gray",
        label="Maximum grass capacity"
    )

    configure_plot(
        ax,
        "Average Grass Availability",
        "Simulation Step",
        "Average Grass per Cell",
        upper_limit=10.5
    )

    fig.tight_layout()

    fig.savefig(
        PLOTS_DIR / "grass_evolution.png",
        dpi=300
    )

    plt.close(fig)


# ==================================================
# 14. GENERATE ALL GRAPHS
# ==================================================

def generate_graphs(summary):
    """Generate and save all analysis graphs."""

    print("\nGENERATING GRAPHS")
    print("-----------------")

    plot_population_evolution(summary)

    plot_population_events(summary)

    plot_energy_evolution(summary)

    plot_grass_evolution(summary)

    print("All graphs generated successfully!")


# ==================================================
# 15. DISPLAY EXPERIMENT SUMMARY
# ==================================================

def display_final_summary(summary):
    """Display average final ecosystem statistics."""

    final_step = summary.iloc[-1]

    print("\nEXPERIMENT SUMMARY")
    print("==================")

    print(f"Number of independent runs: {len(SEEDS)}")

    print(f"Steps per simulation: {NUMBER_OF_STEPS}")

    print("\nAverage final populations:")

    print(
        f"Sheep: {final_step['Sheep Population_Mean']:.2f}"
        f" ± {final_step['Sheep Population_Std']:.2f}"
    )

    print(
        f"Wolves: {final_step['Wolf Population_Mean']:.2f}"
        f" ± {final_step['Wolf Population_Std']:.2f}"
    )

    print("\nAverage final energy:")

    print(
        f"Sheep: {final_step['Average Sheep Energy_Mean']:.2f}"
    )

    print(
        f"Wolves: {final_step['Average Wolf Energy_Mean']:.2f}"
    )

    print(
        f"\nAverage grass: {final_step['Average Grass_Mean']:.2f}"
    )


# ==================================================
# 16. MAIN EXECUTION
# ==================================================

def main():
    """Execute the complete analysis workflow."""

    print("PREDATOR–PREY SIMULATION ANALYSIS")
    print("================================")

    print(f"Simulation steps: {NUMBER_OF_STEPS}")
    print(f"Independent runs: {len(SEEDS)}")

    # Run all simulations.
    all_results = run_multiple_simulations()

    # Calculate experimental statistics.
    summary = calculate_summary(all_results)

    # Export CSV data.
    export_results(
        all_results,
        summary
    )

    # Generate analysis graphs.
    generate_graphs(summary)

    # Display final results.
    display_final_summary(summary)

    print("\nANALYSIS COMPLETED SUCCESSFULLY!")


if __name__ == "__main__":
    main()
