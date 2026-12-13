# Detects the two faults that show up as sudden jumps (therm_voltage_bias in the temperature,
# ph_offset_bias in the pH) and ignores the recoveries that follow faults.

STEP_SECONDS = 3         # a temperature step is a change over this many seconds
STEP_THRESHOLD = 2.5     # degrees C. The fault steps are around 7C, normal changes are tiny
ONSET_DIRECTION = -1     # temperature drops (-1) when the fault starts and jumps up when it clears

PH_STEP_THRESHOLD = 1.5  # pH units. The pH spikes are around 3
PH_COOLDOWN_SECONDS = 5  # each pH spike repeats the other way 1-3 s later, so ignore the repeat

MAX_FAULT_SECONDS = 900  # release a fault alarm after this long, in case the clearing step was missed


def new_fault_state():
    return {
        "recent_temps": [],
        "setpoint": None,
        "cooldown": 0,          # stops one temperature jump being counted as several steps
        "fault_active": False,  # temperature fault: between the onset step and the clearing step
        "fault_seconds": 0,

        "ph_last": None,
        "ph_setpoint": None,
        "ph_cooldown": 0,
        "ph_active": False,     # pH fault: between the onset spike and the clearing spike
        "ph_seconds": 0,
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


def get_ph_step(state, sample):
    # Returns +1 or -1 if the pH error has just jumped up or down, otherwise 0
    error = sample.ph_mean - sample.ph_setpoint
    last_error = state["ph_last"]
    state["ph_last"] = error

    if last_error is None or sample.ph_setpoint != state["ph_setpoint"]:
        state["ph_setpoint"] = sample.ph_setpoint  # a setpoint change moves the error on purpose
        return 0

    if state["ph_cooldown"] > 0:
        state["ph_cooldown"] -= 1
        return 0

    change = error - last_error
    if abs(change) >= PH_STEP_THRESHOLD:
        state["ph_cooldown"] = PH_COOLDOWN_SECONDS
        return 1 if change > 0 else -1
    return 0


def update_fault_state(state, sample):
    # Latches the temperature fault between its onset step and its clearing step
    step = get_step(state, sample)

    if step == ONSET_DIRECTION:
        state["fault_active"] = True
        state["fault_seconds"] = 0
    elif step == -ONSET_DIRECTION:
        state["fault_active"] = False

    if state["fault_active"]:
        state["fault_seconds"] += 1
        if state["fault_seconds"] > MAX_FAULT_SECONDS:
            state["fault_active"] = False
    return step


def update_ph_state(state, sample):
    # Latches the pH fault between its onset spike (down) and its clearing spike (up)
    ph_step = get_ph_step(state, sample)

    if ph_step == -1:
        state["ph_active"] = True
        state["ph_seconds"] = 0
    elif ph_step == 1:
        state["ph_active"] = False

    if state["ph_active"]:
        state["ph_seconds"] += 1
        if state["ph_seconds"] > MAX_FAULT_SECONDS:
            state["ph_active"] = False
    return ph_step


def mask_recovery(z_scores):
    # Real faults make the temperature too cold and the heater too high. Recoveries after a fault
    # do the opposite: the temperature overshoots (hot) and/or the heater is pulled back (low).
    # So whenever the temperature is hot or the heater is low, ignore both.
    masked = dict(z_scores)
    if masked["temp_error"] > 0 or masked["heater_pwm"] < 0:
        masked["temp_error"] = 0.0
        masked["heater_pwm"] = 0.0
    return masked