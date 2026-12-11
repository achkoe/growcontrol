import time
import xmlrpc.client
import paho.mqtt.client as mqtt
from paho.mqtt.enums import MQTTProtocolVersion
from paho.mqtt.enums import CallbackAPIVersion

import paho.mqtt.publish as publish
import configuration

addr = "192.168.178.147"
addr = "localhost"


sensors_proxy = xmlrpc.client.ServerProxy(f"http://localhost:{configuration.sensors_server_port}")
actors_proxy = xmlrpc.client.ServerProxy(f"http://localhost:{configuration.actors_server_port}")

mqttc = mqtt.Client(CallbackAPIVersion.VERSION2)
mqttc.connect(addr)
mqttc.loop_start()
while True:
    for proxy in (sensors_proxy, actors_proxy):
        try:
            received = proxy.get()
            print(received)
            for key in received:
                mqttc.publish(f"growcontrol/{key}", received[key])
        except Exception as e:
            print(f"{proxy}: {e}")
    time.sleep(2)
mqttc.loop_stop()