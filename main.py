import matplotlib.pyplot as plt
import paho.mqtt.client as mqtt
from mqtt_stream import connect_mqtt


MQTT_HOST = "engf0001.cs.ucl.ac.uk"
MQTT_PORT = 1883
TOPIC = "bioreactor_sim/nofaults/telemetry/summary"

def main():
    client = connect_mqtt(MQTT_HOST, MQTT_PORT, TOPIC)

if __name__ == "__main__":
    main()