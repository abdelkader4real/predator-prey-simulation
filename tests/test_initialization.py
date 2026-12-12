
import unittest

from model import EcosystemModel
from agents import Sheep, Wolf


class TestInitialization(unittest.TestCase):

    def setUp(self):
        """
        Create a fresh ecosystem before every test.
        """

        self.model = EcosystemModel(rng=42)

    # ==============================================
    # 1. GRID INITIALIZATION
    # ==============================================

    def test_grid_dimensions(self):

        self.assertEqual(self.model.width, 40)
        self.assertEqual(self.model.height, 40)

        self.assertEqual(self.model.grid.width, 40)
        self.assertEqual(self.model.grid.height, 40)

    # ==============================================
    # 2. INITIAL POPULATIONS
    # ==============================================

    def test_initial_population_counts(self):

        self.assertEqual(self.model.count_sheep(), 180)
        self.assertEqual(self.model.count_wolves(), 36)

        self.assertEqual(len(self.model.agents), 216)

    # ==============================================
    # 3. GENDER DISTRIBUTION
    # ==============================================

    def test_initial_gender_distribution(self):

        sheep_males, sheep_females = (
            self.model.count_animals_by_gender("sheep")
        )

        wolf_males, wolf_females = (
            self.model.count_animals_by_gender("wolf")
        )

        self.assertEqual(sheep_males, 99)
        self.assertEqual(sheep_females, 81)

        self.assertEqual(wolf_males, 20)
        self.assertEqual(wolf_females, 16)

    # ==============================================
    # 4. INITIAL ENERGY RANGES
    # ==============================================

    def test_initial_energy_ranges(self):

        for animal in self.model.agents:

            if isinstance(animal, Sheep):

                self.assertGreaterEqual(animal.energy, 60)
                self.assertLessEqual(animal.energy, 80)

            elif isinstance(animal, Wolf):

                self.assertGreaterEqual(animal.energy, 50)
                self.assertLessEqual(animal.energy, 70)

    # ==============================================
    # 5. ANIMAL POSITIONS
    # ==============================================

    def test_all_animals_are_placed_inside_grid(self):

        for animal in self.model.agents:

            self.assertIsNotNone(animal.pos)

            x, y = animal.pos

            self.assertGreaterEqual(x, 0)
            self.assertLess(x, self.model.width)

            self.assertGreaterEqual(y, 0)
            self.assertLess(y, self.model.height)

            # Verify that the animal is present
            # in its assigned grid cell.
            animals_in_cell = (
                self.model.grid.get_cell_list_contents(
                    [animal.pos]
                )
            )

            self.assertIn(animal, animals_in_cell)

    # ==============================================
    # 6. GRASS INITIALIZATION
    # ==============================================

    def test_grass_initialization(self):

        # The grid must contain exactly 1600 grass cells.
        self.assertEqual(len(self.model.grass), 1600)

        expected_positions = {
            (x, y)
            for x in range(self.model.width)
            for y in range(self.model.height)
        }

        self.assertEqual(
            set(self.model.grass.keys()),
            expected_positions
        )

        # Every grass quantity must be between 0 and 10.
        for quantity in self.model.grass.values():

            self.assertGreaterEqual(quantity, 0)
            self.assertLessEqual(quantity, 10)

    # ==============================================
    # 7. INITIAL REPRODUCTION STATUS
    # ==============================================

    def test_initial_reproduction_status(self):

        for animal in self.model.agents:

            self.assertFalse(animal.has_reproduced)

    # ==============================================
    # 8. RANDOM SEED REPRODUCIBILITY
    # ==============================================

    def test_same_seed_produces_same_initial_state(self):

        model_a = EcosystemModel(rng=42)
        model_b = EcosystemModel(rng=42)

        def get_snapshot(model):

            return [
                (
                    animal.species,
                    animal.gender,
                    animal.energy,
                    animal.pos
                )
                for animal in model.agents
            ]

        self.assertEqual(
            get_snapshot(model_a),
            get_snapshot(model_b)
        )


# ==============================================
# RUN TESTS
# ==============================================

if __name__ == "__main__":

    unittest.main(verbosity=2)
