import copy
import unittest
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch

from scripts import review_candidates as review
from scripts import hub as transport


class CandidateReviewTests(unittest.TestCase):
    def test_atomic_progress_write_recovers_from_transient_windows_lock(self):
        replace = Path.replace
        attempts = []
        def temporarily_locked(source, target):
            attempts.append(source)
            if len(attempts) == 1:
                raise PermissionError('File is temporarily open')
            return replace(source, target)
        with tempfile.TemporaryDirectory() as directory, \
             patch.object(transport, 'ROOT', Path(directory)), \
             patch.object(Path, 'replace', temporarily_locked), \
             patch.object(transport.time, 'sleep'):
            transport.write('progress.json', {'records': {'p/model': 'retained'}})
            self.assertEqual(transport.read('progress.json')['records'], {'p/model': 'retained'})
        self.assertEqual(len(attempts), 2)

    def test_signals_are_not_acceptance_and_conversions_keep_lineage_queue(self):
        hub = Mock()
        hub.json.return_value = {
            'sha': 'a' * 40, 'tags': ['gguf'],
            'siblings': [{'rfilename': 'weights-Q4_K_M.gguf'}],
            'cardData': {'base_model': 'source/checkpoint'},
        }
        hub.get.return_value = {'text': 'This is an abliterated checkpoint.'}
        result = review.inspect({'id': 'publisher/model'}, hub)
        self.assertEqual(result['status'], 'unverified')
        self.assertEqual(result['lane'], 'conversion-lineage-review')
        self.assertEqual(result['base_model'], 'source/checkpoint')
        self.assertIn('/' + 'a' * 40 + '/', result['card_url'])

    def test_resume_retries_failure_skips_unchanged_and_preserves_review(self):
        candidates = [{'id': name} for name in ['p/reviewed', 'p/done', 'p/retry', 'p/new']]
        state = {'records': {
            'p/done': {'fingerprint': review.fingerprint(candidates[1]),
                       'lane': 'needs-evidence-review', 'error': None},
            'p/retry': {'fingerprint': review.fingerprint(candidates[2]),
                        'lane': 'retry-required', 'error': 'HTTP 429'},
        }}
        reviews = [{'id': 'P/Reviewed', 'status': 'publisher-claimed', 'evidence_anchor': 'manual'}]
        files = {review.STATE: state, 'data/candidates/queue.json': candidates,
                 'data/sources/reviews.json': copy.deepcopy(reviews)}
        def inspect(candidate, hub):
            return {'id': candidate['id'], 'fingerprint': review.fingerprint(candidate),
                    'lane': 'needs-evidence-review', 'status': 'unverified', 'error': None}
        def write(path, value):
            files[path] = copy.deepcopy(value)
        with patch.object(review, 'read', side_effect=lambda path, default: files.get(path, default)), \
             patch.object(review, 'write', side_effect=write), \
             patch.object(review, 'inspect', side_effect=inspect) as inspect_mock:
            review.process(hub=Mock())
            self.assertEqual([call.args[0]['id'] for call in inspect_mock.call_args_list],
                             ['p/retry', 'p/new'])
            review.process(hub=Mock())
            self.assertEqual(inspect_mock.call_count, 2)
        self.assertEqual(files['data/sources/reviews.json'], reviews)
        self.assertEqual(files[review.STATE]['summary']['remaining_source_inspection'], 0)

    def test_failed_requests_are_persisted_without_claiming_processed(self):
        files = {'data/candidates/queue.json': [{'id': 'p/model'}]}
        with patch.object(review, 'read', side_effect=lambda path, default: files.get(path, default)), \
             patch.object(review, 'write', side_effect=lambda path, value: files.update({path: copy.deepcopy(value)})), \
             patch.object(review, 'inspect', side_effect=RuntimeError('Rate limited')):
            review.process(hub=Mock())
        self.assertEqual(files[review.STATE]['summary']['remaining_source_inspection'], 1)
        self.assertEqual(files[review.STATE]['records']['p/model']['status'], 'unverified')
        self.assertEqual(files[review.STATE]['records']['p/model']['error'], 'Rate limited')

    def test_changed_metadata_reopens_inspection_but_download_counts_do_not(self):
        original = {'id': 'p/model', 'last_modified': '2026-01-01', 'downloads': 1}
        self.assertEqual(review.fingerprint(original), review.fingerprint({**original, 'downloads': 2}))
        self.assertNotEqual(review.fingerprint(original),
                            review.fingerprint({**original, 'last_modified': '2026-02-01'}))


if __name__ == '__main__':
    unittest.main()
