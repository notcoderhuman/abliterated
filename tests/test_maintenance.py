import unittest
from scripts.maintenance_review import gaps


class MaintenanceTests(unittest.TestCase):
    def test_exact_repository_and_pin_required(self):
        model = dict(id='a/b', revision='1', source_url='url',
                     license=dict(value=None), parameter_count=dict(value=123))
        original = dict(repository='a/b', checkpoint_id='a/b', revision='1')
        for variant in [original | dict(repository='c/d'), original | dict(revision='2')]:
            self.assertEqual(list(gaps([model], [variant]))[0]['missing'],
                             ['license', 'direct_inventory'])
        self.assertEqual(list(gaps([model], [original]))[0]['missing'], ['license'])
