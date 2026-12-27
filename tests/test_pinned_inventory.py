import unittest

from scripts.review_lineage import classify
from scripts.verify_qwen_metadata import compare_inventory


class EvidenceTests(unittest.TestCase):
    def test_ambiguous_parents_are_never_selected_by_name(self):
        for base, expected in [([], 'missing-parent'), (['a', 'b'], 'multiple-parents'),
                               ('a', 'check-derivative'), ('b', 'other-accepted-parent'),
                               ('c', 'different-parent')]:
            info = dict(id='a-GGUF', sha='1' * 40, cardData={'base_model': base})
            row = classify('a-GGUF', 'a', info, {}, {'a', 'b'})
            self.assertEqual(row['outcome'], expected)

    def test_existing_source_preserves_parent(self):
        info = dict(id='mirror', sha='1' * 40, cardData={'base_model': 'a'})
        row = classify('mirror', 'a', info, {'mirror': {'b'}}, {'a', 'b'})
        self.assertEqual(row['inventory_parents'], ['b'])
        self.assertEqual(row['outcome'], 'already-catalogued')

    def test_metadata_requires_matching_digest_size_and_revision(self):
        item = dict(path='model', size_bytes=7, sha256='a' * 64)
        remote = dict(sha='rev', siblings=[dict(rfilename='model', size=7, lfs={'sha256': 'a' * 64})])
        compare_inventory([item], remote, 'rev')
        for files in ([], [item, item], [dict(item, size_bytes=8)], [dict(item, sha256='b' * 64)]):
            with self.assertRaises(ValueError):
                compare_inventory(files, remote, 'rev')
        with self.assertRaises(ValueError):
            compare_inventory([item], remote, 'other')
