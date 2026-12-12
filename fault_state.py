# Step detector and recovery period for the therm_voltage_bias fault.
# Only temperature and heater PWM are involved; pH and RPM are not affected by any of this.

STEP_SECONDS = 3        # a step is a change in temperature over this many seconds
STEP_THRESHOLD = 2.5    # degrees C. The fault steps are around 7C, normal changes are tiny
GRACE_SECONDS = 120     # how long the recovery period lasts after the fault clears
ONSET_DIRECTION = -1    # temperature drops (-1) when the fault starts and jumps up when it clears


def new_fault_state():
    # Start as if recovering: when the program starts the stream is often part-way through a
    # recovery, and the step that started it was missed.
    return {
        "recent_temps": [],
        "setpoint": None,
        "cooldown": 0,           # stops one jump being counted as several steps
        "fault_active": False,   # between the onset step and the clearing step
        "recovery_left": GRACE_SECONDS,          # seconds of recovery period remaining
        "recovery_direction": -ONSET_DIRECTION,  # +1 if the temperature overshoots upwards after the fault
    }


def get_step(state, sample):
    # Returns +1 or -1 if the temperature has just jumped up or down, otherwise 0
    if sample.temp_setpoint != state["setpoint"]:
        # A setpoint change makes the temperature move on purpose, so start again
        state["recent_temps"] = []
        state["setpoint"] = sample.temp_setpoint

    state["recent_temps"].append(sample.temperature_mean)
    state["recent_temps"] = state["recent_temps"][-(STEP_SECONDS + 1):]

    if state["cooldown"] > 0:
        state["cooldown"] -= 1
        return 0

    change = state["recent_temps"][-1] - state["recent_temps"][0]
    if abs(change) >= STEP_THRESHOLD:
        state["cooldown"] = STEP_SECONDS
        return 1 if change > 0 else -1
    return 0


def update_fault_state(state, sample):
    # Moves between normal -> fault -> recovery using the temperature steps
    step = get_step(state, sample)

    if step == ONSET_DIRECTION:
        state["fault_active"] = True
        state["recovery_left"] = 0  # a new spike ends any recovery
    elif step == -ONSET_DIRECTION:
        state["fault_active"] = False
        state["recovery_left"] = GRACE_SECONDS
        state["recovery_direction"] = step
    elif state["recovery_left"] > 0:
        state["recovery_left"] -= 1


def mask_recovery(z_scores, state):
    # During recovery, ignore the temperature and heater deviations that the recovery itself causes.
    # Recovery looks like: the temperature overshooting, or the heater pulled well below normal
    # (which can leave the temperature undershooting). Either way, ignore both.
    # heater_power_loss looks different: the heater goes ABOVE normal while the temperature is
    # not overshooting. That is not ignored, so it still alarms.
    if state["recovery_left"] == 0:
        return z_scores

    masked = dict(z_scores)
    direction = state["recovery_direction"]
    temperature_overshooting = masked["temp_error"] * direction > 0
    heater_pulled_back = masked["heater_pwm"] * direction < 0

    if temperature_overshooting or heater_pulled_back:
        masked["temp_error"] = 0.0
        masked["heater_pwm"] = 0.0
    return masked