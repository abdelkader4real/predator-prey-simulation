
import unittest

from model import EcosystemModel
from agents import Sheep, Wolf


class TestMortality(unittest.TestCase):

    def setUp(self):
        self.model = EcosystemModel(
            width=5,
            height=5,
            initial_sheep=0,
            initial_wolves=0,
            rng=42
        )

    def test_animal_with_zero_energy_dies(self):
        sheep = Sheep(self.model, "female", 0)
        self.model.grid.place_agent(sheep, (1, 1))

        self.model._mortality_phase()

        self.assertNotIn(sheep, self.model.agents)

    def test_animal_with_negative_energy_dies(self):
        sheep = Sheep(self.model, "female", 5)
        self.model.grid.place_agent(sheep, (1, 1))

        # Simulate energy becoming negative during the simulation.
        sheep.energy = -5

        self.model._mortality_phase()

        self.assertNotIn(sheep, self.model.agents)

    def test_animal_with_positive_energy_survives(self):
        sheep = Sheep(self.model, "female", 10)
        wolf = Wolf(self.model, "male", 20)

        self.model.grid.place_agent(sheep, (1, 1))
        self.model.grid.place_agent(wolf, (2, 2))

        self.model._mortality_phase()

        self.assertIn(sheep, self.model.agents)
        self.assertIn(wolf, self.model.agents)

    def test_death_statistics_are_recorded(self):
        sheep_a = Sheep(self.model, "male", 0)
        sheep_b = Sheep(self.model, "female", 5)
        wolf_a = Wolf(self.model, "male", 0)
        wolf_b = Wolf(self.model, "female", 5)

        self.model.grid.place_agent(sheep_a, (0, 0))
        self.model.grid.place_agent(sheep_b, (1, 1))
        self.model.grid.place_agent(wolf_a, (2, 2))
        self.model.grid.place_agent(wolf_b, (3, 3))

        # Simulate negative energy for the second sheep and wolf.
        sheep_b.energy = -2
        wolf_b.energy = -1

        self.model._mortality_phase()

        self.assertEqual(self.model.step_sheep_deaths, 2)
        self.assertEqual(self.model.step_wolf_deaths, 2)

    def test_dead_animals_are_removed_from_grid_and_registry(self):
        sheep = Sheep(self.model, "female", 0)
        wolf = Wolf(self.model, "female", 5)

        self.model.grid.place_agent(sheep, (1, 1))
        self.model.grid.place_agent(wolf, (2, 2))

        wolf.energy = -1

        self.model._mortality_phase()

        self.assertNotIn(sheep, self.model.agents)
        self.assertNotIn(wolf, self.model.agents)

        self.assertIsNone(sheep.pos)
        self.assertIsNone(wolf.pos)


if __name__ == "__main__":
    unittest.main()

