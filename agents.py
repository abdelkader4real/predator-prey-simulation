
import math
import mesa


class Animal(mesa.Agent):
    """
    Parent class containing attributes and behaviours
    shared by sheep and wolves.
    """

    species = "animal"

    def __init__(self, model, gender, energy):
        super().__init__(model)

        # Validate gender
        if gender not in ("male", "female"):
            raise ValueError("Gender must be 'male' or 'female'.")

        # Validate initial energy
        energy = float(energy)

        if not math.isfinite(energy):
            raise ValueError("Energy must be a finite number.")

        if not 0 <= energy <= model.max_energy:
            raise ValueError("Initial energy must be between 0 and max_energy.")

        # Animal attributes
        self.gender = gender
        self.energy = energy
        self.has_reproduced = False

    # --------------------------------------------------
    # COMMON ENERGY PROPERTIES
    # --------------------------------------------------

    @property
    def max_energy(self):
        return float(self.model.max_energy)

    @property
    def is_hungry(self):
        return self.energy < self.model.hunger_threshold

    def change_energy(self, amount):
        """
        Change energy without allowing it to exceed maximum capacity.

        Negative energy is temporarily allowed because death is
        checked at the end of the simulation step.
        """
        amount = float(amount)

        if not math.isfinite(amount):
            raise ValueError("Energy change must be finite.")

        self.energy = min(
            self.energy + amount,
            self.max_energy
        )

    def receive_energy(self, amount):
        """
        Receive energy without exceeding maximum capacity.

        Returns the actual amount of energy received.
        """
        amount = float(amount)

        if amount < 0 or not math.isfinite(amount):
            raise ValueError("Received energy must be non-negative and finite.")

        previous_energy = self.energy
        self.change_energy(amount)

        return self.energy - previous_energy

    # --------------------------------------------------
    # MOVEMENT DECISIONS
    # --------------------------------------------------

    def get_neighbors(self):
        """
        Return the valid Moore neighbors (8 surrounding cells).

        The current cell is excluded.
        """
        if self.pos is None:
            return []

        return list(
            self.model.grid.get_neighborhood(
                self.pos,
                moore=True,
                include_center=False
            )
        )

    def get_target_cells(self):
        """
        To be specialized by Sheep and Wolf.

        Returns neighboring cells containing the species-specific
        food source.
        """
        return []

    def choose_random_destination(self):
        """
        Select one random valid neighboring cell.
        """
        neighbors = self.get_neighbors()

        if not neighbors:
            return None

        return self.model.random.choice(neighbors)

    def choose_action(self):
        """
        Decide whether to move toward food/prey, move randomly,
        or rest.

        Returns:
            ("move", destination)
            ("rest", None)
        """

        # Hungry animals prioritize searching for food/prey.
        if self.is_hungry:

            target_cells = self.get_target_cells()

            if target_cells:
                destination = self.model.random.choice(target_cells)
            else:
                destination = self.choose_random_destination()

            if destination is None:
                return "rest", None

            return "move", destination

        # Non-hungry animals may rest.
        if self.model.random.random() < self.model.rest_probability:
            return "rest", None

        # Otherwise, move randomly.
        destination = self.choose_random_destination()

        if destination is None:
            return "rest", None

        return "move", destination

    def execute_action(self, action, destination=None):
        """
        Execute a previously selected movement decision.

        The model must collect all decisions BEFORE executing
        any movement to preserve simultaneous movement.
        """

        if action == "rest":
            return

        if action != "move":
            raise ValueError(f"Unknown movement action: {action}")

        if destination is None:
            return

        # Move the animal to its selected destination.
        self.model.grid.move_agent(self, destination)

        # Deduct the species-specific movement cost.
        self.change_energy(-self.movement_cost)

    @property
    def movement_cost(self):
        raise NotImplementedError(
            "Each species must define its own movement cost."
        )

    # --------------------------------------------------
    # REPRODUCTION
    # --------------------------------------------------

    @property
    def reproduction_threshold(self):
        raise NotImplementedError

    @property
    def offspring_energy(self):
        raise NotImplementedError

    @property
    def can_reproduce(self):
        """
        Check whether the animal is eligible for reproduction.

        Successful lifetime reproduction is limited to once.
        """
        return (
            not self.has_reproduced
            and self.energy >= self.reproduction_threshold
        )

    def reproduction_contribution(self, litter_size):
        """
        Calculate the equal energy contribution required
        from this parent.
        """
        if not isinstance(litter_size, int) or litter_size < 1:
            raise ValueError("Litter size must be a positive integer.")

        total_energy = litter_size * self.offspring_energy

        return total_energy / 2

    def can_afford_litter(self, litter_size):
        """
        Check whether the parent can contribute its share
        and retain at least 1 energy unit.
        """
        contribution = self.reproduction_contribution(litter_size)

        return self.energy - contribution >= 1.0 - 1e-9

    def pay_reproduction_contribution(self, litter_size):
        """
        Deduct the parent's contribution after the model
        has confirmed that both parents can afford reproduction.
        """
        if not self.can_afford_litter(litter_size):
            raise ValueError("Parent cannot afford this litter.")

        contribution = self.reproduction_contribution(litter_size)

        self.change_energy(-contribution)

    def mark_reproduced(self):
        """
        Mark the animal after successful reproduction.
        """
        self.has_reproduced = True

    def offspring_gender(self, partner):
        """
        Determine one offspring's gender.

        Higher-energy parent's gender is inherited.

        If both parents have equal energy, gender is selected
        independently and randomly for each offspring.

        Call this BEFORE deducting parental energy contributions.
        """

        if self.energy > partner.energy:
            return self.gender

        if partner.energy > self.energy:
            return partner.gender

        return self.model.random.choice(
            ["male", "female"]
        )

    # --------------------------------------------------
    # MORTALITY
    # --------------------------------------------------

    def remove_if_dead(self):
        """
        Remove the animal if its final energy is zero or negative.

        This method must be called during the mortality phase,
        after feeding, hunting and reproduction.
        """
        if self.energy <= 0:

            # Remove from the spatial grid.
            if self.pos is not None:
                self.model.grid.remove_agent(self)

            # Remove from Mesa's agent registry.
            self.remove()

            return True

        return False


# ======================================================
# SHEEP CLASS
# ======================================================

class Sheep(Animal):
    """
    Represents a sheep.

    Sheep:
    - Search for grass when hungry.
    - Move randomly when no grass is detected.
    - Rest with a predefined probability when not hungry.
    - Consume grass according to their energy deficit.
    """

    species = "sheep"

    @property
    def movement_cost(self):
        return float(self.model.sheep_move_cost)

    @property
    def reproduction_threshold(self):
        return float(self.model.sheep_reproduction_threshold)

    @property
    def offspring_energy(self):
        return float(self.model.sheep_offspring_energy)

    # --------------------------------------------------
    # GRASS DETECTION
    # --------------------------------------------------

    def get_target_cells(self):
        """
        Find neighboring cells containing any positive
        quantity of grass.

        The sheep does not evaluate whether the quantity
        is sufficient to satisfy its complete demand.
        """
        target_cells = []

        for cell in self.get_neighbors():

            grass_quantity = self.model.grass.get(cell, 0.0)

            if grass_quantity > 0:
                target_cells.append(cell)

        return target_cells

    # --------------------------------------------------
    # GRASS CONSUMPTION
    # --------------------------------------------------

    def grass_demand(self):
        """
        Calculate grass demand according to the sheep's
        current energy level.

        Demand = maximum intake * energy deficit ratio.
        """

        if self.energy >= self.max_energy:
            return 0.0

        maximum_intake = float(
            self.model.sheep_max_grass_intake
        )

        energy_deficit_ratio = (
            self.max_energy - self.energy
        ) / self.max_energy

        # Keep demand between 0 and maximum intake.
        energy_deficit_ratio = max(
            0.0,
            min(1.0, energy_deficit_ratio)
        )

        return maximum_intake * energy_deficit_ratio

    def feed(self):
        """
        Consume available grass in the current cell.

        Partial consumption is allowed.

        Returns the quantity of grass consumed.

        The model should randomize the order in which
        sheep call this method when several occupy one cell.
        """

        # Sheep cannot benefit from grass at full energy.
        if self.energy >= self.max_energy:
            return 0.0

        if self.pos is None:
            return 0.0

        available_grass = float(
            self.model.grass.get(self.pos, 0.0)
        )

        if available_grass <= 0:
            return 0.0

        # Calculate the requested grass quantity.
        demand = self.grass_demand()

        # Consume the available quantity or the full demand,
        # whichever is smaller.
        consumed = min(demand, available_grass)

        if consumed <= 0:
            return 0.0

        # Update the grass resource.
        self.model.grass[self.pos] = max(
            0.0,
            available_grass - consumed
        )

        # Convert consumed grass into energy.
        energy_gain = (
            consumed * self.model.energy_per_grass_unit
        )

        self.receive_energy(energy_gain)

        return consumed


# ======================================================
# WOLF CLASS
# ======================================================

class Wolf(Animal):
    """
    Represents a wolf.

    Wolves:
    - Search for sheep when hungry.
    - Move randomly when no prey is detected.
    - Rest with a predefined probability when not hungry.
    - Participate in opportunistic hunts.
    - Pay the hunting cost.
    - Can receive energy from hunted sheep.
    """

    species = "wolf"

    @property
    def movement_cost(self):
        return float(self.model.wolf_move_cost)

    @property
    def reproduction_threshold(self):
        return float(self.model.wolf_reproduction_threshold)

    @property
    def offspring_energy(self):
        return float(self.model.wolf_offspring_energy)

    # --------------------------------------------------
    # PREY DETECTION
    # --------------------------------------------------

    def get_target_cells(self):
        """
        Find neighboring cells containing at least one sheep.

        The wolf selects a cell randomly instead of selecting
        an individual sheep or evaluating prey quantity.
        """

        target_cells = []

        for cell in self.get_neighbors():

            agents_in_cell = (
                self.model.grid.get_cell_list_contents([cell])
            )

            sheep_present = any(
                isinstance(agent, Sheep)
                for agent in agents_in_cell
            )

            if sheep_present:
                target_cells.append(cell)

        return target_cells

    # --------------------------------------------------
    # HUNTING
    # --------------------------------------------------

    def pay_hunting_cost(self):
        """
        Deduct hunting energy cost.

        This is called for every participating wolf
        during a successful hunting event.

        IMPORTANT:
        Hunting energy eligibility must be checked AFTER
        movement and hunting costs have been deducted.
        """
        self.change_energy(
            -float(self.model.wolf_hunting_cost)
        )

    def can_receive_hunting_energy(self):
        """
        Check whether the wolf has available energy capacity.

        This must be evaluated AFTER movement and hunting costs.
        """
        return self.energy < self.max_energy

    def receive_hunting_energy(self, amount):
        """
        Receive energy from prey without exceeding
        maximum energy capacity.

        Returns the actual energy accepted.

        The model is responsible for redistributing
        any energy that the wolf cannot accept.
        """
        return self.receive_energy(amount)
