import unittest

from model import EcosystemModel


class TestGrassRegeneration(unittest.TestCase):

    def setUp(self):
        self.model = EcosystemModel(
            width=2,
            height=2,
            initial_sheep=0,
            initial_wolves=0,
            rng=42
        )

    def test_empty_cell_grass_regenerates(self):
        self.model.grass[(0, 0)] = 0

        self.model._grass_regeneration_phase()

        self.assertEqual(self.model.grass[(0, 0)], 1)

    def test_grass_increases_by_one(self):
        self.model.grass[(0, 0)] = 5

        self.model._grass_regeneration_phase()

        self.assertEqual(self.model.grass[(0, 0)], 6)

    def test_grass_does_not_exceed_maximum(self):
        self.model.grass[(0, 0)] = 10

        self.model._grass_regeneration_phase()

        self.assertEqual(self.model.grass[(0, 0)], 10)

    def test_every_cell_regenerates(self):
        for position in self.model.grass:
            self.model.grass[position] = 3

        self.model._grass_regeneration_phase()

        for position in self.model.grass:
            self.assertEqual(self.model.grass[position], 4)


if __name__ == "__main__":
    unittest.main()
