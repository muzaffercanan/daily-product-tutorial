import unittest

from churn_targeting import (best_threshold, make_players, predict,
                             standardize, threshold_value, train_logistic)


class ChurnTargetingTest(unittest.TestCase):
    def test_model_learns_direction(self):
        data = make_players(1500, seed=1)
        xs, _, _ = standardize([x for x, _ in data])
        b, w = train_logistic(xs, [y for _, y in data])
        self.assertLess(w[0], 0)   # more sessions -> less churn
        self.assertGreater(w[1], 0)  # longer gap -> more churn

    def test_scores_rank_churners_higher(self):
        data = make_players(2000, seed=2)
        xs, _, _ = standardize([x for x, _ in data])
        ys = [y for _, y in data]
        scores = predict(train_logistic(xs, ys), xs)
        churn = [s for s, y in zip(scores, ys) if y]
        stay = [s for s, y in zip(scores, ys) if not y]
        self.assertGreater(sum(churn) / len(churn), sum(stay) / len(stay) + 0.2)

    def test_threshold_value_hand_computed(self):
        scores, ys = [0.9, 0.8, 0.3, 0.1], [1, 0, 1, 0]
        r = threshold_value(scores, ys, 0.5, offer_cost=1.0, save_rate=0.5,
                            saved_value=10.0, waste_cost=2.0)
        # tp=1, fp=1: 1*0.5*10 - 2*1 - 1*2 = 1
        self.assertAlmostEqual(r["net_value"], 1.0)
        self.assertAlmostEqual(r["precision"], 0.5)
        self.assertAlmostEqual(r["recall"], 0.5)

    def test_expensive_offer_raises_threshold(self):
        data = make_players(2000, seed=3)
        xs, _, _ = standardize([x for x, _ in data])
        ys = [y for _, y in data]
        scores = predict(train_logistic(xs, ys), xs)
        cheap, _ = best_threshold(scores, ys, offer_cost=0.05, save_rate=0.15,
                                  saved_value=3.0, waste_cost=0.0)
        pricey, _ = best_threshold(scores, ys, offer_cost=0.35, save_rate=0.15,
                                   saved_value=3.0, waste_cost=0.2)
        self.assertGreater(pricey["threshold"], cheap["threshold"])


if __name__ == "__main__":
    unittest.main()
