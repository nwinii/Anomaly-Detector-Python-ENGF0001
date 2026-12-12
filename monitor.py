from detect_faults import BASELINE
from detector import get_score, get_z_scores, is_anomaly
from fault_state import mask_recovery, update_fault_state
from scoring import update_scores
from collections import Counter
false_alarm_causes = Counter()          # near the top of the file


def check_sample(sample, scores, fault_state):
    # Runs the detector on one sample and updates the TP/FP/TN/FN counts.
    # Returns (alarm, score). The fault labels are only used for scoring, never for the decision.
    update_fault_state(fault_state, sample)

    z_scores = get_z_scores(sample, BASELINE)
    z_scores = mask_recovery(z_scores, fault_state)
    score = get_score(z_scores)

    # Alarm while a fault is latched by the step detector, or whenever the score is high
    alarm = fault_state["fault_active"] or is_anomaly(score)

    # in check_sample(), just before update_scores(...):
    if alarm and sample.fault_count == 0:   # a false positive
        if fault_state["fault_active"]:
            phase = "step latch"
        elif fault_state["recovery_left"] > 0:
            phase = "recovering"
        else:
            phase = "after recovery"
        worst = max(z_scores, key=lambda name: abs(z_scores[name]))
        false_alarm_causes[f"{phase}, {worst} z={z_scores[worst]:+.0f}, temp err {sample.temperature_mean - sample.temp_setpoint:+.1f}, dir {fault_state['recovery_direction']:+d}"] += 1
        """
        if sum(false_alarm_causes.values()) % 100 == 0:
            print(dict(false_alarm_causes))
        """
        if sample.window_end % 60 == 0 and false_alarm_causes:  # once a minute
            print("False alarm causes so far:", dict(false_alarm_causes), flush=True)

    update_scores(scores, alarm, sample.fault_count > 0)
    return alarm, score



