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

    def test_mlx_tool_and_label_must_match_declared_source(self):
        record = dict(self.record, id="mlx-community/test", formats=["MLX"])
        text = "Example was\nconverted to MLX format from [org/model](https://huggingface.co/org/model) using mlx-lm version 1"
        self.assertEqual(classify(record, text)["outcome"], "confirmed-conversion")
        for changed in (text.replace("mlx-lm", "llama.cpp"), text.replace("[org/model]", "[org/other]"), text * 2):
            self.assertEqual(classify(record, changed)["outcome"], "conflict")
        self.assertEqual(classify(dict(record, training_claim=True), text)["outcome"], "manual")

    def test_bartowski_requires_quantizer_credit(self):
        record = dict(self.record, id="bartowski/test")
        text = "---\nquantized_by: bartowski\n---\nllama.cpp\nOriginal model: https://huggingface.co/org/model"
        self.assertEqual(classify(record, text)["outcome"], "confirmed-conversion")
        self.assertEqual(classify(record, text.replace("bartowski","other"))["outcome"], "manual")
