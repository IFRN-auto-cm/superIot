import unittest
from unittest.mock import patch
from simulator import Device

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

if __name__ == '__main__':
    unittest.main()
