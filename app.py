
import math

import solara
from matplotlib.figure import Figure
from matplotlib.lines import Line2D

from mesa.visualization import SolaraViz, make_plot_component
from mesa.visualization.utils import update_counter

from agents import Sheep, Wolf
from model import EcosystemModel


# ==================================================
# 1. VISUAL CONFIGURATION
# ==================================================

SHEEP_COLOR = "#27864B"
WOLF_COLOR = "#C74747"

MALE_MARKER = "o"
FEMALE_MARKER = "^"

GRASS_COLORMAP = "YlGn"


# ==================================================
# 2. LIVE POPULATION SUMMARY
# ==================================================

@solara.component
def PopulationSummary(model):
    """Display live population and ecosystem statistics."""

    update_counter.get()

    solara.Markdown(
        f"""
### Ecosystem Overview

| Statistic | Current value |
|---|---:|
| Simulation step | {model.current_step} |
| 🐑 Sheep population | {model.count_sheep()} |
| 🐺 Wolf population | {model.count_wolves()} |
| Total population | {len(model.agents)} |
| Average sheep energy | {model.average_sheep_energy():.2f} |
| Average wolf energy | {model.average_wolf_energy():.2f} |
| Average grass | {model.average_grass_quantity():.2f} |

### Events during the last step

| Event | Count |
|---|---:|
| Sheep births | {model.step_sheep_births} |
| Wolf births | {model.step_wolf_births} |
| Sheep hunted | {model.step_sheep_hunted} |
| Sheep deaths | {model.step_sheep_deaths} |
| Wolf deaths | {model.step_wolf_deaths} |
"""
    )


# ==================================================
# 3. ECOSYSTEM GRID
# ==================================================

@solara.component
def EcosystemGrid(model):
    """
    Render the ecosystem using Matplotlib.

    Background:
        Grass quantity determines green intensity.

    Agents:
        Sheep use green.
        Wolves use red.
        Males use circles.
        Females use triangles.

    Multiple animals in one cell receive small
    visual offsets to reduce overlapping markers.
    """

    update_counter.get()

    width = model.width
    height = model.height

    # ----------------------------------------------
    # CREATE GRASS MATRIX
    # ----------------------------------------------

    grass_matrix = [
        [
            model.grass[(x, y)]
            for x in range(width)
        ]
        for y in range(height)
    ]

    # ----------------------------------------------
    # CREATE FIGURE
    # ----------------------------------------------

    fig = Figure(figsize=(9, 8), constrained_layout=True)

    ax = fig.subplots()

    grass_image = ax.imshow(
        grass_matrix,
        origin="lower",
        cmap=GRASS_COLORMAP,
        vmin=0,
        vmax=model.max_grass_capacity,
        interpolation="nearest",
        extent=(
            -0.5,
            width - 0.5,
            -0.5,
            height - 0.5
        ),
        aspect="equal",
        zorder=0
    )

    ax.set_title(
        f"Ecosystem Grid — Step {model.current_step}",
        fontsize=14,
        fontweight="bold"
    )

    ax.set_xlabel("X coordinate")
    ax.set_ylabel("Y coordinate")

    # ----------------------------------------------
    # GRID LINES
    # ----------------------------------------------

    ax.set_xticks(range(0, width, 5))
    ax.set_yticks(range(0, height, 5))

    ax.set_xticks(
        [x - 0.5 for x in range(width + 1)],
        minor=True
    )

    ax.set_yticks(
        [y - 0.5 for y in range(height + 1)],
        minor=True
    )

    ax.grid(
        which="minor",
        color="#657565",
        linestyle="-",
        linewidth=0.35,
        alpha=0.35
    )

    ax.tick_params(
        which="minor",
        bottom=False,
        left=False
    )

    # ----------------------------------------------
    # GROUP ANIMALS BY CELL
    # ----------------------------------------------

    animals_by_cell = {}

    for animal in model.agents:

        if animal.pos is None:
            continue

        animals_by_cell.setdefault(
            animal.pos,
            []
        ).append(animal)

    # ----------------------------------------------
    # DRAW ANIMALS
    # ----------------------------------------------

    for position, cell_animals in animals_by_cell.items():

        # Stable ordering for visual offsets.
        cell_animals.sort(
            key=lambda animal: animal.unique_id
        )

        number_of_animals = len(cell_animals)

        for index, animal in enumerate(cell_animals):

            x, y = position

            # --------------------------------------
            # OFFSET ANIMALS SHARING A CELL
            # --------------------------------------

            if number_of_animals == 1:

                offset_x = 0.0
                offset_y = 0.0

            else:

                angle = (
                    2 * math.pi * index / number_of_animals
                )

                radius = min(
                    0.32,
                    0.20 + number_of_animals * 0.01
                )

                offset_x = radius * math.cos(angle)
                offset_y = radius * math.sin(angle)

            x += offset_x
            y += offset_y

            # --------------------------------------
            # SPECIES COLOR
            # --------------------------------------

            if isinstance(animal, Sheep):
                color = SHEEP_COLOR

            elif isinstance(animal, Wolf):
                color = WOLF_COLOR

            else:
                continue

            # --------------------------------------
            # GENDER MARKER
            # --------------------------------------

            marker = (
                MALE_MARKER
                if animal.gender == "male"
                else FEMALE_MARKER
            )

            # --------------------------------------
            # DRAW AGENT
            # --------------------------------------

            ax.scatter(
                x,
                y,
                s=48,
                c=color,
                marker=marker,
                edgecolors="#25352B",
                linewidths=0.6,
                alpha=0.95,
                zorder=3
            )

    # ----------------------------------------------
    # LEGEND
    # ----------------------------------------------

    legend_handles = [

        Line2D(
            [0], [0],
            marker="o",
            color="w",
            markerfacecolor=SHEEP_COLOR,
            markeredgecolor="#25352B",
            markersize=9,
            label="Sheep"
        ),

        Line2D(
            [0], [0],
            marker="o",
            color="w",
            markerfacecolor=WOLF_COLOR,
            markeredgecolor="#25352B",
            markersize=9,
            label="Wolves"
        ),

        Line2D(
            [0], [0],
            marker=MALE_MARKER,
            color="gray",
            linestyle="None",
            markersize=8,
            label="Male (circle)"
        ),

        Line2D(
            [0], [0],
            marker=FEMALE_MARKER,
            color="gray",
            linestyle="None",
            markersize=8,
            label="Female (triangle)"
        )
    ]

    ax.legend(
        handles=legend_handles,
        loc="upper left",
        bbox_to_anchor=(1.02, 1),
        title="Animal legend"
    )

    # ----------------------------------------------
    # GRASS COLOR SCALE
    # ----------------------------------------------

    colorbar = fig.colorbar(
        grass_image,
        ax=ax,
        fraction=0.045,
        pad=0.16
    )

    colorbar.set_label("Grass quantity (0–10)")

    solara.FigureMatplotlib(fig)


# ==================================================
# 4. POPULATION CHART SETTINGS
# ==================================================

def population_plot_style(ax):

    ax.set_title("Predator–Prey Population Evolution")
    ax.set_xlabel("Simulation Step")
    ax.set_ylabel("Population")

    ax.set_ylim(bottom=0)
    ax.grid(True, alpha=0.3)
    ax.legend()


# ==================================================
# 5. EVENTS CHART SETTINGS
# ==================================================

def events_plot_style(ax):

    ax.set_title("Births, Predation and Deaths")
    ax.set_xlabel("Simulation Step")
    ax.set_ylabel("Number of Events")

    ax.set_ylim(bottom=0)
    ax.grid(True, alpha=0.3)
    ax.legend()


# ==================================================
# 6. ENERGY CHART SETTINGS
# ==================================================

def energy_plot_style(ax):

    ax.set_title("Average Animal Energy")
    ax.set_xlabel("Simulation Step")
    ax.set_ylabel("Average Energy")

    ax.set_ylim(0, 105)
    ax.grid(True, alpha=0.3)
    ax.legend()


# ==================================================
# 7. GRASS CHART SETTINGS
# ==================================================

def grass_plot_style(ax):

    ax.set_title("Grass Availability")
    ax.set_xlabel("Simulation Step")
    ax.set_ylabel("Average Grass per Cell")

    ax.set_ylim(0, 10.5)

    ax.axhline(
        y=10,
        linestyle="--",
        color="gray",
        label="Maximum grass capacity"
    )

    ax.grid(True, alpha=0.3)
    ax.legend()


# ==================================================
# 8. INITIALIZE THE ECOSYSTEM MODEL
# ==================================================

MODEL_PARAMETERS = {
    "width": 40,
    "height": 40,
    "initial_sheep": 180,
    "initial_wolves": 36
}

model = EcosystemModel(**MODEL_PARAMETERS)


# ==================================================
# 9. DEFINE DASHBOARD COMPONENTS
# ==================================================

components = [

    # Page 0: Main ecosystem dashboard.
    (PopulationSummary, 0),
    (EcosystemGrid, 0),

    # Page 1: Population and interaction events.
    make_plot_component(
        [
            "Sheep Population",
            "Wolf Population"
        ],
        post_process=population_plot_style,
        page=1
    ),

    make_plot_component(
        [
            "Sheep Births",
            "Wolf Births",
            "Sheep Hunted",
            "Sheep Deaths",
            "Wolf Deaths"
        ],
        post_process=events_plot_style,
        page=1
    ),

    # Page 2: Energy and resources.
    make_plot_component(
        [
            "Average Sheep Energy",
            "Average Wolf Energy"
        ],
        post_process=energy_plot_style,
        page=2
    ),

    make_plot_component(
        "Average Grass",
        post_process=grass_plot_style,
        page=2
    )
]


# ==================================================
# 10. CREATE THE SOLARAVIZ DASHBOARD
# ==================================================

page = SolaraViz(

    model,

    components=components,

    model_params=MODEL_PARAMETERS,

    name="Predator–Prey Ecosystem",

    # Time between automatic simulation steps.
    play_interval=300,

    # Refresh visualization after every step.
    render_interval=1,

    use_threads=False
)


# ==================================================
# 11. RENDER APPLICATION
# ==================================================

page

