import os
import time
import random
import json
import logging
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
URL = os.getenv('API_URL', 'http://api:5000/interno/dados_mqtt')
STATUS_URL = os.getenv('STATUS_API_URL', 'http://api:5000/interno/status_mqtt')
INTERVAL = float(os.getenv('SIM_INTERVAL', '10'))
IDS = list(dict.fromkeys(x.strip() for x in os.getenv('SIM_DEVICE_IDS', 'esp8266-001,esp8266-002').split(',') if x.strip()))

class Device:
    def __init__(self, identifier):
        self.identifier = identifier
        self.health = {'RSSI': -45, 'heap': 32768, 'stack': 4096, 'uptime': 0}
        self.started = time.monotonic()
        self.state = 'online'

    def generate(self):
        previous = self.state
        self.state = random.choices(['online', 'offline', 'desconhecido'], [85, 10, 5])[0]
        if self.state == 'online':
            if previous != 'online' and random.random() < .25:
                self.started = time.monotonic()
            for key, step, low, high in [('RSSI', 5, -90, -30), ('heap', 500, 20000, 40000), ('stack', 100, 2000, 4096)]:
                self.health[key] = max(low, min(high, self.health[key] + random.randint(-step, step)))
            self.health['uptime'] = int(time.monotonic() - self.started)
        return {'id_cliente': self.identifier, 'estado': self.state, 'health': self.health.copy()}

def send(payload, url=URL):
    body = json.dumps(payload).encode()
    request = Request(url, data=body, headers={'Content-Type': 'application/json'}, method='POST')
    try:
        with urlopen(request, timeout=3) as response:
            logging.info('HTTP %s | %s | %s', response.status, body.decode(), response.read(1024).decode(errors='replace'))
    except HTTPError as exc:
        logging.warning('HTTP %s | %s | %s', exc.code, body.decode(), exc.read(1024).decode(errors='replace'))
    except (URLError, TimeoutError, OSError) as exc:
        logging.warning('API indisponível | %s | %s', body.decode(), exc)

def send_device(payload):
    send({'id_cliente': payload['id_cliente'], 'health': payload['health']}, URL)
    send({'id_cliente': payload['id_cliente'], 'estado': payload['estado']}, STATUS_URL)

def main():
    if INTERVAL <= 0 or not IDS:
        raise ValueError('Configure intervalo positivo e pelo menos um dispositivo')
    devices = [Device(identifier) for identifier in IDS]
    index = 0
    deadline = time.monotonic()
    while True:
        send_device(devices[index].generate())
        index = (index + 1) % len(devices)
        deadline += INTERVAL
        if deadline < time.monotonic():
            deadline = time.monotonic() + INTERVAL
        time.sleep(max(0, deadline - time.monotonic()))

if __name__ == '__main__':
    main()
