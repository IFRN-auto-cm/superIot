import unittest
from unittest.mock import patch
from simulator import Device, send_device, URL, STATUS_URL
from urllib.error import URLError

class TestDevice(unittest.TestCase):
    def test_payload(self):
        device = Device('esp8266-001')
        for _ in range(1000):
            data = device.generate()
            self.assertEqual(data['id_cliente'], 'esp8266-001')
            self.assertIn(data['estado'], ('online', 'offline', 'desconhecido'))
            self.assertEqual(set(data['health']), {'RSSI', 'heap', 'stack', 'uptime'})
            for value in data['health'].values():
                self.assertIs(type(value), int)
            for key in ('heap', 'stack', 'uptime'):
                self.assertGreaterEqual(data['health'][key], 0)
    def test_offline(self):
        device = Device('esp8266-001')
        before = device.health.copy()
        with patch('simulator.random.choices', return_value=['offline']):
            self.assertEqual(device.generate()['health'], before)

    def test_separate_endpoints(self):
        payload = Device('esp8266-001').generate()
        with patch('simulator.send') as send:
            send_device(payload)
        self.assertEqual(send.call_count, 2)
        self.assertEqual(send.call_args_list[0].args, (
            {'id_cliente': payload['id_cliente'], 'health': payload['health']}, URL))
        self.assertEqual(send.call_args_list[1].args, (
            {'id_cliente': payload['id_cliente'], 'estado': payload['estado']}, STATUS_URL))

    def test_status_after_connection_failure(self):
        payload = Device('esp8266-001').generate()
        with patch('simulator.urlopen', side_effect=URLError('offline')) as request:
            send_device(payload)
        self.assertEqual(request.call_count, 2)
        self.assertEqual(request.call_args_list[1].args[0].full_url, STATUS_URL)

if __name__ == '__main__':
    unittest.main()
