import math
import unittest

from d5_ml.model import FEATURES, evaluate, fit, predict, vector


class RegressionTests(unittest.TestCase):
    def setUp(self):
        self.points = [[float(i), 1.0, 4.0, 2.07] for i in range(1, 5)]
        self.targets = [10.0, 20.0, 30.0, 40.0]

    def test_exact_observation_and_duplicate_mean(self):
        model = fit(self.points + [self.points[0]], self.targets + [14.0])
        self.assertEqual(predict(model, self.points[0]), (12.0, 0.0))

    def test_unseen_input_is_finite_and_bounded(self):
        value, distance = predict(fit(self.points, self.targets), [2.5, 1, 4, 2.07])
        self.assertTrue(math.isfinite(value))
        self.assertGreater(distance, 0)
        self.assertGreaterEqual(value, 10)
        self.assertLessEqual(value, 40)

    def test_invalid_scene_rejected(self):
        for bad in (-1, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                vector(dict(zip(FEATURES, [bad, 1, 4, 2.07])))
        with self.assertRaises(ValueError):
            vector(dict(zip(FEATURES, [1, 1, 4, 0])))

    def test_evaluation_holds_out_each_observation(self):
        self.assertGreater(evaluate(self.points, self.targets), 0)


if __name__ == "__main__":
    unittest.main()
