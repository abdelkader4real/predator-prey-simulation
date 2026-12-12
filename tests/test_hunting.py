
import unittest

from model import EcosystemModel
from agents import Sheep, Wolf


class TestHunting(unittest.TestCase):

    def setUp(self):
        """Create an empty ecosystem for each test."""

        self.model = EcosystemModel(
            initial_sheep=0,
            initial_wolves=0,
            rng=42
        )

    def place_animal(self, animal, position):
        """Place an animal at a specified grid position."""

        self.model.grid.place_agent(animal, position)

    # ==============================================
    # 1. SUCCESSFUL HUNTING
    # ==============================================

    def test_successful_hunting(self):

        wolf = Wolf(self.model, "male", 60)
        sheep = Sheep(self.model, "female", 50)

        position = (10, 10)

        self.place_animal(wolf, position)
        self.place_animal(sheep, position)

        self.model._hunting_phase()

        # The sheep must be removed.
        self.assertEqual(self.model.count_sheep(), 0)

        self.assertNotIn(sheep, self.model.agents)

        # Wolf pays 4 and receives 30.
        self.assertEqual(wolf.energy, 86)

        # One hunting event must be recorded.
        self.assertEqual(self.model.step_sheep_hunted, 1)

    # ==============================================
    # 2. HUNTING COST AND ENERGY REDISTRIBUTION
    # ==============================================

    def test_hunting_cost_and_energy_distribution(self):

        wolf_a = Wolf(self.model, "male", 96)
        wolf_b = Wolf(self.model, "female", 56)

        sheep = Sheep(self.model, "female", 50)

        position = (10, 10)

        for animal in [wolf_a, wolf_b, sheep]:
            self.place_animal(animal, position)

        self.model._hunting_phase()

        # Both wolves pay 4 energy units.
        # The 30 prey energy units are then distributed.
        # Excess energy is redistributed.

        self.assertAlmostEqual(wolf_a.energy, 100.0)
        self.assertAlmostEqual(wolf_b.energy, 74.0)

        self.assertLessEqual(wolf_a.energy, self.model.max_energy)
        self.assertLessEqual(wolf_b.energy, self.model.max_energy)

    # ==============================================
    # 3. ONLY ONE SHEEP HUNTED PER CELL
    # ==============================================

    def test_only_one_sheep_hunted_per_cell(self):

        wolf_a = Wolf(self.model, "male", 60)
        wolf_b = Wolf(self.model, "female", 60)

        sheep_a = Sheep(self.model, "male", 50)
        sheep_b = Sheep(self.model, "female", 50)

        position = (10, 10)

        for animal in [wolf_a, wolf_b, sheep_a, sheep_b]:
            self.place_animal(animal, position)

        self.model._hunting_phase()

        # Only one sheep should be removed.
        self.assertEqual(self.model.count_sheep(), 1)

        # Exactly one hunting event should be recorded.
        self.assertEqual(self.model.step_sheep_hunted, 1)

        # Both wolves participate in the hunting event.
        self.assertEqual(len(self.model.agents), 3)

    # ==============================================
    # 4. INDEPENDENT HUNTING IN DIFFERENT CELLS
    # ==============================================

    def test_hunting_occurs_independently_in_different_cells(self):

        wolf_a = Wolf(self.model, "male", 50)
        sheep_a = Sheep(self.model, "female", 50)

        wolf_b = Wolf(self.model, "female", 60)
        sheep_b = Sheep(self.model, "male", 50)

        position_a = (5, 5)
        position_b = (20, 20)

        self.place_animal(wolf_a, position_a)
        self.place_animal(sheep_a, position_a)

        self.place_animal(wolf_b, position_b)
        self.place_animal(sheep_b, position_b)

        self.model._hunting_phase()

        # Both hunting events should succeed.
        self.assertEqual(self.model.count_sheep(), 0)

        self.assertEqual(self.model.step_sheep_hunted, 2)

        # Each wolf pays 4 and receives 30.
        self.assertEqual(wolf_a.energy, 76)
        self.assertEqual(wolf_b.energy, 86)

    # ==============================================
    # 5. NO HUNTING WITHOUT BOTH SPECIES IN ONE CELL
    # ==============================================

    def test_no_hunting_when_animals_are_in_different_cells(self):

        wolf = Wolf(self.model, "male", 60)
        sheep = Sheep(self.model, "female", 50)

        self.place_animal(wolf, (5, 5))
        self.place_animal(sheep, (6, 6))

        self.model._hunting_phase()

        # Neither animal should be affected.
        self.assertEqual(self.model.count_sheep(), 1)

        self.assertEqual(wolf.energy, 60)
        self.assertEqual(sheep.energy, 50)

        self.assertEqual(self.model.step_sheep_hunted, 0)

    # ==============================================
    # 6. ENERGY MUST NOT EXCEED MAXIMUM CAPACITY
    # ==============================================

    def test_wolves_never_exceed_maximum_energy(self):

        wolves = [
            Wolf(self.model, "male", 99),
            Wolf(self.model, "female", 99),
            Wolf(self.model, "male", 99)
        ]

        sheep = Sheep(self.model, "female", 50)

        position = (10, 10)

        for animal in wolves:
            self.place_animal(animal, position)

        self.place_animal(sheep, position)

        self.model._hunting_phase()

        for wolf in wolves:

            self.assertLessEqual(
                wolf.energy,
                self.model.max_energy
            )

            self.assertEqual(wolf.energy, 100)

    # ==============================================
    # 7. FULL-ENERGY WOLF CAN BENEFIT AFTER COSTS
    # ==============================================

    def test_full_energy_wolf_can_receive_prey_energy(self):

        wolf = Wolf(self.model, "male", 100)
        sheep = Sheep(self.model, "female", 50)

        position = (10, 10)

        self.place_animal(wolf, position)
        self.place_animal(sheep, position)

        self.model._hunting_phase()

        # Hunting cost reduces energy to 96.
        # The wolf then receives 4 energy units.
        # Its final energy returns to 100.

        self.assertEqual(wolf.energy, 100)

        self.assertEqual(self.model.count_sheep(), 0)

    # ==============================================
    # RUN TESTS
    # ==============================================


if __name__ == "__main__":

    unittest.main(verbosity=2)
