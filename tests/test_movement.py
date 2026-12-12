
import unittest
from unittest.mock import patch

from model import EcosystemModel
from agents import Sheep, Wolf


class TestMovement(unittest.TestCase):

    def setUp(self):
        """Create an empty ecosystem for each test."""

        self.model = EcosystemModel(
            initial_sheep=0,
            initial_wolves=0,
            rng=42
        )

    def place_animal(self, animal, position):
        """Place an animal at a specified position."""

        self.model.grid.place_agent(animal, position)

    # ==============================================
    # 1. SHEEP MOVEMENT
    # ==============================================

    def test_sheep_movement_and_energy_cost(self):

        sheep = Sheep(self.model, "male", 70)

        self.place_animal(sheep, (5, 5))

        destination = (6, 5)

        # Force the sheep to move to a known destination.
        with patch.object(
            sheep,
            "choose_action",
            return_value=("move", destination)
        ):
            self.model._movement_phase()

        # Verify the new position.
        self.assertEqual(sheep.pos, destination)

        # Sheep movement cost is 2.
        self.assertEqual(sheep.energy, 68)

    # ==============================================
    # 2. WOLF MOVEMENT
    # ==============================================

    def test_wolf_movement_and_energy_cost(self):

        wolf = Wolf(self.model, "female", 70)

        self.place_animal(wolf, (10, 10))

        destination = (10, 11)

        # Force the wolf to move.
        with patch.object(
            wolf,
            "choose_action",
            return_value=("move", destination)
        ):
            self.model._movement_phase()

        # Verify movement.
        self.assertEqual(wolf.pos, destination)

        # Wolf movement cost is 3.
        self.assertEqual(wolf.energy, 67)

    # ==============================================
    # 3. RESTING
    # ==============================================

    def test_resting_does_not_cost_energy(self):

        sheep = Sheep(self.model, "female", 70)
        wolf = Wolf(self.model, "male", 60)

        sheep_position = (5, 5)
        wolf_position = (10, 10)

        self.place_animal(sheep, sheep_position)
        self.place_animal(wolf, wolf_position)

        # Force both animals to rest.
        with (
            patch.object(
                sheep,
                "choose_action",
                return_value=("rest", None)
            ),
            patch.object(
                wolf,
                "choose_action",
                return_value=("rest", None)
            )
        ):
            self.model._movement_phase()

        # Neither animal should move.
        self.assertEqual(sheep.pos, sheep_position)
        self.assertEqual(wolf.pos, wolf_position)

        # Neither animal should lose energy.
        self.assertEqual(sheep.energy, 70)
        self.assertEqual(wolf.energy, 60)

    # ==============================================
    # 4. BOUNDARY BEHAVIOUR
    # ==============================================

    def test_animals_cannot_move_outside_grid(self):

        sheep = Sheep(self.model, "male", 70)

        # Place sheep in the bottom-left corner.
        self.place_animal(sheep, (0, 0))

        neighbors = sheep.get_neighbors()

        # Expected Moore neighborhood at (0, 0).
        expected_neighbors = {
            (0, 1),
            (1, 0),
            (1, 1)
        }

        self.assertEqual(
            set(neighbors),
            expected_neighbors
        )

        # Every neighboring cell must be inside the grid.
        for x, y in neighbors:

            self.assertGreaterEqual(x, 0)
            self.assertLess(x, self.model.width)

            self.assertGreaterEqual(y, 0)
            self.assertLess(y, self.model.height)

    # ==============================================
    # 5. SIMULTANEOUS MOVEMENT DECISIONS
    # ==============================================

    def test_all_decisions_are_collected_before_movement(self):

        sheep = Sheep(self.model, "male", 70)
        wolf = Wolf(self.model, "female", 70)

        sheep_initial_position = (5, 5)
        wolf_initial_position = (6, 5)

        self.place_animal(sheep, sheep_initial_position)
        self.place_animal(wolf, wolf_initial_position)

        # These functions verify that neither animal has
        # moved while movement decisions are being collected.

        def sheep_decision():

            self.assertEqual(
                sheep.pos,
                sheep_initial_position
            )

            self.assertEqual(
                wolf.pos,
                wolf_initial_position
            )

            return "move", (5, 6)

        def wolf_decision():

            self.assertEqual(
                sheep.pos,
                sheep_initial_position
            )

            self.assertEqual(
                wolf.pos,
                wolf_initial_position
            )

            return "move", (6, 6)

        with (
            patch.object(
                sheep,
                "choose_action",
                side_effect=sheep_decision
            ),
            patch.object(
                wolf,
                "choose_action",
                side_effect=wolf_decision
            )
        ):
            self.model._movement_phase()

        # Verify that both movements were eventually executed.
        self.assertEqual(sheep.pos, (5, 6))
        self.assertEqual(wolf.pos, (6, 6))

    # ==============================================
    # RUN TESTS
    # ==============================================


if __name__ == "__main__":

    unittest.main(verbosity=2)
