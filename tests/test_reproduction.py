
import unittest

from model import EcosystemModel
from agents import Sheep, Wolf


class TestReproduction(unittest.TestCase):

    def setUp(self):
        """Create an empty ecosystem before every test."""

        self.model = EcosystemModel(
            initial_sheep=0,
            initial_wolves=0,
            rng=42
        )

        self.position = (10, 10)

    def place_animal(self, animal, position=None):
        """Place an animal in the grid."""

        if position is None:
            position = self.position

        self.model.grid.place_agent(
            animal,
            position
        )

    # ==============================================
    # 1. SHEEP REPRODUCTION
    # ==============================================

    def test_successful_sheep_reproduction(self):

        male = Sheep(self.model, "male", 90)
        female = Sheep(self.model, "female", 80)

        self.place_animal(male)
        self.place_animal(female)

        # Force deterministic reproduction.
        self.model.sheep_reproduction_probability = 1.0
        self.model.sheep_litter_sizes = (2,)

        neighboring_cells = set(male.get_neighbors())

        self.model._reproduction_phase()

        offspring = [
            animal for animal in self.model.agents
            if isinstance(animal, Sheep)
            and animal not in (male, female)
        ]

        # Exactly two lambs should be created.
        self.assertEqual(len(offspring), 2)

        # Each newborn receives 20 energy units.
        for child in offspring:
            self.assertEqual(child.energy, 20)

        # The higher-energy parent is male.
        for child in offspring:
            self.assertEqual(child.gender, "male")

        # Each parent contributes 20 energy units.
        self.assertEqual(male.energy, 70)
        self.assertEqual(female.energy, 60)

        # Both parents are marked as having reproduced.
        self.assertTrue(male.has_reproduced)
        self.assertTrue(female.has_reproduced)

        # Offspring are placed in neighboring cells.
        for child in offspring:
            self.assertIn(child.pos, neighboring_cells)

        # Birth statistics are updated.
        self.assertEqual(self.model.step_sheep_births, 2)

        self.assertEqual(self.model.count_sheep(), 4)

    # ==============================================
    # 2. WOLF REPRODUCTION
    # ==============================================

    def test_successful_wolf_reproduction(self):

        male = Wolf(self.model, "male", 100)
        female = Wolf(self.model, "female", 100)

        self.place_animal(male)
        self.place_animal(female)

        self.model.wolf_reproduction_probability = 1.0
        self.model.wolf_litter_sizes = (4,)

        self.model._reproduction_phase()

        offspring = [
            animal for animal in self.model.agents
            if isinstance(animal, Wolf)
            and animal not in (male, female)
        ]

        # Four pups should be created.
        self.assertEqual(len(offspring), 4)

        # Each newborn receives 30 energy units.
        for child in offspring:
            self.assertEqual(child.energy, 30)

        # Equal-energy parents produce randomly
        # selected genders.
        for child in offspring:
            self.assertIn(child.gender, ("male", "female"))

        # Each parent contributes 60 energy units.
        self.assertEqual(male.energy, 40)
        self.assertEqual(female.energy, 40)

        self.assertTrue(male.has_reproduced)
        self.assertTrue(female.has_reproduced)

        self.assertEqual(self.model.step_wolf_births, 4)
        self.assertEqual(self.model.count_wolves(), 6)

    # ==============================================
    # 3. HIGHER-ENERGY FEMALE INHERITANCE
    # ==============================================

    def test_higher_energy_female_parent_passes_gender(self):

        male = Sheep(self.model, "male", 80)
        female = Sheep(self.model, "female", 90)

        self.place_animal(male)
        self.place_animal(female)

        self.model.sheep_reproduction_probability = 1.0
        self.model.sheep_litter_sizes = (1,)

        self.model._reproduction_phase()

        offspring = [
            animal for animal in self.model.agents
            if isinstance(animal, Sheep)
            and animal not in (male, female)
        ]

        self.assertEqual(len(offspring), 1)

        # The female parent has higher energy.
        self.assertEqual(offspring[0].gender, "female")

    # ==============================================
    # 4. PARENTS MUST MEET ENERGY THRESHOLDS
    # ==============================================

    def test_both_parents_must_meet_energy_threshold(self):

        male = Sheep(self.model, "male", 90)
        female = Sheep(self.model, "female", 69)

        self.place_animal(male)
        self.place_animal(female)

        self.model.sheep_reproduction_probability = 1.0
        self.model.sheep_litter_sizes = (2,)

        self.model._reproduction_phase()

        # Female is below the threshold of 70.
        self.assertEqual(self.model.count_sheep(), 2)

        # Neither parent should lose energy.
        self.assertEqual(male.energy, 90)
        self.assertEqual(female.energy, 69)

        # Neither should be marked as reproduced.
        self.assertFalse(male.has_reproduced)
        self.assertFalse(female.has_reproduced)

    # ==============================================
    # 5. PARENTS MUST AFFORD REPRODUCTION
    # ==============================================

    def test_reproduction_cancelled_if_unaffordable(self):

        male = Wolf(self.model, "male", 90)
        female = Wolf(self.model, "female", 90)

        self.place_animal(male)
        self.place_animal(female)

        self.model.wolf_reproduction_probability = 1.0
        self.model.wolf_litter_sizes = (6,)

        self.model._reproduction_phase()

        # Each parent must contribute 90 energy.
        # Both would be left with zero energy.
        self.assertEqual(self.model.count_wolves(), 2)

        self.assertEqual(male.energy, 90)
        self.assertEqual(female.energy, 90)

        self.assertFalse(male.has_reproduced)
        self.assertFalse(female.has_reproduced)

    # ==============================================
    # 6. REPRODUCTION PROBABILITY
    # ==============================================

    def test_failed_reproduction_probability(self):

        male = Sheep(self.model, "male", 90)
        female = Sheep(self.model, "female", 90)

        self.place_animal(male)
        self.place_animal(female)

        self.model.sheep_reproduction_probability = 0.0
        self.model.sheep_litter_sizes = (2,)

        self.model._reproduction_phase()

        # Reproduction must fail.
        self.assertEqual(self.model.count_sheep(), 2)

        # No energy should be deducted.
        self.assertEqual(male.energy, 90)
        self.assertEqual(female.energy, 90)

        self.assertFalse(male.has_reproduced)
        self.assertFalse(female.has_reproduced)

        self.assertEqual(self.model.step_sheep_births, 0)

    # ==============================================
    # 7. PARENTS MUST OCCUPY THE SAME CELL
    # ==============================================

    def test_parents_must_be_in_same_cell(self):

        male = Sheep(self.model, "male", 90)
        female = Sheep(self.model, "female", 90)

        self.place_animal(male, (5, 5))
        self.place_animal(female, (6, 6))

        self.model.sheep_reproduction_probability = 1.0

        self.model._reproduction_phase()

        self.assertEqual(self.model.count_sheep(), 2)

        self.assertFalse(male.has_reproduced)
        self.assertFalse(female.has_reproduced)

    # ==============================================
    # 8. MALE-FEMALE PAIR REQUIREMENT
    # ==============================================

    def test_same_gender_animals_cannot_reproduce(self):

        male_a = Sheep(self.model, "male", 90)
        male_b = Sheep(self.model, "male", 90)

        self.place_animal(male_a)
        self.place_animal(male_b)

        self.model.sheep_reproduction_probability = 1.0

        self.model._reproduction_phase()

        self.assertEqual(self.model.count_sheep(), 2)

        self.assertFalse(male_a.has_reproduced)
        self.assertFalse(male_b.has_reproduced)

    # ==============================================
    # 9. ONCE-PER-LIFETIME REPRODUCTION
    # ==============================================

    def test_parents_cannot_reproduce_twice(self):

        male = Sheep(self.model, "male", 90)
        female = Sheep(self.model, "female", 90)

        self.place_animal(male)
        self.place_animal(female)

        self.model.sheep_reproduction_probability = 1.0
        self.model.sheep_litter_sizes = (2,)

        self.model._reproduction_phase()

        self.assertEqual(self.model.count_sheep(), 4)

        # Try another reproduction phase.
        self.model._reproduction_phase()

        # The same parents cannot reproduce again.
        self.assertEqual(self.model.count_sheep(), 4)

        self.assertEqual(self.model.step_sheep_births, 2)

    # ==============================================
    # 10. ONE PAIRING PER ANIMAL PER STEP
    # ==============================================

    def test_each_animal_participates_in_only_one_pair(self):

        animals = [
            Sheep(self.model, "male", 90),
            Sheep(self.model, "male", 90),
            Sheep(self.model, "female", 90),
            Sheep(self.model, "female", 90)
        ]

        for animal in animals:
            self.place_animal(animal)

        self.model.sheep_reproduction_probability = 1.0
        self.model.sheep_litter_sizes = (1,)

        self.model._reproduction_phase()

        # Two compatible pairs should reproduce.
        # Each pair produces one lamb.
        self.assertEqual(self.model.count_sheep(), 6)

        self.assertEqual(self.model.step_sheep_births, 2)

        # All four original animals must be marked.
        for animal in animals:
            self.assertTrue(animal.has_reproduced)


# ==============================================
# RUN TESTS
# ==============================================

if __name__ == "__main__":

    unittest.main(verbosity=2)
