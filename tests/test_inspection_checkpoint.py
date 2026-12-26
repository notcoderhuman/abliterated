import copy
import unittest
from unittest.mock import patch
from scripts import inspection_checkpoint as checkpoint


class InspectionCheckpointTests(unittest.TestCase):
    def test_restore_keeps_newer_committed_receipts_and_adds_cached_progress(self):
        files = {
            checkpoint.LEDGER: {'records': {'p/old': {'inspected_at': '2026-12-25', 'lane': 'manual'}}},
            checkpoint.CACHE: {'records': {
                'p/old': {'inspected_at': '2026-12-24', 'lane': 'stale'},
                'p/new': {'inspected_at': '2026-12-25', 'lane': 'needs-evidence-review'},
                'p/retry': {'attempted_at': '2026-12-25', 'error': '429'},
            }},
        }
        with patch.object(checkpoint, 'read', side_effect=lambda p, d: copy.deepcopy(files.get(p, d))), \
             patch.object(checkpoint, 'write', side_effect=lambda p, v: files.update({p: copy.deepcopy(v)})):
            restored = checkpoint.checkpoint(restore=True)
            checkpoint.checkpoint()
        self.assertEqual(restored['records']['p/old']['lane'], 'manual')
        self.assertEqual(len(restored['records']), 3)
        self.assertEqual(files[checkpoint.CACHE], restored)
        self.assertNotIn('data/sources/reviews.json', files)


if __name__ == '__main__':
    unittest.main()
