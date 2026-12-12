import time
import argparse
import xmlrpc.client
import pprint
import os
import logging
import paho.mqtt.client as mqtt
from paho.mqtt.enums import MQTTProtocolVersion
from paho.mqtt.enums import CallbackAPIVersion

import paho.mqtt.publish as publish
import configuration

logging.basicConfig(format=configuration.log_format, level=logging.INFO)
LOGGER = logging.getLogger(__name__)
LOGGER.setLevel(int(os.environ.get("MQTTLOGLEVEL", logging.INFO)))

address = "zeus"

sensors_proxy = xmlrpc.client.ServerProxy(f"http://localhost:{configuration.sensors_server_port}")
actors_proxy = xmlrpc.client.ServerProxy(f"http://localhost:{configuration.actors_server_port}")

LOGGER.info(f"address -> {address}")

def main(interval):
    mqttc = mqtt.Client(CallbackAPIVersion.VERSION2)
    mqttc.connect(address, 1883)
    mqttc.loop_start()
    while True:
        for proxy in (sensors_proxy, actors_proxy):
            try:
                received = proxy.get()
                for key in received:
                    if key == "moisture":
                        for index, value in enumerate(received[key], 1):
                            LOGGER.debug(f"growcontrol/{key}-{index} -> {value}")
                            mqttc.publish(f"growcontrol/{key}{index}", value)
                    else:
                        LOGGER.debug(f"growcontrol/{key} -> {received[key]!r}")
                        mqttc.publish(f"growcontrol/{key}", received[key])
            except Exception as e:
                print(f"{proxy}: {e}")
        time.sleep(interval)
    mqttc.loop_stop()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument("-t", dest="interval", default=60, type=int, help="send intervall in seconds")
    args = parser.parse_args()
    main(args.interval)