import unittest

from src.search import decide
from src.state import close_edge, initial_state, monitor_feedback, move
from src.validation import DataError, build_graph, load_graph, read_rows
from tests.cases import CASES, CSV_PATH


class TestCases(unittest.TestCase):
    def test_case_table(self):
        for case_id, _, _, expected, actual, _ in CASES:
            with self.subTest(case_id):
                self.assertEqual(actual(), expected)


class TestDataAndActing(unittest.TestCase):
    def setUp(self):
        self.graph = load_graph(CSV_PATH)

    def test_csv_has_8_edges_6_nodes(self):
        self.assertEqual(len(self.graph["edges"]), 8)
        self.assertEqual(self.graph["nodes"], {"GATE", "A", "B", "C", "D", "LIB"})

    def test_duplicate_edge_is_rejected(self):
        rows = read_rows(CSV_PATH)
        with self.assertRaises(DataError):
            build_graph(rows + [{"from": "A", "to": "GATE", "cost": "1", "no_stairs": "1"}])

    def test_illegal_move_keeps_state(self):
        state = {**initial_state(), "position": "A", "path_so_far": []}
        after, feedback = move(state, self.graph, "C")
        self.assertFalse(feedback["ok"])
        self.assertEqual(after, state)

    def test_invalid_closure_keeps_state(self):
        state = initial_state()
        after, feedback = close_edge(state, self.graph, "B-X")
        self.assertFalse(feedback["ok"])
        self.assertEqual(after, state)

    def test_monitor_replans_after_closure(self):
        state = initial_state()
        plan = decide(state, self.graph)
        state, _ = close_edge(state, self.graph, "B-D")
        new_plan, _ = monitor_feedback(state, self.graph, plan)
        self.assertEqual(new_plan["path"], ["GATE", "A", "D", "LIB"])


if __name__ == "__main__":
    unittest.main()
