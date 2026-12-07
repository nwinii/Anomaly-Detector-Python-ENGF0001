import matplotlib.pyplot as plt
import paho.mqtt.client as mqtt
from mqtt_stream import connect_mqtt
from queue import Queue
from dashboard import run_dashboard


MQTT_HOST = "engf0001.cs.ucl.ac.uk"
MQTT_PORT = 1883
TOPIC = "bioreactor_sim/variable_setpoints/telemetry/summary"

def main():
    message_queue = Queue()
    client = connect_mqtt(MQTT_HOST, MQTT_PORT, TOPIC, message_queue)
    run_dashboard(message_queue)

if __name__ == "__main__":
    main()