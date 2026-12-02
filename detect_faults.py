from queue import Queue
from detector import get_score, get_z_scores, is_anomaly
from mqtt_stream import connect_mqtt

 
MQTT_HOST = "engf0001.cs.ucl.ac.uk"
MQTT_PORT = 1883
TOPIC = "bioreactor_sim/single_fault/telemetry/summary"
 
# Paste the (mean, std) values you calculated from the nofaults stream
BASELINE = {
    "temp_error": (0.0002, 0.0145),
    "ph_error": (0.0057, 0.1390),
    "rpm_error": (-0.0095, 5.2539),
    "heater_pwm": (0.4630, 0.0032),
}
 
 
def main():
    message_queue = Queue()
    client = connect_mqtt(MQTT_HOST, MQTT_PORT, TOPIC, message_queue)
 
    try:
        while True:
            sample = message_queue.get()
            z_scores = get_z_scores(sample, BASELINE)
            score = get_score(z_scores)
            worst = max(z_scores, key=lambda name: abs(z_scores[name]))
 
            status = "ALARM" if is_anomaly(score) else "ok   "
            print(f"t={sample.window_end}  {status}  score {score:5.1f}  "
                  f"(largest: {worst})  true faults: {sample.last_active_fault}")
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        client.disconnect()
        client.loop_stop()
 
 
if __name__ == "__main__":
    main()