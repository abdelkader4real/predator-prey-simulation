
import unittest

from model import EcosystemModel
from agents import Sheep, Wolf


class TestFeeding(unittest.TestCase):

    def setUp(self):
        """Create an empty ecosystem before every test."""

        self.model = EcosystemModel(
            initial_sheep=0,
            initial_wolves=0,
            rng=42
        )

        self.position = (10, 10)

    def place_animal(self, animal):
        """Place an animal in the test cell."""

        self.model.grid.place_agent(
            animal,
            self.position
        )

    # ==============================================
    # 1. GRASS DEMAND
    # ==============================================

    def test_grass_demand_depends_on_energy(self):

        sheep_a = Sheep(self.model, "male", 40)
        sheep_b = Sheep(self.model, "female", 80)

        # Demand at 40 energy:
        # 4 * ((100 - 40) / 100) = 2.4

        self.assertAlmostEqual(
            sheep_a.grass_demand(),
            2.4
        )

        # Demand at 80 energy:
        # 4 * ((100 - 80) / 100) = 0.8

        self.assertAlmostEqual(
            sheep_b.grass_demand(),
            0.8
        )

    # ==============================================
    # 2. NORMAL FEEDING
    # ==============================================

    def test_normal_grass_consumption(self):

        sheep = Sheep(self.model, "male", 40)

        self.place_animal(sheep)

        self.model.grass[self.position] = 10.0

        consumed = sheep.feed()

        # Sheep demands and consumes 2.4 grass units.
        self.assertAlmostEqual(consumed, 2.4)

        # Each grass unit provides 5 energy.
        self.assertAlmostEqual(sheep.energy, 52.0)

        # Remaining grass.
        self.assertAlmostEqual(
            self.model.grass[self.position],
            7.6
        )

    # ==============================================
    # 3. PARTIAL GRASS CONSUMPTION
    # ==============================================

    def test_partial_grass_consumption(self):

        sheep = Sheep(self.model, "female", 40)

        self.place_animal(sheep)

        # Sheep demands 2.4, but only 1 is available.
        self.model.grass[self.position] = 1.0

        consumed = sheep.feed()

        # Sheep consumes only the available quantity.
        self.assertAlmostEqual(consumed, 1.0)

        # Energy gain = 1 * 5 = 5.
        self.assertAlmostEqual(sheep.energy, 45.0)

        # Grass is completely depleted.
        self.assertAlmostEqual(
            self.model.grass[self.position],
            0.0
        )

    # ==============================================
    # 4. COMPETITION BETWEEN SHEEP
    # ==============================================

    def test_sheep_compete_for_available_grass(self):

        sheep_a = Sheep(self.model, "male", 40)
        sheep_b = Sheep(self.model, "female", 40)

        self.place_animal(sheep_a)
        self.place_animal(sheep_b)

        # Only 3 grass units are available.
        self.model.grass[self.position] = 3.0

        # Execute the model's feeding phase.
        self.model._feeding_phase()

        # Both sheep initially demand 2.4 units.
        #
        # First sheep:
        # Consumes 2.4 and gains 12 energy.
        #
        # Second sheep:
        # Consumes remaining 0.6 and gains 3 energy.
        #
        # Randomized order means either sheep
        # may receive the larger share.

        final_energies = sorted([
            sheep_a.energy,
            sheep_b.energy
        ])

        self.assertAlmostEqual(final_energies[0], 43.0)
        self.assertAlmostEqual(final_energies[1], 52.0)

        # All available grass must be consumed.
        self.assertAlmostEqual(
            self.model.grass[self.position],
            0.0
        )

        # Total energy gain must equal 15.
        total_gain = (
            sheep_a.energy + sheep_b.energy - 80.0
        )

        self.assertAlmostEqual(total_gain, 15.0)

    # ==============================================
    # 5. SHEEP AT MAXIMUM ENERGY
    # ==============================================

    def test_full_energy_sheep_does_not_feed(self):

        sheep = Sheep(self.model, "male", 100)

        self.place_animal(sheep)

        self.model.grass[self.position] = 5.0

        consumed = sheep.feed()

        self.assertEqual(consumed, 0.0)

        self.assertEqual(sheep.energy, 100.0)

        self.assertEqual(
            self.model.grass[self.position],
            5.0
        )

    # ==============================================
    # 6. NO GRASS AVAILABLE
    # ==============================================

    def test_sheep_cannot_feed_without_grass(self):

        sheep = Sheep(self.model, "female", 40)

        self.place_animal(sheep)

        self.model.grass[self.position] = 0.0

        consumed = sheep.feed()

        self.assertEqual(consumed, 0.0)

        self.assertEqual(sheep.energy, 40.0)

        self.assertEqual(
            self.model.grass[self.position],
            0.0
        )

    # ==============================================
    # 7. WOLVES DO NOT CONSUME GRASS
    # ==============================================

    def test_wolves_do_not_consume_grass(self):

        wolf = Wolf(self.model, "male", 40)

        self.place_animal(wolf)

        self.model.grass[self.position] = 5.0

        # Execute the complete feeding phase.
        self.model._feeding_phase()

        # Wolf energy must remain unchanged.
        self.assertEqual(wolf.energy, 40.0)

        # Grass must remain untouched.
        self.assertEqual(
            self.model.grass[self.position],
            5.0
        )


# ==============================================
# RUN TESTS
# ==============================================

if __name__ == "__main__":

    unittest.main(verbosity=2)
