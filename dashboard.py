import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from collections import deque

from detect_faults import BASELINE
from detector import THRESHOLD, get_effective_sd
from fault_state import new_fault_state
from monitor import check_sample
from scoring import format_scores, new_scores

HISTORY_LENGTH = 300 # 300 seconds i.e. last 300 samples, around 5 minutes
REFRESH_MS = 500

PANELS = [
    ("Temperature (C)", [("Mean", "temperature_mean"), ("Setpoint", "temp_setpoint")]),
    ("pH", [("Mean", "ph_mean"), ("Setpoint", "ph_setpoint")]),
    ("RPM", [("Mean", "rpm_mean"), ("Setpoint", "rpm_setpoint")]),
    ("Heater PWM", [("Heater", "heater_pwm")]),
    #("Actuator PWM", [("Heater", "heater_pwm"), ("Motor", "motor_pwm"), ("Acid", "acid_pwm"), ("Base", "base_pwm")]),

]

# Plotted field -> (setpoint field, baseline feature name) for the threshold lines.
# The lines sit at: setpoint + mean + THRESHOLD * std (and the same with minus).
# A setpoint of None means the feature has no setpoint (heater PWM), so it is centred on 0.
BANDS = {
    "temperature_mean": ("temp_setpoint", "temp_error"),
    "ph_mean": ("ph_setpoint", "ph_error"),
    "rpm_mean": ("rpm_setpoint", "rpm_error"),
    "heater_pwm": (None, "heater_pwm"),
}

def create_figure():
    figure, axes = plt.subplots(len(PANELS), 1, sharex = True, figsize = (10, 9), layout = "constrained")
    lines = {}
    band_lines = {}

    for axis, (title, series) in zip(axes, PANELS):
        legend_columns = len(series)
        for label, field in series:
            style = "--" if label == "Setpoint" else "-"
            lines[field], = axis.plot([], [], style, label=label)

            if field in BANDS:
                upper, = axis.plot([], [], ":", color = "tab:red", label = f"+/-{THRESHOLD:g} std limit")
                lower, = axis.plot([], [], ":", color = "tab:red")
                band_lines[field] = (upper, lower)
                legend_columns += 1

        axis.set_ylabel(title)
        axis.legend(loc = "upper left", ncols = legend_columns)
        axis.grid(True, alpha=0.3)
        axis.ticklabel_format(axis = "y", useOffset = False)

    axes[-1].set_xlabel("Seconds before latest message")
    axes[-1].set_xlim(-HISTORY_LENGTH, 0)
    figure.suptitle("Waiting for data...")
    return figure, axes, lines, band_lines


def read_new_messages(message_queue, history, results, scores, fault_state):
    received = False
    while not message_queue.empty():
        sample = message_queue.get()
        history.append(sample)
        results.append(check_sample(sample, scores, fault_state))  # (alarm, score)
        received = True
    return received


def update_lines(axes, lines, band_lines, history):
    latest_time = history[-1].window_end
    times = [item.window_end - latest_time for item in history]

    for field, line in lines.items():
        line.set_data(times, [getattr(item, field) for item in history])

    for field, (upper, lower) in band_lines.items():
        setpoint_field, feature = BANDS[field]
        mean, sd = BASELINE[feature]
        sd = get_effective_sd(feature, sd)

        if setpoint_field is None:
            centres = [0.0 for item in history]
        else:
            centres = [getattr(item, setpoint_field) for item in history]

        upper.set_data(times, [centre + mean + THRESHOLD * sd for centre in centres])
        lower.set_data(times, [centre + mean - THRESHOLD * sd for centre in centres])

    for axis in axes:
        axis.relim()
        axis.autoscale_view(scalex = False)


def update_title(figure, results, scores, fault_state):
    alarm, score = results[-1]
    state = "ALARM" if alarm else "NORMAL"
    colour = "red" if alarm else "black"
    if fault_state["fault_active"]:
        state += " (temperature fault)"
    elif fault_state["ph_active"]:
        state += " (pH fault)"
    figure.suptitle(f"{state}   score {score:.1f}\n{format_scores(scores)}", color = colour)


def run_dashboard(message_queue):
    figure, axes, lines, band_lines = create_figure()
    history = deque(maxlen = HISTORY_LENGTH)
    results = deque(maxlen = HISTORY_LENGTH)  # (alarm, score) for each sample in history
    scores = new_scores()  # TP/FP/TN/FN counts for the whole run
    fault_state = new_fault_state()

    def refresh(frame):
        if read_new_messages(message_queue, history, results, scores, fault_state):
            update_lines(axes, lines, band_lines, history)
            update_title(figure, results, scores, fault_state)

    # The animation must be stored in a variable, otherwise it stops running
    animation = FuncAnimation(figure, refresh, interval = REFRESH_MS,
                              cache_frame_data = False)
    plt.show()