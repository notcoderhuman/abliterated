import unittest

from scripts.review_workspace import ACTIONS, VERSION, duplicate_groups, validate_batch


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.pin = 'a' * 40
        self.source = dict(id='owner/model', revision=self.pin, receipt='snapshot',
                           source='https://huggingface.co/owner/model/blob/' + self.pin + '/README.md')
        self.item = dict(self.source, restricted=False, weight_files=2, duplicates=[])
        self.data = dict(items=[self.item], groups=[])
        self.row = dict(self.source, action='defer', reviewer='fixture',
                        reviewed_at='2026-01-01T01:00:00Z', evidence='Pinned declaration',
                        confidence='high', notes='Check provenance', parent='owner/base')

    def check(self, *rows):
        return validate_batch(dict(schema=VERSION, decisions=list(rows)), self.data)

    def test_rejects_stale_provenance_and_incomplete_notes(self):
        for field, value in [('source', 'https://invalid.example'), ('id', 'new/item'),
                             ('receipt', 'changed'), ('revision', 'b' * 40),
                             ('reviewer', ' '), ('notes', ''), ('evidence', ''),
                             ('action', 'publish'), ('confidence', 'guess'),
                             ('reviewed_at', '2026-01-02'), ('unrecognized', True)]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.check(self.row | {field: value})
        with self.assertRaises(ValueError):
            self.check(self.row, self.row)
        with self.assertRaises(ValueError):
            self.check()

    def test_original_and_conversion_require_evidence(self):
        for action in ACTIONS.keys() - {'mirror', 'restricted'}:
            self.assertEqual(self.check(self.row | dict(action=action)), 1)
        for action in ['original', 'conversion']:
            row = self.row | dict(action=action)
            for patch in [dict(parent=''), dict(parent='OWNER/model'), dict(parent='../base'),
                          dict(confidence='medium')]:
                with self.assertRaises(ValueError):
                    self.check(row | patch)
        self.item['weight_files'] = 0
        with self.assertRaises(ValueError):
            self.check(self.row | dict(action='original'))

    def test_access_receipt_does_not_authorize_publication(self):
        with self.assertRaises(ValueError):
            self.check(self.row | dict(action='restricted'))
        self.item.update(restricted=True, revision=None)
        for action in ACTIONS:
            row = self.row | dict(revision=None, action=action)
            if action in ('request', 'restricted', 'defer'):
                self.assertEqual(self.check(row), 1)
            else:
                with self.assertRaises(ValueError):
                    self.check(row)

    def test_matching_complete_file_sets_and_revision_are_required(self):
        def variant(repo, hashes):
            return dict(id=repo + ':test', repository=repo, revision=self.pin,
                        files=[dict(sha256=value) for value in hashes])
        a, b = 'a' * 64, 'b' * 64
        original = variant('owner/base', [a, b])
        row = self.row | dict(action='mirror')
        for hashes in [[a], [a, None], [b, b], []]:
            self.assertEqual(duplicate_groups([original, variant('owner/model', hashes)]), [])
            with self.assertRaises(ValueError):
                self.check(row)
        self.data['groups'] = duplicate_groups([original, variant('owner/model', [b, a])])
        self.item['duplicates'] = [0]
        self.assertEqual(self.check(row), 1)
        self.data['groups'][0]['members'][1]['revision'] = 'c' * 40
        with self.assertRaises(ValueError):
            self.check(row)
