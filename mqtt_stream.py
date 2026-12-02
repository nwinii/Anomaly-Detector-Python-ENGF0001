import paho.mqtt.client as mqtt


def connect_mqtt(host, port, topic):
    def on_connect(client, userdata, flags, reason_code, properties):
        if reason_code == 0:
            print("Connected to MQTT broker!")
        else:
            print(f"Failed to connect, return code {reason_code}")

        client.subscribe(topic)

    def on_disconnect(client, userdata, disconnect_flags, reason_code, properties):
        print(f"MQTT disconnected, reason: {reason_code}")

    def on_message(client, userdata, message):
        payload = message.payload.decode()
        print(payload)
    

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)

    client.on_connect = on_connect
    client.on_disconnect = on_disconnect
    client.on_message = on_message

    client.connect_async(host, port)
    client.loop_start()
    return client