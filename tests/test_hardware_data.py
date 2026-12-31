import unittest
from urllib.parse import urlparse
from scripts.hub import read


class HardwareDataTests(unittest.TestCase):
    def test_manufacturer_sources_and_capacity(self):
        records = read('data/hardware/components.json')
        self.assertEqual(len({r['id'] for r in records}), len(records))
        boards = {
            'rx-6650-xt': ('Radeon-RX-6650-XT-MECH-2X-8G', 8),
            'rtx-2070-super': ('GeForce-RTX-2070-SUPER-VENTUS-OC', 8),
            'rtx-2060-super': ('geforce-rtx-2060-super-ventus-oc', 8),
            'gtx-1650-super': ('GeForce-GTX-1650-SUPER-VENTUS-XS', 4),
            'gtx-1660': ('GeForce-GTX-1660-VENTUS-XS-6G-OC', 6),
        }
        self.assertTrue(boards.keys() <= {r['id'] for r in records})
        for r in records:
            if r['id'] in boards:
                board, capacity = boards[r['id']]
                self.assertEqual(r['source'], f'https://www.msi.com/Graphics-Card/{board}/Specification')
                self.assertEqual(r['vram_gib']['value'], capacity)
                self.assertEqual(r['variant'], 'desktop')
            if r['id'] == 'surface-pro-11-x-plus-16':
                self.assertEqual(r['source'], 'https://learn.microsoft.com/en-us/surface/tech-specs/surface-pro-snapdragon-tech-specs')
                self.assertEqual(r['architecture']['value'], 'arm64')
                self.assertEqual(r['ram_gib']['value'], 16)
                self.assertIsNone(r['backend_support']['value'])
            if r['id'] == 'ryzen-ai-9-365':
                self.assertIsNone(r['vram_gib']['value'])
                self.assertIsNone(r['ram_gib']['value'])
            m5 = r['id'].startswith(('m5-pro-', 'm5-max-'))
            if m5:
                self.assertEqual(r['source'], 'https://support.apple.com/en-us/148301')
                self.assertEqual(r['manufacturer'], 'Apple')
                self.assertIn('ram_gib', r['source_check']['confirmed'])
            self.assertIn(urlparse(r['source']).hostname, ['support.apple.com'] if m5 else [
                'www.nvidia.com', 'docs.nvidia.com', 'www.amd.com', 'www.intel.com', 'www.apple.com',
                'www.raspberrypi.com', 'www.qualcomm.com', 'aws.amazon.com', 'cloud.google.com'] + (['www.msi.com'] if r['id'] in boards else []) + (['learn.microsoft.com'] if r['id'] == 'surface-pro-11-x-plus-16' else []))
            self.assertRegex(r['checked_at'], r'^\d{4}-\d{2}-\d{2}$')
            self.assertIn('source_check', r)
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

    def test_published_bandwidth_was_found_on_its_source(self):
        for r in read('data/hardware/components.json'):
            check = r['source_check']
            if r['bandwidth_gbps']['value'] is not None and check.get('http_status') is not None:
                self.assertIn('bandwidth_gbps', check['confirmed'], r['id'])
            if 'vram_gib' in check['unconfirmed'] or 'ram_gib' in check['unconfirmed']:
                self.assertTrue(check['manual_review_required'], r['id'])

    def test_laptop_variants_carry_no_shared_performance_numbers(self):
        hw = {r['id']: r for r in read('data/hardware/components.json')}
        for r in hw.values():
            if r['variant'] == 'laptop' and r['kind'] == 'gpu':
                self.assertIsNone(r['bandwidth_gbps']['value'], r['id'])
                self.assertTrue(any('OEM' in n for n in r['notes']), r['id'])
        self.assertEqual(hw['rtx-3050-laptop-6']['variant'], 'laptop')
        self.assertEqual(hw['rtx-3050-8']['variant'], 'desktop')

    def test_cloud_instances_keep_separate_accelerators(self):
        for r in read('data/hardware/components.json'):
            if r['kind'] == 'cloud':
                self.assertGreaterEqual(r['gpu_count'], 1)
                self.assertTrue(any('not pooled' in n for n in r['notes']))

    def test_coverage_spans_required_platforms(self):
        records = read('data/hardware/components.json')
        makers = {r['manufacturer'] for r in records}
        self.assertTrue({'NVIDIA', 'AMD', 'Intel', 'Apple', 'Qualcomm'} <= makers)
        variants = {r['variant'] for r in records}
        self.assertTrue({'desktop', 'laptop', 'workstation', 'datacenter', 'unified', 'cloud', 'mobile'} <= variants)

    def test_runtime_matrix_is_sourced(self):
        matrix = read('data/hardware/runtime-matrix.json')
        ids = {r['id'] for r in matrix['runtimes']}
        self.assertTrue({'llama.cpp', 'ollama', 'lm-studio', 'mlx', 'transformers', 'vllm', 'sglang', 'exllamav2'} <= ids)
        for runtime in matrix['runtimes']:
            self.assertTrue(runtime['source'].startswith('https://'))
            for backend in runtime['backends']:
                self.assertIn(backend['level'], {'native', 'experimental', 'community'})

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
