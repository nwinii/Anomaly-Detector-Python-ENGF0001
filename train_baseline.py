# Collects fault-free messages, then prints the baseline mean and std

from queue import Empty, Queue

from baseline import calculate_baseline
from mqtt_stream import connect_mqtt

MQTT_HOST = "engf0001.cs.ucl.ac.uk"
MQTT_PORT = 1883
TOPIC = "bioreactor_sim/nofaults/telemetry/summary"
TRAIN_SAMPLES = 20 # 2 hours


def main():
    message_queue = Queue()
    client = connect_mqtt(MQTT_HOST, MQTT_PORT, TOPIC, message_queue)

    samples = []
    while len(samples) < TRAIN_SAMPLES:
        try:
            samples.append(message_queue.get(timeout=10))
        except Empty:
            print("No data for 10 seconds. Are you on the UCL network or VPN?")
            break
        print(f"Collected {len(samples)}/{TRAIN_SAMPLES}", end="\r")

    client.disconnect()
    client.loop_stop()

    if len(samples) < 2:
        return

    print()
    baseline = calculate_baseline(samples)
    for name, (mean, std) in baseline.items():
        print(f"{name:11} mean {mean:10.4f}   std {std:.4f}")


if __name__ == "__main__":
    main()