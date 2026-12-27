import csv
import random
import unittest
from audit import CAMERAS, HERE, audit, synthetic


class SplitTests(unittest.TestCase):
    def test_demo(self):
        with (HERE / "views.csv").open(newline="", encoding="utf-8") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(rows, list(synthetic()))
        self.assertEqual(
            audit(rows, "file_split", CAMERAS),
            dict(
                test_files=160,
                train_files=640,
                test_episodes=119,
                shared_episodes=118,
                affected_test_files=156,
            ),
        )
        self.assertEqual(
            audit(rows, "episode_split", CAMERAS),
            dict(
                test_files=160,
                train_files=640,
                test_episodes=40,
                shared_episodes=0,
                affected_test_files=0,
            ),
        )

        def held_views(episode):
            return {
                r["camera"]
                for r in rows
                if r["episode_index"] == str(episode) and r["file_split"] == "test"
            }

        self.assertEqual(held_views(1), {"left_wrist", "right_wrist"})
        self.assertEqual(held_views(44), set(CAMERAS))

    def test_failure_modes(self):
        rows = list(synthetic())
        for broken in [
            rows[:-1],
            rows + rows[:1],
            [{**rows[0], "file_split": "other"}] + rows[1:],
        ]:
            with self.assertRaises(ValueError):
                audit(broken, "file_split", CAMERAS)
        pair = [
            dict(batch=b, episode_index="0", camera="only", split=s)
            for b, s in (("A", "train"), ("B", "test"))
        ]
        self.assertEqual(audit(pair, "split")["affected_test_files"], 0)

    def test_independent_thousand_seed_check(self):
        totals = []
        for seed in range(1000):
            held = set(random.Random(seed).sample(range(800), 160))
            intact = sum(
                all(episode + 200 * k in held for k in range(4))
                for episode in range(200)
            )
            totals.append(160 - 4 * intact)
        self.assertEqual(
            (min(totals), max(totals), sum(totals) / 1000), (148, 160, 158.672)
        )
