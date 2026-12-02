from dataclasses import dataclass
import json

"""
Example of one second of json data:

{
    "window": {"start": 1794842302, "end": 1794842303, "seconds": 1, "samples": 11},
    "temperature_C": {"mean": 29.99066868713572, "min": 29.90080577642732, "max": 30.061760883079785},
    "pH": {"mean": 5.053657183474631, "min": 5.009077017190612, "max": 5.090807322044645},
    "rpm": {"mean": 1006.9582298071705, "min": 991.8682629737552, "max": 1035.0202472168608},
    "actuators_avg": {"heater_pwm": 0.46461709147324637, "motor_pwm": 0.8515963796167899, "acid_pwm": 0.0007687214996582638, "base_pwm": 0.0},
    "dosing_l": {"acid": 6.229042007818907e-05, "base": 3.323338554984632e-05},
    "heater_energy_Wh": 0.018445933041116646,
    "photoevents": 37, 
    "setpoints": {"temperature_C": 30.0, "pH": 5.0, "rpm": 1000.0},
    "faults": {"last_active": [], "counts": {}}
}

"""

@dataclass
class TelemetryData:
    # Values for one second of JSON data received

    # Window
    window_start: int
    window_end: int
    window_seconds: int
    window_samples: int

    # Temperature
    temperature_mean: float
    temperature_min: float
    temperature_max: float

    # pH
    ph_mean: float
    ph_min: float
    ph_max: float

    # RPM
    rpm_mean: float
    rpm_min: float
    rpm_max: float

    # Actuator averages
    heater_pwm: float
    motor_pwm: float
    acid_pwm: float
    base_pwm: float

    # Acid dosing
    acid_dosing_l: float
    base_dosing_l: float

    # Heater energy
    heater_energy: float

    # Photoevents
    photoevents: int

    # Setpoints
    temp_setpoint: float
    ph_setpoint: float
    rpm_setpoint: float

    # Faults
    active_faults: list[str]
    last_active_fault: str
    fault_count: int

def build_telemetry_data(data):
    # Copy the JSON data values into a telemetry data object

    active_faults=data["faults"]["last_active"]

    return TelemetryData(
        window_start=data["window"]["start"],
        window_end=data["window"]["end"],
        window_seconds=data["window"]["seconds"],
        window_samples=data["window"]["samples"],

        temperature_mean=data["temperature_C"]["mean"],
        temperature_min=data["temperature_C"]["min"],
        temperature_max=data["temperature_C"]["max"],

        ph_mean=data["pH"]["mean"],
        ph_min=data["pH"]["min"],
        ph_max=data["pH"]["max"],

        rpm_mean=data["rpm"]["mean"],
        rpm_min=data["rpm"]["min"],
        rpm_max=data["rpm"]["max"],

        heater_pwm=data["actuators_avg"]["heater_pwm"],
        motor_pwm=data["actuators_avg"]["motor_pwm"],
        acid_pwm=data["actuators_avg"]["acid_pwm"],
        base_pwm=data["actuators_avg"]["base_pwm"],

        acid_dosing_l=data["dosing_l"]["acid"],
        base_dosing_l=data["dosing_l"]["base"],

        heater_energy=data["heater_energy_Wh"],

        photoevents=data["photoevents"],

        temp_setpoint=data["setpoints"]["temperature_C"],
        ph_setpoint=data["setpoints"]["pH"],
        rpm_setpoint=data["setpoints"]["rpm"],

        active_faults=data["faults"]["last_active"],
        last_active_fault=active_faults[-1] if active_faults else None,
        fault_count=len(active_faults),
    )

def parse_telemetry_data(payload):
    return build_telemetry_data(json.loads(payload))