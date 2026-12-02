import math


def get_mean(values):
    return sum(values) / len(values)


def get_std(values):
    mean = get_mean(values)
    total = 0.0
    for value in values:
        total += (value - mean) ** 2
    return math.sqrt(total / (len(values) - 1))  # n - 1 because this is a sample


def calculate_baseline(samples, fields):
    # Returns {field name: (mean, std)} for each field, from a list of TelemetryData objects
    baseline = {}
    for field in fields:
        values = [getattr(sample, field) for sample in samples]
        baseline[field] = (get_mean(values), get_std(values))
    return baseline