import unittest

from scripts.lineage_index import classify


class PinnedSectionTests(unittest.TestCase):
    def setUp(self):
        self.record = dict(id='mradermacher/test', revision='1' * 40, base_model='org/model',
                           card_url='https://huggingface.co/mradermacher/test', formats=['GGUF'],
                           lane='conversion-lineage-review', weight_files=2)
        self.header = '---\nquantized_by: mradermacher\ntags:\n- fine tune\n---\n'
        self.statement = 'static quants of https://huggingface.co/org/model\n'

    def test_original_tags_are_separate_from_conversion_claim(self):
        row = classify(self.record, self.header + self.statement)
        self.assertEqual(row['outcome'], 'confirmed-conversion')
        self.assertEqual(row['confidence'], 'corroborated')

    def test_parent_mismatch_or_multiple_sources(self):
        for text in (self.statement.replace('org/', 'other/'), self.statement * 2):
            self.assertEqual(classify(self.record, self.header + text)['outcome'], 'conflict')

    def test_no_identity_from_filename_or_metadata_only(self):
        self.assertEqual(classify(self.record, self.header)['outcome'], 'manual')
        self.assertEqual(classify(dict(self.record, weight_files=0), self.header + self.statement)['outcome'], 'manual')
        self.assertEqual(classify(self.record, self.header + 'fine tune\n' + self.statement)['outcome'], 'manual')
