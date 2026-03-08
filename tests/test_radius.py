import unittest

from tests._utils import SOLUTION, dataset


class RadiusTests(unittest.TestCase):
    def test_line_graph_exact_layers(self):
        result = SOLUTION.people_in_network_radius("n1", 4, dataset("line_graph.csv"))
        self.assertEqual(result, {1: ["n2"], 2: ["n3"], 3: ["n4"], 4: ["n5"]})

    def test_line_graph_small_limit(self):
        result = SOLUTION.people_in_network_radius("n1", 1, dataset("line_graph.csv"))
        self.assertEqual(result, {1: ["n2"]})

    def test_zero_distance_returns_empty_dict(self):
        self.assertEqual(SOLUTION.people_in_network_radius("n1", 0, dataset("line_graph.csv")), {})

    def test_negative_distance_returns_empty_dict(self):
        self.assertEqual(SOLUTION.people_in_network_radius("n1", -2, dataset("line_graph.csv")), {})

    def test_missing_user_returns_empty_dict(self):
        self.assertEqual(SOLUTION.people_in_network_radius("u999", 3, dataset("social_small.csv")), {})

    def test_cycle_graph_distances_are_grouped_correctly(self):
        result = SOLUTION.people_in_network_radius("a", 3, dataset("cycle_graph.csv"))
        self.assertEqual(result, {1: ["b", "c"], 2: ["d"], 3: ["e"]})

    def test_disconnected_components_do_not_mix(self):
        result = SOLUTION.people_in_network_radius("a", 5, dataset("disconnected_components_edges.csv"))
        self.assertEqual(result, {1: ["b"], 2: ["c"]})

    def test_isolated_user_from_users_file(self):
        result = SOLUTION.people_in_network_radius("d", 3, dataset("isolated_users_edges.csv"))
        self.assertEqual(result, {})

    def test_bridge_graph_groups_multiple_nodes_on_same_layer(self):
        result = SOLUTION.people_in_network_radius("a", 4, dataset("bridges_graph.csv"))
        self.assertEqual(result, {1: ["b"], 2: ["c"], 3: ["d", "x"], 4: ["e", "y"]})

    def test_radius_result_has_no_duplicates(self):
        result = SOLUTION.people_in_network_radius("a", 5, dataset("cycle_graph.csv"))
        flattened = [user for users in result.values() for user in users]
        self.assertEqual(len(flattened), len(set(flattened)))

    def test_lists_inside_layers_are_sorted(self):
        result = SOLUTION.people_in_network_radius("a", 4, dataset("bridges_graph.csv"))
        for users in result.values():
            self.assertEqual(users, sorted(users))

    def test_medium_graph_smoke(self):
        result = SOLUTION.people_in_network_radius("u0001", 2, dataset("social_medium.csv"))
        self.assertIsInstance(result, dict)

    def test_large_graph_smoke(self):
        result = SOLUTION.people_in_network_radius("u00001", 2, dataset("social_large.csv"))
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
