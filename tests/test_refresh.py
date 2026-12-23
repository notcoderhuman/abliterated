import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError
from scripts.hub import Hub
from scripts.catalogue import materialize


class RefreshTests(unittest.TestCase):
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
