def new_scores():
    """Returns a fresh set of counts, all zero."""
    return {"TP": 0, "FP": 0, "TN": 0, "FN": 0}


def update_scores(scores, alarm, fault_present):
    """Adds one sample to the counts.

    alarm:         True if the detector says there is a fault
    fault_present: True if the fault labels say there is a fault
    """
    if alarm and fault_present:
        scores["TP"] += 1  # correct alarm
    elif alarm and not fault_present:
        scores["FP"] += 1  # false alarm
    elif not alarm and fault_present:
        scores["FN"] += 1  # missed fault
    else:
        scores["TN"] += 1  # correctly quiet


def divide(top, bottom):
    """Divides, returning 0 instead of crashing when bottom is 0."""
    if bottom == 0:
        return 0.0
    return top / bottom


def get_precision(scores):
    """Of the alarms raised, how many were real faults."""
    return divide(scores["TP"], scores["TP"] + scores["FP"])


def get_recall(scores):
    """Of the real faults, how many were detected."""
    return divide(scores["TP"], scores["TP"] + scores["FN"])


def get_f1(scores):
    """Single score that is high only when precision and recall are both high."""
    precision = get_precision(scores)
    recall = get_recall(scores)
    return divide(2 * precision * recall, precision + recall)


def format_scores(scores):
    """Returns the counts and metrics as one line of text."""
    return (f"TP {scores['TP']}  FP {scores['FP']}  "
            f"TN {scores['TN']}  FN {scores['FN']}  |  "
            f"Precision {get_precision(scores):.2f}  "
            f"Recall {get_recall(scores):.2f}  "
            f"F1 {get_f1(scores):.2f}")