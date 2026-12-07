import math


def get_mean(values):
    return sum(values) / len(values)


def get_std(values):
    mean = get_mean(values)
    total = 0.0
    for value in values:
        total += (value - mean) ** 2
    return math.sqrt(total / (len(values) - 1))  # n - 1 because this is a sample


def get_features(sample):
    return {
        "temp_error": sample.temperature_mean - sample.temp_setpoint,
        "ph_error": sample.ph_mean - sample.ph_setpoint,
        "rpm_error": sample.rpm_mean - sample.rpm_setpoint,
        "heater_pwm": sample.heater_pwm,
        # "motor_pwm": sample.motor_pwm,
        # "acid_pwm": sample.acid_pwm,
        # "base_pwm": sample.base_pwm,
        # "heater_energy": sample.heater_energy,
        # "acid_dosing_l": sample.acid_dosing_l,
        # "base_dosing_l": sample.base_dosing_l,
    }


def calculate_baseline(samples):
    # Returns {feature name: (mean, std)}, from a list of Telemetry objects
    all_features = [get_features(sample) for sample in samples]

    baseline = {}
    for name in all_features[0]:
        values = [features[name] for features in all_features]
        baseline[name] = (get_mean(values), get_std(values))
    return baseline