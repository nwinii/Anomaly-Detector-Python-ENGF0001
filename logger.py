# Writes one line per sample to a CSV file, so a run can be analysed afterwards.
# The file is overwritten each time the program starts.

from baseline import get_features

LOG_FILE = "detector_log.csv"

COLUMNS = [
    "time", "true_faults", "alarm", "outcome", "score",
    "temp_mean", "temp_setpoint", "temp_error", "ph_error", "rpm_error", "heater_pwm",
    "z_temp", "z_ph", "z_rpm", "z_heater",
    "masked_z_temp", "masked_z_heater",
    "step", "ph_step", "fault_active", "ph_active", "masked",
]

started = False


def get_fault_names(sample):
    # The fault labels, joined into one word like "therm_voltage_bias+heater_power_loss"
    names = []
    for fault in sample.active_faults:
        names.append(fault["name"] if isinstance(fault, dict) else str(fault))
    return "+".join(names) if names else "none"


def get_outcome(alarm, fault_present):
    if alarm and fault_present:
        return "TP"
    if alarm:
        return "FP"
    if fault_present:
        return "FN"
    return "TN"


def log_sample(sample, raw_z, z_scores, score, alarm, step, ph_step, fault_state):
    # raw_z: z-scores before the recovery mask. z_scores: after the mask (what the score used).
    global started
    features = get_features(sample)

    values = [
        sample.window_end,
        get_fault_names(sample),
        int(alarm),
        get_outcome(alarm, sample.fault_count > 0),
        f"{score:.2f}",
        f"{sample.temperature_mean:.3f}",
        f"{sample.temp_setpoint:.3f}",
        f"{features['temp_error']:.3f}",
        f"{features['ph_error']:.3f}",
        f"{features['rpm_error']:.2f}",
        f"{features['heater_pwm']:.4f}",
        f"{raw_z['temp_error']:.1f}",
        f"{raw_z['ph_error']:.1f}",
        f"{raw_z['rpm_error']:.1f}",
        f"{raw_z['heater_pwm']:.1f}",
        f"{z_scores['temp_error']:.1f}",
        f"{z_scores['heater_pwm']:.1f}",
        step,
        ph_step,
        int(fault_state["fault_active"]),
        int(fault_state["ph_active"]),
        int(raw_z["temp_error"] != z_scores["temp_error"] or raw_z["heater_pwm"] != z_scores["heater_pwm"]),
    ]

    with open(LOG_FILE, "a" if started else "w") as file:
        if not started:
            file.write(",".join(COLUMNS) + "\n")
        file.write(",".join(str(value) for value in values) + "\n")
    started = True