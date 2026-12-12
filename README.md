# Predator–Prey Ecosystem Simulation

## 1. Project Overview

This project implements an agent-based predator–prey ecosystem simulation using Python and the Mesa framework.

The simulation models interactions between two animal species:

- **Sheep:** Herbivores that move around the environment, consume grass, reproduce, and manage their energy.
- **Wolves:** Predators that hunt sheep, consume energy, reproduce, and depend on prey availability for survival.

The objective is to investigate how changes in population sizes and environmental conditions influence ecosystem dynamics and population stability.

## 2. Technologies Used

- Python 3.13
- Mesa 3.5.2 – Agent-based modeling framework
- Solara 1.66.3 – Interactive visualization
- Matplotlib 3.11.2 – Data visualization
- Pandas 3.1.1 – Data collection and analysis

## 3. Project Structure

```text
predator-prey-simulation/
├── agents.py              # Animal, Sheep, and Wolf classes
├── model.py               # Ecosystem model and simulation rules
├── app.py                 # Interactive visualization
├── analysis.py            # Experiments and statistical analysis
├── tests/                 # Automated tests
├── results/               # Simulation results (CSV files)
├── plots/                 # Generated graphs
├── README.md
├── requirements.txt
└── .gitignore
```

## 4. Simulation Features

- A 40 × 40 grid environment.
- Sheep and wolf populations.
- Random and resource-oriented movement.
- Grass consumption and regeneration.
- Predator–prey interactions and hunting.
- Energy management and mortality.
- Gender-based reproduction.
- Population and environmental data collection.

## 5. Experimental Analysis

Three experimental scenarios investigate the ecosystem's behavior:

- **Baseline:** 180 initial sheep, 36 initial wolves, and a grass regeneration rate of 1.0.
- **High Predator Pressure:** 180 initial sheep, 72 initial wolves, and a grass regeneration rate of 1.0.
- **Food Scarcity:** 180 initial sheep, 36 initial wolves, and no grass regeneration.

Each experiment consists of 10 independent runs using different random seeds, with 100 simulation steps per run.

The results are evaluated using population averages, standard deviations, energy levels, grass availability, and cumulative ecosystem events.

### Final Population Comparison

| Experiment | Sheep (Mean ± SD) | Wolves (Mean ± SD) |
|---|---:|---:|
| Baseline | 64.30 ± 14.23 | 5.30 ± 1.49 |
| High Predator Pressure | 17.10 ± 7.69 | 0.10 ± 0.32 |
| Food Scarcity | 62.70 ± 10.89 | 5.00 ± 1.83 |

### Main Observations

- **Baseline:** Both species remain present on average, although their populations decline from their initial values.
- **High Predator Pressure:** The increased wolf population leads to a substantial reduction in sheep and eventually leaves almost no wolves either, due to declining prey availability.
- **Food Scarcity:** The absence of grass regeneration reduces available resources and average sheep energy, while both species remain present on average.

### Generated Graphs

The analysis produces three comparative graphs:

- `plots/experiment_population_comparison.png`
- `plots/experiment_energy_comparison.png`
- `plots/experiment_grass_comparison.png`

## 6. Installation

Clone the repository:

```bash
git clone https://github.com/abdelkader4real/predator-prey-simulation.git
cd predator-prey-simulation
```

Create and activate a virtual environment:

```bash
python -m venv venv
source venv/bin/activate
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

## 7. Running the Project

### Interactive Visualization

```bash
solara run app.py
```

### Experimental Analysis

```bash
python analysis.py
```

### Running Tests

```bash
python -m unittest discover -s tests -v
```

## 8. Testing

The project includes automated unit and integration tests covering:

- Initialization
- Movement
- Hunting
- Feeding
- Reproduction
- Mortality
- Grass regeneration
- Data collection
- Overall ecosystem behavior

**Current test status: 57 tests passed.**

## 9. Project Scope and Limitations

This project is an educational simulation designed to explore fundamental agent-based modeling concepts.

Its behavioral rules are simplified representations of ecological interactions and are not intended to reproduce a real ecosystem precisely. The experimental results should therefore be interpreted within the assumptions and limitations of the implemented model.
