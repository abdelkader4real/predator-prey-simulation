
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

from model import EcosystemModel


# ==================================================
# 1. EXPERIMENT CONFIGURATION
# ==================================================

NUMBER_OF_STEPS = 100

# Ten independent runs for each experiment.
SEEDS = list(range(1, 11))

# Common parameters shared by all experiments.
BASE_PARAMETERS = {
    "width": 40,
    "height": 40,
    "initial_sheep": 180
}

# Three experimental configurations.
EXPERIMENTS = {
    "Baseline": {
        **BASE_PARAMETERS,
        "initial_wolves": 36,
        "grass_regrowth_rate": 1.0
    },

    "High Predator Pressure": {
        **BASE_PARAMETERS,
        "initial_wolves": 72,
        "grass_regrowth_rate": 1.0
    },

    "Food Scarcity": {
        **BASE_PARAMETERS,
        "initial_wolves": 36,
        "grass_regrowth_rate": 0.0
    }
}


# ==================================================
# 2. PROJECT DIRECTORIES
# ==================================================

BASE_DIR = Path(__file__).resolve().parent

RESULTS_DIR = BASE_DIR / "results"
PLOTS_DIR = BASE_DIR / "plots"

RESULTS_DIR.mkdir(parents=True, exist_ok=True)
PLOTS_DIR.mkdir(parents=True, exist_ok=True)


# ==================================================
# 3. DATA COLLECTION CONFIGURATION
# ==================================================

POPULATION_COLUMNS = [
    "Sheep Population",
    "Wolf Population"
]

ENERGY_COLUMNS = [
    "Average Sheep Energy",
    "Average Wolf Energy"
]

EVENT_COLUMNS = [
    "Sheep Births",
    "Wolf Births",
    "Sheep Hunted",
    "Sheep Deaths",
    "Wolf Deaths"
]

GRASS_COLUMN = "Average Grass"


# ==================================================
# 4. RUN ONE SIMULATION
# ==================================================

def run_simulation(experiment_name, parameters, seed):
    """
    Create and execute one independent simulation.

    Args:
        experiment_name: Name of the experiment.
        parameters: Model configuration.
        seed: Random seed.

    Returns:
        DataFrame containing the collected statistics.
    """

    print(
        f"Running {experiment_name} "
        f"| Seed: {seed}"
    )

    # Create a new ecosystem.
    model = EcosystemModel(
        **parameters,
        rng=seed
    )

    # Execute the simulation.
    model.run_for(NUMBER_OF_STEPS)

    # Retrieve collected statistics.
    df = model.datacollector.get_model_vars_dataframe()

    # Identify the experiment and random seed.
    df.insert(0, "Experiment", experiment_name)
    df.insert(1, "Seed", seed)

    return df


# ==================================================
# 5. RUN ALL EXPERIMENTS
# ==================================================

def run_all_experiments():
    """
    Execute all experiments using independent random seeds.

    Returns:
        One DataFrame containing all simulation results.
    """

    all_simulation_results = []

    for experiment_name, parameters in EXPERIMENTS.items():

        print("\n" + "=" * 55)
        print(f"EXPERIMENT: {experiment_name}")
        print("=" * 55)

        for seed in SEEDS:

            df = run_simulation(
                experiment_name,
                parameters,
                seed
            )

            all_simulation_results.append(df)

    # Combine all experiment results.
    all_results = pd.concat(
        all_simulation_results,
        ignore_index=True
    )

    return all_results


# ==================================================
# 6. CALCULATE EXPERIMENTAL SUMMARY
# ==================================================

def calculate_summary(all_results):
    """
    Calculate mean and standard deviation for every
    measurement at each simulation step.

    Statistics are calculated separately for each experiment.
    """

    measurement_columns = [
        column
        for column in all_results.columns
        if column not in ("Experiment", "Seed", "Step")
    ]

    grouped = all_results.groupby(
        ["Experiment", "Step"]
    )[measurement_columns]

    # Calculate average values.
    mean_results = grouped.mean().add_suffix("_Mean")

    # Calculate standard deviations.
    std_results = (
        grouped.std(ddof=1)
        .fillna(0)
        .add_suffix("_Std")
    )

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
    Export raw observations and statistical summaries.
    """

    raw_path = RESULTS_DIR / "experiment_runs.csv"

    summary_path = RESULTS_DIR / "experiment_summary.csv"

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

def configure_plot(ax, title, xlabel, ylabel, upper_limit=None):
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
    experiment_summary,
    column,
    label,
    upper_limit=None
):
    """
    Plot the mean trajectory and its standard deviation
    interval for one experiment.
    """

    steps = experiment_summary["Step"]

    mean = experiment_summary[f"{column}_Mean"]

    std = experiment_summary[f"{column}_Std"]

    lower = (mean - std).clip(lower=0)

    upper = mean + std

    if upper_limit is not None:
        upper = upper.clip(upper=upper_limit)

    # Plot the average trajectory.
    line, = ax.plot(
        steps,
        mean,
        label=label,
        linewidth=2
    )

    # Use the same color for the variability interval.
    ax.fill_between(
        steps,
        lower,
        upper,
        alpha=0.15,
        color=line.get_color()
    )


# ==================================================
# 10. POPULATION COMPARISON GRAPH
# ==================================================

def plot_population_comparison(summary):
    """
    Compare sheep and wolf population evolution
    across all three experiments.
    """

    fig, ax = plt.subplots(figsize=(12, 6))

    for experiment_name in EXPERIMENTS:

        experiment_summary = summary[
            summary["Experiment"] == experiment_name
        ]

        for column, species in [
            ("Sheep Population", "Sheep"),
            ("Wolf Population", "Wolves")
        ]:

            plot_mean_with_std(
                ax,
                experiment_summary,
                column,
                f"{experiment_name} - {species}"
            )

    configure_plot(
        ax,
        "Population Comparison Across Experiments",
        "Simulation Step",
        "Average Population"
    )

    fig.tight_layout()

    fig.savefig(
        PLOTS_DIR / "experiment_population_comparison.png",
        dpi=300
    )

    plt.close(fig)


# ==================================================
# 11. ENERGY COMPARISON GRAPH
# ==================================================

def plot_energy_comparison(summary):
    """
    Compare average sheep and wolf energy
    across all three experiments.
    """

    fig, ax = plt.subplots(figsize=(12, 6))

    for experiment_name in EXPERIMENTS:

        experiment_summary = summary[
            summary["Experiment"] == experiment_name
        ]

        for column, species in [
            ("Average Sheep Energy", "Sheep"),
            ("Average Wolf Energy", "Wolves")
        ]:

            plot_mean_with_std(
                ax,
                experiment_summary,
                column,
                f"{experiment_name} - {species}",
                upper_limit=100
            )

    configure_plot(
        ax,
        "Average Energy Comparison Across Experiments",
        "Simulation Step",
        "Average Energy",
        upper_limit=105
    )

    fig.tight_layout()

    fig.savefig(
        PLOTS_DIR / "experiment_energy_comparison.png",
        dpi=300
    )

    plt.close(fig)


# ==================================================
# 12. GRASS AVAILABILITY COMPARISON GRAPH
# ==================================================

def plot_grass_comparison(summary):
    """
    Compare average grass availability
    across all three experiments.
    """

    fig, ax = plt.subplots(figsize=(12, 6))

    for experiment_name in EXPERIMENTS:

        experiment_summary = summary[
            summary["Experiment"] == experiment_name
        ]

        plot_mean_with_std(
            ax,
            experiment_summary,
            GRASS_COLUMN,
            experiment_name,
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
        "Grass Availability Comparison Across Experiments",
        "Simulation Step",
        "Average Grass per Cell",
        upper_limit=10.5
    )

    fig.tight_layout()

    fig.savefig(
        PLOTS_DIR / "experiment_grass_comparison.png",
        dpi=300
    )

    plt.close(fig)


# ==================================================
# 13. GENERATE ALL COMPARISON GRAPHS
# ==================================================

def generate_graphs(summary):
    """Generate and save all comparison graphs."""

    print("\nGENERATING COMPARISON GRAPHS")
    print("----------------------------")

    plot_population_comparison(summary)

    plot_energy_comparison(summary)

    plot_grass_comparison(summary)

    print("All comparison graphs generated successfully!")


# ==================================================
# 14. DISPLAY FINAL EXPERIMENT COMPARISON
# ==================================================


def display_final_summary(summary, all_results):
    """
    Display final population statistics and cumulative
    event statistics across all simulation runs.
    """

    print("\nFINAL EXPERIMENT COMPARISON")
    print("===========================")

    for experiment_name in EXPERIMENTS:

        experiment_summary = summary[
            summary["Experiment"] == experiment_name
        ].sort_values("Step")

        experiment_results = all_results[
            all_results["Experiment"] == experiment_name
        ]

        final_step = experiment_summary.iloc[-1]

        print(f"\n{experiment_name}")
        print("-" * len(experiment_name))

        print(
            f"Sheep population: "
            f"{final_step['Sheep Population_Mean']:.2f} "
            f"± {final_step['Sheep Population_Std']:.2f}"
        )

        print(
            f"Wolf population: "
            f"{final_step['Wolf Population_Mean']:.2f} "
            f"± {final_step['Wolf Population_Std']:.2f}"
        )

        print(
            f"Average sheep energy: "
            f"{final_step['Average Sheep Energy_Mean']:.2f}"
        )

        print(
            f"Average wolf energy: "
            f"{final_step['Average Wolf Energy_Mean']:.2f}"
        )

        print(
            f"Average grass: "
            f"{final_step['Average Grass_Mean']:.2f}"
        )

        print("\nCumulative events per simulation:")

        for column in EVENT_COLUMNS:

            # Calculate the total events for each independent run.
            totals_per_run = (
                experiment_results
                .groupby("Seed")[column]
                .sum()
            )

            mean_total = totals_per_run.mean()
            std_total = totals_per_run.std(ddof=1)

            print(
                f"{column}: "
                f"{mean_total:.2f} ± {std_total:.2f}"
            )



# ==================================================
# 15. MAIN EXECUTION
# ==================================================

def main():
    """Execute the complete experimental analysis."""

    print("PREDATOR–PREY EXPERIMENTAL ANALYSIS")
    print("==================================")

    print(f"Number of experiments: {len(EXPERIMENTS)}")
    print(f"Simulation steps: {NUMBER_OF_STEPS}")
    print(f"Independent runs per experiment: {len(SEEDS)}")
    print(
        f"Total simulations: "
        f"{len(EXPERIMENTS) * len(SEEDS)}"
    )

    # Run all experiments.
    all_results = run_all_experiments()

    # Calculate experimental statistics.
    summary = calculate_summary(all_results)

    # Export CSV data.
    export_results(
        all_results,
        summary
    )

    # Generate comparison graphs.
    generate_graphs(summary)

    # Display final comparison.
    display_final_summary(summary, all_results)

    print("\nEXPERIMENTAL ANALYSIS COMPLETED!")


if __name__ == "__main__":
    main()
