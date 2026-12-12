import unittest

from model import EcosystemModel


class TestIntegration(unittest.TestCase):

    def setUp(self):
        self.model = EcosystemModel(
            width=10,
            height=10,
            initial_sheep=30,
            initial_wolves=8,
            rng=42
        )

    def test_model_runs_multiple_steps(self):
        self.model.run_for(20)

        self.assertEqual(self.model.current_step, 20)

    def test_population_never_becomes_negative(self):
        self.model.run_for(20)

        self.assertGreaterEqual(self.model.count_sheep(), 0)
        self.assertGreaterEqual(self.model.count_wolves(), 0)

    def test_all_remaining_agents_have_valid_energy(self):
        self.model.run_for(20)

        for agent in self.model.agents:
            self.assertGreater(agent.energy, 0)
            self.assertLessEqual(agent.energy, self.model.max_energy)

    def test_all_remaining_agents_are_on_the_grid(self):
        self.model.run_for(20)

        for agent in self.model.agents:
            self.assertIsNotNone(agent.pos)

    def test_data_collection_matches_simulation_steps(self):
        self.model.run_for(20)

        data = self.model.datacollector.get_model_vars_dataframe()

        self.assertEqual(len(data), 21)
        self.assertEqual(data.iloc[-1]["Step"], 20)

    def test_simulation_is_reproducible(self):
        model_a = EcosystemModel(
            width=10,
            height=10,
            initial_sheep=30,
            initial_wolves=8,
            rng=123
        )

        model_b = EcosystemModel(
            width=10,
            height=10,
            initial_sheep=30,
            initial_wolves=8,
            rng=123
        )

        model_a.run_for(20)
        model_b.run_for(20)

        self.assertEqual(model_a.count_sheep(), model_b.count_sheep())
        self.assertEqual(model_a.count_wolves(), model_b.count_wolves())


if __name__ == "__main__":
    unittest.main()
