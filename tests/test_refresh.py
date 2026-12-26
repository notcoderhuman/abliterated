import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError
from scripts.hub import Hub, now
from scripts.catalogue import materialize, recent_conversion_receipt, conversions
from scripts.audit_links import audit


class RefreshTests(unittest.TestCase):
    def test_link_audit_resume_is_bound_to_exact_file_inventory(self):
        files = {'data/quantizations/variants.json': [{'repository': 'p/model', 'revision': 'a'*40,
                 'files': [{'path': 'model.gguf', 'size_bytes': 20}]}]}
        hub = MagicMock()
        hub.json.return_value = {'siblings': [{'rfilename': 'model.gguf', 'size': 20}]}
        with patch('scripts.audit_links.Hub', return_value=hub), \
             patch('scripts.audit_links.read', side_effect=lambda path, default=None: files.get(path, default)), \
             patch('scripts.audit_links.write', side_effect=lambda path, value: files.update({path: value})):
            audit()
            audit(resume=True)
            self.assertEqual(hub.json.call_count, 1)
            files['data/quantizations/variants.json'][0]['files'][0]['size_bytes'] = 30
            with self.assertRaises(SystemExit):
                audit(resume=True)
            self.assertEqual(hub.json.call_count, 2)

    def test_parallel_inventory_audit_persists_successes_and_failures(self):
        files = {'data/quantizations/variants.json': [
            {'repository': name, 'revision': 'a' * 40, 'files': [{'path': 'weights', 'size_bytes': 20}]}
            for name in ['p/c', 'p/a', 'p/b']]}
        hub = MagicMock()
        def fetch(url):
            if '/p/b/' in url:
                raise RuntimeError('temporary failure')
            return {'siblings': [{'rfilename': 'weights', 'size': 20}]}
        hub.json.side_effect = fetch
        with patch('scripts.audit_links.Hub', return_value=hub), \
             patch('scripts.audit_links.read', side_effect=lambda path, default=None: files.get(path, default)), \
             patch('scripts.audit_links.write', side_effect=lambda path, value: files.update({path: value})):
            with self.assertRaises(SystemExit):
                audit(workers=3)
        receipts = files['data/sources/link-audit.json']['results']
        self.assertEqual([r['repository'] for r in receipts], ['p/a', 'p/b', 'p/c'])
        self.assertEqual([r['status'] for r in receipts], ['inventory-confirmed', 'unavailable', 'inventory-confirmed'])

    def test_conversion_resume_requires_recent_persisted_inventory(self):
        receipt = {'id': 'q/model', 'checkpoint_id': 'p/model', 'revision': 'a'*40,
                   'status': 'inventory-collected', 'variants': 1, 'checked_at': now()}
        variant = {'repository': 'q/model', 'checkpoint_id': 'p/model', 'revision': 'a'*40}
        self.assertTrue(recent_conversion_receipt(receipt, None, [variant]))
        self.assertFalse(recent_conversion_receipt(receipt, None, []))
        self.assertFalse(recent_conversion_receipt({**receipt, 'checked_at': '2020-01-01T00:00:00Z'}, None, [variant]))
        self.assertFalse(recent_conversion_receipt({**receipt, 'status': 'failed'}, None, [variant]))

    def test_conversion_failure_preserves_receipt_and_fails_refresh(self):
        files = {'data/sources/reviews.json': [{'id': 'p/model'}]}
        hub = MagicMock()
        hub.pages.return_value = [([{'id': 'q/model'}], 't')]
        hub.get.side_effect = RuntimeError('API unavailable')
        with patch('scripts.catalogue.Hub', return_value=hub), \
             patch('scripts.catalogue.read', side_effect=lambda path, default=None: files.get(path, default)), \
             patch('scripts.catalogue.write', side_effect=lambda path, value: files.update({path: value})):
            with self.assertRaisesRegex(SystemExit, 'API unavailable'):
                conversions()
        self.assertEqual(files['data/sources/conversion-audit.json']['entries'][0]['status'], 'failed')

    def test_retry_after_long_cooldown_is_not_ignored(self):
        err = HTTPError('https://huggingface.co/api/models', 429, 'Limited', {'Retry-After': '177'}, None)
        response = MagicMock()
        response.__enter__.return_value = response
        response.read.return_value = b'[]'
        response.headers = {}
        elapsed = []

        def request(*args, **kwargs):
            if not elapsed:
                raise err
            self.assertEqual(sum(elapsed), 177)
            return response

        with patch('scripts.hub.read', return_value=None), patch('scripts.hub.write'), \
                patch('scripts.hub.urlopen', side_effect=request) as fetch, \
                patch('scripts.hub.time.sleep', side_effect=lambda seconds: elapsed.append(seconds) if seconds else None):
            self.assertEqual(Hub(delay=0).json('https://huggingface.co/api/models'), [])
            self.assertEqual(fetch.call_count, 2)
            self.assertTrue(all(seconds <= 30 for seconds in elapsed))

    def test_excessive_cooldown_stops_without_early_retry(self):
        err = HTTPError('https://huggingface.co/api/models', 429, 'Limited', {'Retry-After': '901'}, None)
        with patch('scripts.hub.read', return_value=None), patch('scripts.hub.urlopen', side_effect=err), patch('scripts.hub.time.sleep'):
            with self.assertRaisesRegex(RuntimeError, 'cooldown'):
                Hub().get('https://huggingface.co/api/models')

    def test_nonretryable_http_error_is_not_retried(self):
        err = HTTPError('https://huggingface.co/api/models', 404, 'Missing', {}, None)
        with patch('scripts.hub.read', return_value=None), patch('scripts.hub.urlopen', side_effect=err) as request, patch('scripts.hub.time.sleep'):
            with self.assertRaises(HTTPError):
                Hub().get('https://huggingface.co/api/models')
            self.assertEqual(request.call_count, 1)

    def test_revision_and_evidence_are_required(self):
        snap = {'info': {'sha': 'b'*40}, 'card': {'text': 'no evidence'}, 'config': {}}
        review = {'revision': 'a'*40, 'evidence_anchor': 'orthogonalized weights'}
        with self.assertRaisesRegex(ValueError, 'revision'):
            materialize(review, snap)
        snap['info']['sha'] = 'a'*40
        with self.assertRaisesRegex(ValueError, 'anchor'):
            materialize(review, snap)
