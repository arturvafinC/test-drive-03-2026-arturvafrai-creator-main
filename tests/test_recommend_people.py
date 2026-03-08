import unittest

from tests._utils import SOLUTION, dataset


class RecommendPeopleTests(unittest.TestCase):
    def _assert_valid_items(self, items):
        self.assertIsInstance(items, list)
        for item in items:
            self.assertEqual(set(item.keys()), {"user", "distance", "mutual_friends"})
            self.assertIsInstance(item["user"], str)
            self.assertIsInstance(item["distance"], int)
            self.assertIsInstance(item["mutual_friends"], int)

    def test_result_format_on_small_graph(self):
        result = SOLUTION.recommend_people("u001", 3, 5, dataset("social_small.csv"))
        self._assert_valid_items(result)

    def test_line_graph_exact_recommendations(self):
        result = SOLUTION.recommend_people("n1", 4, 10, dataset("line_graph.csv"))
        self.assertEqual(
            result,
            [
                {"user": "n3", "distance": 2, "mutual_friends": 1},
                {"user": "n4", "distance": 3, "mutual_friends": 0},
                {"user": "n5", "distance": 4, "mutual_friends": 0},
            ],
        )

    def test_excludes_self_and_direct_friends(self):
        graph = SOLUTION.load_graph(dataset("line_graph.csv"))
        direct_friends = set(graph["n1"])
        result = SOLUTION.recommend_people("n1", 4, 10, dataset("line_graph.csv"))
        users = {item["user"] for item in result}
        self.assertNotIn("n1", users)
        self.assertTrue(users.isdisjoint(direct_friends))

    def test_missing_user_returns_empty_list(self):
        self.assertEqual(SOLUTION.recommend_people("u999", 3, 5, dataset("social_small.csv")), [])

    def test_too_small_distance_limit_returns_empty_list(self):
        self.assertEqual(SOLUTION.recommend_people("n1", 1, 10, dataset("line_graph.csv")), [])

    def test_zero_limit_returns_empty_list(self):
        self.assertEqual(SOLUTION.recommend_people("n1", 4, 0, dataset("line_graph.csv")), [])

    def test_isolated_user_has_no_recommendations(self):
        self.assertEqual(SOLUTION.recommend_people("d", 3, 5, dataset("isolated_users_edges.csv")), [])

    def test_disconnected_graph_returns_only_reachable_candidates(self):
        result = SOLUTION.recommend_people("a", 5, 10, dataset("disconnected_components_edges.csv"))
        self.assertEqual(result, [{"user": "c", "distance": 2, "mutual_friends": 1}])

    def test_hub_graph_exact_candidates_for_distance_two(self):
        result = SOLUTION.recommend_people("u1", 2, 10, dataset("hub_graph.csv"))
        self.assertEqual(
            result,
            [
                {"user": "u2", "distance": 2, "mutual_friends": 1},
                {"user": "u3", "distance": 2, "mutual_friends": 1},
                {"user": "u4", "distance": 2, "mutual_friends": 1},
                {"user": "u5", "distance": 2, "mutual_friends": 1},
                {"user": "u6", "distance": 2, "mutual_friends": 1},
            ],
        )

    def test_limit_truncates_sorted_result(self):
        result = SOLUTION.recommend_people("u1", 3, 3, dataset("hub_graph.csv"))
        self.assertEqual(len(result), 3)
        self.assertEqual([item["user"] for item in result], ["u2", "u3", "u4"])

    def test_sorted_by_distance_then_mutual_friends_then_user(self):
        result = SOLUTION.recommend_people("u1", 3, 10, dataset("hub_graph.csv"))
        expected = sorted(result, key=lambda item: (item["distance"], -item["mutual_friends"], item["user"]))
        self.assertEqual(result, expected)

    def test_bridge_graph_exact_order(self):
        result = SOLUTION.recommend_people("a", 4, 10, dataset("bridges_graph.csv"))
        self.assertEqual(
            result,
            [
                {"user": "c", "distance": 2, "mutual_friends": 1},
                {"user": "d", "distance": 3, "mutual_friends": 0},
                {"user": "x", "distance": 3, "mutual_friends": 0},
                {"user": "e", "distance": 4, "mutual_friends": 0},
                {"user": "y", "distance": 4, "mutual_friends": 0},
            ],
        )

    def test_medium_graph_smoke(self):
        result = SOLUTION.recommend_people("u0001", 3, 5, dataset("social_medium.csv"))
        self._assert_valid_items(result)

    def test_large_graph_smoke(self):
        result = SOLUTION.recommend_people("u00001", 3, 5, dataset("social_large.csv"))
        self._assert_valid_items(result)


if __name__ == "__main__":
    unittest.main()
