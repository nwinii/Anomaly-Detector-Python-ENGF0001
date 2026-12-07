import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from collections import deque

HISTORY_LENGTH = 300 # 300 seconds i.e. last 300 samples, around 5 minutes
REFRESH_MS = 500

PANELS = [
    ("Temperature (C)", [("Mean", "temperature_mean"), ("Setpoint", "temp_setpoint")]),
    ("pH", [("Mean", "ph_mean"), ("Setpoint", "ph_setpoint")]),
    ("RPM", [("Mean", "rpm_mean"), ("Setpoint", "rpm_setpoint")]),
    ("Actuator PWM", [("Heater", "heater_pwm")]),
    #("Actuator PWM", [("Heater", "heater_pwm"), ("Motor", "motor_pwm"), ("Acid", "acid_pwm"), ("Base", "base_pwm")]),

]

def create_figure():
    figure, axes = plt.subplots(len(PANELS), 1, sharex = True, figsize = (10, 9), layout = "constrained")
    lines = {}

    for axis, (title, series) in zip(axes, PANELS):
        for label, field in series:
            style = "--" if label == "Setpoint" else "-"
            lines[field], = axis.plot([], [], style, label=label)
        axis.set_ylabel(title)
        axis.legend(loc = "upper left", ncols = len(series))
        axis.grid(True, alpha=0.3)
        axis.ticklabel_format(axis = "y", useOffset = False)

    axes[-1].set_xlabel("Seconds before latest message")
    axes[-1].set_xlim(-HISTORY_LENGTH, 0)
    figure.suptitle("Waiting for data...")
    return figure, axes, lines


def read_new_messages(message_queue, history):
    received = False
    while not message_queue.empty():
        history.append(message_queue.get())
        received = True
    return received


def update_lines(axes, lines, history):
    latest_time = history[-1].window_end
    times = [item.window_end - latest_time for item in history]

    for field, line in lines.items():
        line.set_data(times, [getattr(item, field) for item in history])

    for axis in axes:
        axis.relim()
        axis.autoscale_view(scalex = False)


def update_title(figure, latest):
    figure.suptitle(f"Active faults: {latest.fault_count}   "
                    f"Last listed: {latest.last_active_fault}")


def run_dashboard(message_queue):
    figure, axes, lines = create_figure()
    history = deque(maxlen = HISTORY_LENGTH)

    def refresh(frame):
        if read_new_messages(message_queue, history):
            update_lines(axes, lines, history)
            update_title(figure, history[-1])

    # The animation must be stored in a variable, otherwise it stops running
    animation = FuncAnimation(figure, refresh, interval = REFRESH_MS,
                              cache_frame_data = False)
    plt.show()