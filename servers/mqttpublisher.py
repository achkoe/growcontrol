import time
import argparse
import xmlrpc.client
import json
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
        mmap = dict()
        try:
            mmap.update(sensors_proxy.get())
            mmap.update(actors_proxy.get())
        except Exception as e:
            print(f"Exception: {e}")
            continue
        
        mmap["temperature"] = format(mmap["temperature"], ".1f")
        mmap["humidity"] = format(mmap["humidity"], ".1f")
        message = json.dumps(mmap)
        LOGGER.debug(message)
        mqttc.publish(f"growcontrol", message)
        time.sleep(interval)
    mqttc.loop_stop()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument("-t", dest="interval", default=60, type=int, help="send intervall in seconds")
    args = parser.parse_args()
    main(args.interval)