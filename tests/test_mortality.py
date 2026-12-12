
import unittest

from model import EcosystemModel
from agents import Sheep, Wolf


class TestMortality(unittest.TestCase):

    def setUp(self):
        """Create an empty ecosystem before each test."""

        self.model = EcosystemModel(
            initial_sheep=0,
            initial_wolves=0,
            rng=42
        )

    def place_animal(self, animal, position):
        """Place an animal at a specified position."""

        self.model.grid.place_agent(
            animal,
            position
        )

    # ==============================================
    # 1. ZERO-ENERGY DEATH
    # ==============================================

    def test_animal_with_zero_energy_dies(self):

        sheep = Sheep(self.model, "male", 0)
        wolf = Wolf(self.model, "female", 0)

        self.place_animal(sheep, (5, 5))
        self.place_animal(wolf, (10, 10))

        self.model._mortality_phase()

        self.assertNotIn(sheep, self.model.agents)
        self.assertNotIn(wolf, self.model.agents)

        self.assertEqual(self.model.count_sheep(), 0)
        self.assertEqual(self.model.count_wolves(), 0)

    # ==============================================
    # 2. NEGATIVE-ENERGY DEATH
    # ==============================================

    def test_animal_with_negative_energy_dies(self):

        sheep = Sheep(self.model, "female", -5)
        wolf = Wolf(self.model, "male", -1)

        self.place_animal(sheep, (5, 5))
        self.place_animal(wolf, (10, 10))

        self.model._mortality_phase()

        self.assertNotIn(sheep, self.model.agents)
        self.assertNotIn(wolf, self.model.agents)

    # ==============================================
    # 3. POSITIVE-ENERGY SURVIVAL
    # ==============================================

    def test_animal_with_positive_energy_survives(self):

        sheep = Sheep(self.model, "male", 0.5)
        wolf = Wolf(self.model, "female", 10)

        self.place_animal(sheep, (5, 5))
        self.place_animal(wolf, (10, 10))

        self.model._mortality_phase()

        # Both animals must remain alive.
        self.assertIn(sheep, self.model.agents)
        self.assertIn(wolf, self.model.agents)

        self.assertEqual(self.model.count_sheep(), 1)
        self.assertEqual(self.model.count_wolves(), 1)

    # ==============================================
    # 4. DEATH STATISTICS
    # ==============================================

    def test_death_statistics_are_recorded(self):

        sheep_a = Sheep(self.model, "male", 0)
        sheep_b = Sheep(self.model, "female", -2)

        wolf_a = Wolf(self.model, "male", 0)
        wolf_b = Wolf(self.model, "female", -3)

        self.place_animal(sheep_a, (1, 1))
        self.place_animal(sheep_b, (2, 2))

        self.place_animal(wolf_a, (3, 3))
        self.place_animal(wolf_b, (4, 4))

        self.model._mortality_phase()

        self.assertEqual(self.model.step_sheep_deaths, 2)
        self.assertEqual(self.model.step_wolf_deaths, 2)

    # ==============================================
    # 5. COMPLETE REMOVAL FROM GRID AND REGISTRY
    # ==============================================

    def test_dead_animals_are_removed_from_grid_and_registry(self):

        sheep = Sheep(self.model, "male", 0)
        wolf = Wolf(self.model, "female", -1)

        sheep_position = (5, 5)
        wolf_position = (10, 10)

        self.place_animal(sheep, sheep_position)
        self.place_animal(wolf, wolf_position)

        self.model._mortality_phase()

        # Verify removal from Mesa's agent registry.
        self.assertNotIn(sheep, self.model.agents)
        self.assertNotIn(wolf, self.model.agents)

        # Verify removal from the spatial grid.
        sheep_cell = self.model.grid.get_cell_list_contents(
            [sheep_position]
        )

        wolf_cell = self.model.grid.get_cell_list_contents(
            [wolf_position]
        )

        self.assertNotIn(sheep, sheep_cell)
        self.assertNotIn(wolf, wolf_cell)

        self.assertIsNone(sheep.pos)
        self.assertIsNone(wolf.pos)


# ==============================================
# RUN TESTS
# ==============================================

if __name__ == "__main__":

    unittest.main(verbosity=2)
