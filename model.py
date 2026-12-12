
import mesa
from mesa.space import MultiGrid

from agents import Sheep, Wolf


class EcosystemModel(mesa.Model):
    """
    Agent-based sheep-wolf ecosystem.

    Simulation phases:
    1. Simultaneous movement
    2. Hunting
    3. Hunting energy distribution
    4. Sheep feeding
    5. Reproduction
    6. Mortality
    7. Grass regeneration

    Data collection:
    - Population counts
    - Births and deaths
    - Number of sheep hunted
    - Average animal energy
    - Average grass quantity
    - Individual animal attributes
    """

    def __init__(
        self,
        width=40,
        height=40,
        initial_sheep=180,
        initial_wolves=36,
        grass_regrowth_rate=1.0,
        rng=None
    ):
        super().__init__(rng=rng)

        # ==============================================
        # 1. ENVIRONMENT CONFIGURATION
        # ==============================================

        if width <= 0 or height <= 0:
            raise ValueError("Grid dimensions must be positive.")

        if not isinstance(initial_sheep, int) or initial_sheep < 0:
            raise ValueError("Invalid initial sheep population.")

        if not isinstance(initial_wolves, int) or initial_wolves < 0:
            raise ValueError("Invalid initial wolf population.")

        self.width = width
        self.height = height

        self.grid = MultiGrid(
            width=self.width,
            height=self.height,
            torus=False
        )

        # ==============================================
        # 2. ENERGY CONFIGURATION
        # ==============================================

        self.max_energy = 100.0
        self.hunger_threshold = 40.0

        self.rest_probability = 0.20

        self.sheep_move_cost = 2.0
        self.wolf_move_cost = 3.0

        # ==============================================
        # 3. INITIAL ENERGY RANGES
        # ==============================================

        self.sheep_initial_energy_range = (60.0, 80.0)
        self.wolf_initial_energy_range = (50.0, 70.0)

        # ==============================================
        # 4. GRASS CONFIGURATION
        # ==============================================

        self.max_grass_capacity = 10.0
        self.grass_regrowth_rate = grass_regrowth_rate

        self.sheep_max_grass_intake = 4.0
        self.energy_per_grass_unit = 5.0

        # Initialize random grass quantities.
        self.grass = {
            (x, y): self.random.uniform(
                0.0,
                self.max_grass_capacity
            )
            for x in range(self.width)
            for y in range(self.height)
        }

        # ==============================================
        # 5. HUNTING CONFIGURATION
        # ==============================================

        self.wolf_energy_per_prey = 30.0
        self.wolf_hunting_cost = 4.0

        # ==============================================
        # 6. REPRODUCTION CONFIGURATION
        # ==============================================

        self.sheep_reproduction_threshold = 70.0
        self.wolf_reproduction_threshold = 85.0

        self.sheep_reproduction_probability = 0.30
        self.wolf_reproduction_probability = 0.20

        self.sheep_litter_sizes = (1, 2)
        self.wolf_litter_sizes = (4, 5, 6)

        self.sheep_offspring_energy = 20.0
        self.wolf_offspring_energy = 30.0

        self.initial_male_ratio = 0.55

        # ==============================================
        # 7. INITIAL POPULATIONS
        # ==============================================

        self.initial_sheep = initial_sheep
        self.initial_wolves = initial_wolves

        self._create_population(
            Sheep,
            initial_sheep,
            self.sheep_initial_energy_range
        )

        self._create_population(
            Wolf,
            initial_wolves,
            self.wolf_initial_energy_range
        )

        # ==============================================
        # 8. SIMULATION STATISTICS
        # ==============================================

        # Current simulation step.
        self.current_step = 0

        # Events occurring during the current step.
        self.step_sheep_births = 0
        self.step_wolf_births = 0

        self.step_sheep_hunted = 0

        self.step_sheep_deaths = 0
        self.step_wolf_deaths = 0

        # ==============================================
        # 9. DATA COLLECTOR
        # ==============================================

        self.datacollector = mesa.DataCollector(

            model_reporters={

                "Step": lambda m: m.current_step,

                "Sheep Population": self.count_sheep,
                "Wolf Population": self.count_wolves,

                "Total Population": lambda m: len(m.agents),

                "Sheep Births": "step_sheep_births",
                "Wolf Births": "step_wolf_births",

                "Sheep Hunted": "step_sheep_hunted",

                "Sheep Deaths": "step_sheep_deaths",
                "Wolf Deaths": "step_wolf_deaths",

                "Average Sheep Energy": self.average_sheep_energy,
                "Average Wolf Energy": self.average_wolf_energy,

                "Average Grass": self.average_grass_quantity

            },

            agent_reporters={

                "Species": "species",
                "Gender": "gender",
                "Energy": "energy",
                "Has Reproduced": "has_reproduced"

            }
        )

        # Record the initial ecosystem at step 0.
        self.datacollector.collect(self)

    # ==================================================
    # POPULATION INITIALIZATION
    # ==================================================

    def _create_population(
        self,
        agent_class,
        population_size,
        energy_range
    ):
        """
        Create and randomly distribute a species.

        Each animal receives:
        - Random gender assignment.
        - Species-specific initial energy.
        - Random grid position.
        """

        male_count = round(
            population_size * self.initial_male_ratio
        )

        female_count = population_size - male_count

        genders = (
            ["male"] * male_count
            + ["female"] * female_count
        )

        self.random.shuffle(genders)

        min_energy, max_energy = energy_range

        for gender in genders:

            energy = self.random.uniform(
                min_energy,
                max_energy
            )

            animal = agent_class(
                model=self,
                gender=gender,
                energy=energy
            )

            position = (
                self.random.randrange(self.width),
                self.random.randrange(self.height)
            )

            self.grid.place_agent(
                animal,
                position
            )

    # ==================================================
    # POPULATION INFORMATION
    # ==================================================

    def count_sheep(self):
        """Return the current sheep population."""

        return sum(
            isinstance(agent, Sheep)
            for agent in self.agents
        )

    def count_wolves(self):
        """Return the current wolf population."""

        return sum(
            isinstance(agent, Wolf)
            for agent in self.agents
        )

    def count_animals_by_gender(self, species):
        """Return male and female counts for a species."""

        animals = [
            agent
            for agent in self.agents
            if agent.species == species
        ]

        males = sum(
            animal.gender == "male"
            for animal in animals
        )

        females = sum(
            animal.gender == "female"
            for animal in animals
        )

        return males, females

    # ==================================================
    # ENERGY AND RESOURCE STATISTICS
    # ==================================================

    def average_sheep_energy(self):
        """Calculate average energy among living sheep."""

        sheep = [
            agent for agent in self.agents
            if isinstance(agent, Sheep)
        ]

        if not sheep:
            return 0.0

        return sum(
            animal.energy for animal in sheep
        ) / len(sheep)

    def average_wolf_energy(self):
        """Calculate average energy among living wolves."""

        wolves = [
            agent for agent in self.agents
            if isinstance(agent, Wolf)
        ]

        if not wolves:
            return 0.0

        return sum(
            animal.energy for animal in wolves
        ) / len(wolves)

    def average_grass_quantity(self):
        """Calculate average grass quantity across the grid."""

        if not self.grass:
            return 0.0

        return sum(
            self.grass.values()
        ) / len(self.grass)

    # ==================================================
    # MOVEMENT PHASE
    # ==================================================

    def _movement_phase(self):
        """
        Execute simultaneous animal movement.

        Phase 1: Collect all movement decisions.
        Phase 2: Execute all movements and deduct energy costs.
        """

        animals = list(self.agents)

        self.random.shuffle(animals)

        # PHASE 1: Collect all decisions.

        decisions = []

        for animal in animals:

            action, destination = animal.choose_action()

            decisions.append(
                (animal, action, destination)
            )

        # PHASE 2: Execute all decisions.

        for animal, action, destination in decisions:

            animal.execute_action(
                action,
                destination
            )

    # ==================================================
    # HUNTING ENERGY DISTRIBUTION
    # ==================================================

    def _distribute_hunting_energy(
        self,
        participating_wolves,
        energy_pool
    ):
        """
        Distribute prey energy equally among eligible wolves.

        Eligibility is checked after movement and hunting costs.

        Excess energy is redistributed among wolves
        that still have available energy capacity.

        Returns the undistributed energy.
        """

        remaining_energy = float(energy_pool)

        tolerance = 1e-9

        eligible_wolves = [
            wolf
            for wolf in participating_wolves
            if wolf.can_receive_hunting_energy()
        ]

        while remaining_energy > tolerance and eligible_wolves:

            share = remaining_energy / len(eligible_wolves)

            distributed_energy = 0.0

            remaining_eligible = []

            for wolf in eligible_wolves:

                received = wolf.receive_hunting_energy(share)

                distributed_energy += received

                if wolf.can_receive_hunting_energy():
                    remaining_eligible.append(wolf)

            remaining_energy -= distributed_energy

            if distributed_energy <= tolerance:
                break

            eligible_wolves = remaining_eligible

        return max(0.0, remaining_energy)

    # ==================================================
    # HUNTING PHASE
    # ==================================================

    def _hunting_phase(self):
        """
        Resolve hunting independently in every cell.

        Rules:
        - One sheep hunted per cell per step.
        - All wolves in the cell participate.
        - Every participating wolf pays 4 energy units.
        - Each hunted sheep provides 30 energy units.
        - Prey energy is distributed after movement and
          hunting costs.
        - Excess energy is redistributed.
        - Hunted sheep are removed.
        """

        animals_by_cell = {}

        for animal in list(self.agents):

            if animal.pos is None:
                continue

            animals_by_cell.setdefault(
                animal.pos,
                []
            ).append(animal)

        hunting_cells = list(animals_by_cell.items())

        self.random.shuffle(hunting_cells)

        for position, cell_animals in hunting_cells:

            sheep_in_cell = [
                agent for agent in cell_animals
                if isinstance(agent, Sheep)
            ]

            wolves_in_cell = [
                agent for agent in cell_animals
                if isinstance(agent, Wolf)
            ]

            if not sheep_in_cell or not wolves_in_cell:
                continue

            # Select one sheep randomly.
            hunted_sheep = self.random.choice(sheep_in_cell)

            # Deduct hunting cost from all participating wolves.
            for wolf in wolves_in_cell:

                wolf.pay_hunting_cost()

            # Distribute prey energy after all costs.
            self._distribute_hunting_energy(
                participating_wolves=wolves_in_cell,
                energy_pool=self.wolf_energy_per_prey
            )

            # Remove hunted sheep.
            self.grid.remove_agent(hunted_sheep)
            hunted_sheep.remove()

            # Record predation event.
            self.step_sheep_hunted += 1

    # ==================================================
    # FEEDING PHASE
    # ==================================================

    def _feeding_phase(self):
        """
        Resolve grass consumption for all sheep.

        Sheep compete for grass in the same cell
        using a randomized feeding order.
        """

        sheep_by_cell = {}

        for animal in list(self.agents):

            if isinstance(animal, Sheep) and animal.pos is not None:

                sheep_by_cell.setdefault(
                    animal.pos,
                    []
                ).append(animal)

        feeding_cells = list(sheep_by_cell.items())

        self.random.shuffle(feeding_cells)

        for position, sheep_in_cell in feeding_cells:

            self.random.shuffle(sheep_in_cell)

            for sheep in sheep_in_cell:

                sheep.feed()

    # ==================================================
    # REPRODUCTION: ONE PAIR
    # ==================================================

    def _attempt_reproduction_pair(
        self,
        male,
        female,
        agent_class,
        litter_sizes,
        reproduction_probability
    ):
        """
        Attempt reproduction between one eligible pair.

        Both parents must:
        - Be eligible for reproduction.
        - Meet their species-specific energy threshold.
        - Afford their equal energy contribution.
        - Retain at least 1 energy unit afterward.

        Returns True if reproduction succeeds.
        """

        if not male.can_reproduce or not female.can_reproduce:
            return False

        # Select litter size.
        litter_size = self.random.choice(litter_sizes)

        # Check whether both parents can afford the litter.
        if not male.can_afford_litter(litter_size):
            return False

        if not female.can_afford_litter(litter_size):
            return False

        # Apply reproduction probability.
        if self.random.random() >= reproduction_probability:
            return False

        # Determine offspring genders before deducting energy.
        offspring_genders = [
            male.offspring_gender(female)
            for _ in range(litter_size)
        ]

        # Deduct equal energy contributions.
        male.pay_reproduction_contribution(litter_size)
        female.pay_reproduction_contribution(litter_size)

        # Mark both parents as having reproduced.
        male.mark_reproduced()
        female.mark_reproduced()

        # Get valid neighboring cells.
        neighboring_cells = male.get_neighbors()

        # Fallback if no neighboring cells exist.
        if not neighboring_cells:
            neighboring_cells = [male.pos]

        # Create newborns.
        offspring_energy = male.offspring_energy

        for gender in offspring_genders:

            offspring = agent_class(
                model=self,
                gender=gender,
                energy=offspring_energy
            )

            birth_position = self.random.choice(
                neighboring_cells
            )

            self.grid.place_agent(
                offspring,
                birth_position
            )

        # Record the number of newborns.
        if agent_class is Sheep:
            self.step_sheep_births += litter_size

        elif agent_class is Wolf:
            self.step_wolf_births += litter_size

        return True

    # ==================================================
    # REPRODUCTION PHASE
    # ==================================================

    def _reproduction_phase(self):
        """
        Find and randomly pair eligible animals
        of the same species occupying the same cell.

        Each animal can participate in only one
        pairing attempt during this simulation step.
        """

        animals_by_cell = {}

        for animal in list(self.agents):

            if animal.pos is None:
                continue

            animals_by_cell.setdefault(
                animal.pos,
                []
            ).append(animal)

        reproduction_cells = list(animals_by_cell.items())

        self.random.shuffle(reproduction_cells)

        species_groups = [
            (
                Sheep,
                self.sheep_litter_sizes,
                self.sheep_reproduction_probability
            ),
            (
                Wolf,
                self.wolf_litter_sizes,
                self.wolf_reproduction_probability
            )
        ]

        for position, cell_animals in reproduction_cells:

            for agent_class, litter_sizes, probability in species_groups:

                species_animals = [
                    animal
                    for animal in cell_animals
                    if isinstance(animal, agent_class)
                    and animal.can_reproduce
                ]

                males = [
                    animal for animal in species_animals
                    if animal.gender == "male"
                ]

                females = [
                    animal for animal in species_animals
                    if animal.gender == "female"
                ]

                # Randomize pairing.
                self.random.shuffle(males)
                self.random.shuffle(females)

                # Create one-to-one pairs.
                for male, female in zip(males, females):

                    self._attempt_reproduction_pair(
                        male=male,
                        female=female,
                        agent_class=agent_class,
                        litter_sizes=litter_sizes,
                        reproduction_probability=probability
                    )

    # ==================================================
    # MORTALITY PHASE
    # ==================================================

    def _mortality_phase(self):
        """
        Remove animals whose final energy is zero or negative.

        Predation deaths are recorded separately from
        energy-based deaths.
        """

        animals = list(self.agents)

        for animal in animals:

            if animal.energy <= 0:

                if isinstance(animal, Sheep):
                    self.step_sheep_deaths += 1

                elif isinstance(animal, Wolf):
                    self.step_wolf_deaths += 1

                animal.remove_if_dead()

    # ==================================================
    # GRASS REGENERATION PHASE
    # ==================================================

    def _grass_regeneration_phase(self):
        """
        Regenerate grass in every cell.

        Regeneration is independent of cell occupancy.

        Grass cannot exceed maximum capacity.
        """

        for position in self.grass:

            current_grass = self.grass[position]

            new_grass = (
                current_grass
                + self.grass_regrowth_rate
            )

            self.grass[position] = min(
                new_grass,
                self.max_grass_capacity
            )

    # ==================================================
    # COMPLETE SIMULATION STEP
    # ==================================================

    def step(self):
        """
        Execute one complete ecosystem simulation step.

        Sequence:
        1. Movement.
        2. Hunting.
        3. Feeding.
        4. Reproduction.
        5. Mortality.
        6. Grass regeneration.
        7. Data collection.

        Newborns become active in the next simulation step.
        """

        # Reset event counters for this step.
        self.step_sheep_births = 0
        self.step_wolf_births = 0

        self.step_sheep_hunted = 0

        self.step_sheep_deaths = 0
        self.step_wolf_deaths = 0

        # 1. Simultaneous movement.
        self._movement_phase()

        # 2. Hunting and energy distribution.
        self._hunting_phase()

        # 3. Sheep feeding.
        self._feeding_phase()

        # 4. Reproduction.
        self._reproduction_phase()

        # 5. Mortality.
        self._mortality_phase()

        # 6. Grass regeneration.
        self._grass_regeneration_phase()

        # Advance our explicit simulation-step counter.
        self.current_step += 1

        # 7. Collect model and agent statistics.
        self.datacollector.collect(self)
