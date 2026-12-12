import math

from baseline import get_features

THRESHOLD = 4.0  # a score at or above this is an anomaly
SPEC_TOLERANCE = {
    "temp_error": 0.5,   # degrees C
    "rpm_error": 20.0,   # RPM
    "ph_error": 0.5,     # pH
}

def get_effective_sd(name, sd):
    # The trained sd, but never so small that sd errors that are still in spec range look like faults
    if name in SPEC_TOLERANCE:
        return max(sd, SPEC_TOLERANCE[name] / THRESHOLD)
    return sd


def get_z_scores(sample, baseline):
    z_scores = {}
    for name, value in get_features(sample).items():
        mean, sd = baseline[name]
        sd = get_effective_sd(name, sd)
        z_scores[name] = (value - mean) / sd
    return z_scores


def get_score(z_scores):
    total = 0.0
    for z in z_scores.values():
        total += z ** 2
    return math.sqrt(total)


def is_anomaly(score):
    return score >= THRESHOLD