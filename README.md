# Predator–Prey Ecosystem Simulation

## 1. Project Overview

This project implements an agent-based predator–prey ecosystem simulation using Python and the Mesa framework.

The simulation models interactions between two animal species:

- **Sheep:** Herbivores that move around the environment, consume grass, reproduce, and lose energy over time.
- **Wolves:** Predators that hunt sheep, consume energy, reproduce, and depend on prey availability for survival.

The objective is to study how changes in environmental conditions and population parameters affect the evolution and stability of the ecosystem.

## 2. Technologies Used

- Python
- Mesa — Agent-based modeling framework
- Solara — Interactive visualization
- Matplotlib — Data visualization
- Pandas — Data collection and analysis

## 3. Project Structure

```text
predator_prey_sim/
│
├── agents.py              # Animal, Sheep, and Wolf classes
├── model.py               # Ecosystem model and simulation rules
├── app.py                 # Interactive visualization
├── analysis.py            # Experiments and statistical analysis
│
├── tests/                 # Automated unit and integration tests
├── results/               # Simulation results (CSV files)
├── plots/                 # Generated graphs
│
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

Three experimental scenarios are used to investigate the ecosystem's behavior:

1. **Baseline:** Standard initial population and grass regeneration parameters.
2. **High Predator Pressure:** Increased initial wolf population.
3. **Food Scarcity:** Grass regeneration disabled to simulate a resource-depleted environment.

Each experiment consists of 10 independent simulation runs, using different random seeds, over 100 simulation steps.

The results are summarized using averages and standard deviations and visualized through comparative graphs.

## 6. Installation

Clone the repository:

```bash
git clone https://github.com/abdelkader4real
cd predator_prey_sim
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

The project includes automated unit and integration tests covering initialization, movement, hunting, feeding, reproduction, mortality, grass regeneration, data collection, and overall ecosystem behavior.

**Current test status:** 57 tests passed.

## 9. Project Scope and Limitations

This project is an educational simulation designed to explore basic agent-based modeling concepts. Its behavioral rules are simplified representations of ecological interactions and are not intended to reproduce a real ecosystem precisely.
