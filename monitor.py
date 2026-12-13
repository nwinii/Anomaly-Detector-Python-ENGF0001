from detect_faults import BASELINE
from detector import get_score, get_z_scores, is_anomaly
from fault_state import mask_recovery, update_fault_state, update_ph_state
from logger import log_sample
from scoring import update_scores


def check_sample(sample, scores, fault_state):
    # Runs the detector on one sample and updates the TP/FP/TN/FN counts.
    # Returns (alarm, score). The fault labels are only used for scoring, never for the decision.
    step = update_fault_state(fault_state, sample)
    ph_step = update_ph_state(fault_state, sample)

    raw_z = get_z_scores(sample, BASELINE)
    z_scores = mask_recovery(raw_z)
    score = get_score(z_scores)

    # Alarm while a step-detected fault is latched, or whenever the score is high
    alarm = fault_state["fault_active"] or fault_state["ph_active"] or is_anomaly(score)

    update_scores(scores, alarm, sample.fault_count > 0)
    log_sample(sample, raw_z, z_scores, score, alarm, step, ph_step, fault_state)
    return alarm, score