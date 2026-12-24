import unittest
from urllib.parse import urlparse
from scripts.hub import read


class HardwareDataTests(unittest.TestCase):
    def test_manufacturer_sources_and_capacity(self):
        records = read('data/hardware/components.json')
        self.assertEqual(len({r['id'] for r in records}), len(records))
        for r in records:
            self.assertIn(urlparse(r['source']).hostname, ['www.nvidia.com', 'docs.nvidia.com', 'www.amd.com', 'www.intel.com', 'www.apple.com', 'www.raspberrypi.com'])
            for field in ['ram_gib', 'vram_gib']:
                f = r[field]
                if f['value'] is not None:
                    self.assertGreater(f['value'], 0)
                    self.assertEqual(f['source'], r['source'])
            self.assertIsNone(r['backend_support']['value'])

    def test_laptop_and_desktop_are_distinct(self):
        hw = {r['id']: r for r in read('data/hardware/components.json')}
        self.assertEqual(hw['rtx-4090']['vram_gib']['value'], 24)
        self.assertEqual(hw['rtx-4090-laptop']['vram_gib']['value'], 16)
        self.assertNotEqual(hw['rtx-4090']['variant'], hw['rtx-4090-laptop']['variant'])

    def test_unified_memory_is_not_dedicated_vram(self):
        for r in read('data/hardware/components.json'):
            if r['unified_memory']:
                self.assertIsNone(r['vram_gib']['value'])

    def test_no_fabricated_measurements(self):
        self.assertEqual(read('data/benchmarks/measurements.json'), [])

    def test_m1_max_bandwidth_keeps_bytes_and_upper_bound(self):
        records = {r['id']: r for r in read('data/hardware/components.json')}
        m1 = records['m1-max-64']
        bandwidth = m1['bandwidth_gbps']
        self.assertEqual(bandwidth['value'], 400)
        self.assertEqual(bandwidth['unit'], 'GB/s')
        self.assertEqual(bandwidth['qualifier'], 'up-to')
        self.assertEqual(bandwidth['source'], m1['source'])
        self.assertEqual(bandwidth['provenance'], 'publisher-reported')
        self.assertEqual(m1['ram_gib']['value'], 64)
        self.assertTrue(m1['unified_memory'])
        self.assertIsNone(m1['vram_gib']['value'])
