"""Churn-risk scoring + picking the win-back targeting threshold by expected value.

1. Train a tiny logistic regression (pure Python, gradient descent) on early
   behaviour features to predict "churns in the next 7 days".
2. For each score threshold, compute precision/recall and the expected net
   value of sending a retention offer to everyone above it.

All data is synthetic and every parameter is illustrative.
"""
import math
import random

FEATURES = ["sessions_last3d", "days_since_last", "levels_last3d", "is_payer"]


def make_players(n, seed=7):
    """Synthetic players: fewer sessions / longer gaps -> higher churn odds."""
    rng = random.Random(seed)
    rows = []
    for _ in range(n):
        sessions = rng.randint(0, 12)
        gap = rng.randint(0, 3)
        levels = max(0, int(sessions * rng.uniform(0.5, 2.0)))
        payer = 1 if rng.random() < 0.05 else 0
        # "True" churn process (unknown to the model in real life).
        z = 1.2 - 0.35 * sessions + 0.9 * gap - 0.05 * levels - 1.5 * payer
        churned = 1 if rng.random() < 1 / (1 + math.exp(-z)) else 0
        rows.append(([sessions, gap, levels, payer], churned))
    return rows


def standardize(xs):
    """Return (scaled rows, means, stds) so gradient descent converges fast."""
    k = len(xs[0])
    means = [sum(x[j] for x in xs) / len(xs) for j in range(k)]
    stds = []
    for j in range(k):
        var = sum((x[j] - means[j]) ** 2 for x in xs) / len(xs)
        stds.append(math.sqrt(var) or 1.0)
    scaled = [[(x[j] - means[j]) / stds[j] for j in range(k)] for x in xs]
    return scaled, means, stds


def sigmoid(z):
    z = max(-30.0, min(30.0, z))
    return 1 / (1 + math.exp(-z))


def train_logistic(xs, ys, lr=0.5, epochs=300):
    """Batch gradient descent on log-loss. Returns (bias, weights)."""
    k, n = len(xs[0]), len(xs)
    b, w = 0.0, [0.0] * k
    for _ in range(epochs):
        gb, gw = 0.0, [0.0] * k
        for x, y in zip(xs, ys):
            err = sigmoid(b + sum(wj * xj for wj, xj in zip(w, x))) - y
            gb += err
            for j in range(k):
                gw[j] += err * x[j]
        b -= lr * gb / n
        w = [wj - lr * g / n for wj, g in zip(w, gw)]
    return b, w


def predict(model, xs):
    b, w = model
    return [sigmoid(b + sum(wj * xj for wj, xj in zip(w, x))) for x in xs]


def threshold_value(scores, ys, threshold, offer_cost, save_rate, saved_value,
                    waste_cost):
    """Net value of targeting everyone with score >= threshold.

    tp: churners targeted -> save_rate of them are retained, each worth saved_value
    every target costs offer_cost (discount, reward, ad slot)
    fp: non-churners targeted -> waste_cost each (they'd have stayed anyway;
        a free gift can cannibalise a purchase they were about to make)
    """
    tp = sum(1 for s, y in zip(scores, ys) if s >= threshold and y == 1)
    fp = sum(1 for s, y in zip(scores, ys) if s >= threshold and y == 0)
    churners = sum(ys)
    targeted = tp + fp
    value = tp * save_rate * saved_value - targeted * offer_cost - fp * waste_cost
    return {
        "threshold": threshold,
        "targeted": targeted,
        "precision": tp / targeted if targeted else 0.0,
        "recall": tp / churners if churners else 0.0,
        "net_value": value,
    }


def best_threshold(scores, ys, **econ):
    grid = [i / 20 for i in range(1, 20)]
    table = [threshold_value(scores, ys, t, **econ) for t in grid]
    return max(table, key=lambda r: r["net_value"]), table


if __name__ == "__main__":
    data = make_players(4000)
    train, test = data[:3000], data[3000:]
    xs_tr, means, stds = standardize([x for x, _ in train])
    model = train_logistic(xs_tr, [y for _, y in train])
    xs_te = [[(x[j] - means[j]) / stds[j] for j in range(len(x))] for x, _ in test]
    ys_te = [y for _, y in test]
    scores = predict(model, xs_te)
    print("weights (standardized):",
          {f: round(w, 2) for f, w in zip(FEATURES, model[1])})
    print("base churn rate in test: %.1f%%" % (100 * sum(ys_te) / len(ys_te)))
    econ = dict(offer_cost=0.10, save_rate=0.15, saved_value=3.00,
                waste_cost=0.05)  # illustrative $ per player
    best, table = best_threshold(scores, ys_te, **econ)
    print(" thr  targeted  prec  recall  net$")
    for r in table[::2]:
        print("%.2f  %8d  %.2f  %.2f  %7.2f" % (r["threshold"], r["targeted"],
              r["precision"], r["recall"], r["net_value"]))
    print("best threshold %.2f -> net $%.2f, targets %d players"
          % (best["threshold"], best["net_value"], best["targeted"]))
