import math

from baseline import get_features

THRESHOLD = 4.0  # a score at or above this is an anomaly (tune this later)


def get_z_scores(sample, baseline):
    z_scores = {}
    for name, value in get_features(sample).items():
        mean, std = baseline[name]
        z_scores[name] = (value - mean) / std
    return z_scores


def get_score(z_scores):
    total = 0.0
    for z in z_scores.values():
        total += z ** 2
    return math.sqrt(total)


def is_anomaly(score):
    return score >= THRESHOLD