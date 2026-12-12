
import unittest

from model import EcosystemModel


class TestDataCollection(unittest.TestCase):

    def setUp(self):
        self.model = EcosystemModel(
            width=2,
            height=2,
            initial_sheep=2,
            initial_wolves=1,
            rng=42
        )

    def test_initial_state_is_collected(self):
        data = self.model.datacollector.get_model_vars_dataframe()

        self.assertEqual(len(data), 1)
        self.assertEqual(data.iloc[0]["Step"], 0)

    def test_initial_population_is_recorded(self):
        data = self.model.datacollector.get_model_vars_dataframe()
        initial = data.iloc[0]

        self.assertEqual(initial["Sheep Population"], 2)
        self.assertEqual(initial["Wolf Population"], 1)
        self.assertEqual(initial["Total Population"], 3)

    def test_new_step_is_collected(self):
        self.model.step()

        data = self.model.datacollector.get_model_vars_dataframe()

        self.assertEqual(len(data), 2)
        self.assertEqual(data.iloc[1]["Step"], 1)

    def test_population_values_are_valid(self):
        self.model.step()

        data = self.model.datacollector.get_model_vars_dataframe()
        latest = data.iloc[-1]

        self.assertEqual(
            latest["Total Population"],
            latest["Sheep Population"] + latest["Wolf Population"]
        )

    def test_agent_data_is_collected(self):
        self.model.datacollector.collect(self.model)

        agent_data = self.model.datacollector.get_agent_vars_dataframe()

        self.assertIn("Species", agent_data.columns)
        self.assertIn("Gender", agent_data.columns)
        self.assertIn("Energy", agent_data.columns)
        self.assertIn("Has Reproduced", agent_data.columns)


if __name__ == "__main__":
    unittest.main()

