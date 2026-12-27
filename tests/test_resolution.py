import unittest
from scripts.resolve_evidence import evidence


class ConversionEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.item = dict(id='mradermacher/example-GGUF', revision='1' * 40,
                         base_model='publisher/example', lane='conversion-lineage-review',
                         formats=['GGUF'], weight_files=2)
        self.card = 'quantized_by: mradermacher\nweighted/imatrix quants of https://huggingface.co/publisher/example\n'

    def test_exact_inventory(self):
        key = ('publisher/example', self.item['revision'])
        self.assertEqual(evidence(self.item, {key}, None)[1], 'pinned-inventory')
        self.assertIsNone(evidence(self.item, {('publisher/example', 'old')}, self.card))
        self.assertIsNone(evidence(self.item, {key, ('another/base', 'old')}, self.card))

    def test_card_requires_explicit_unique_source(self):
        self.assertEqual(evidence(self.item, None, self.card)[1], 'publisher-conversion')
        for card in ('', self.card * 2, self.card.replace('publisher/', 'different/')):
            self.assertIsNone(evidence(self.item, None, card))

    def test_rejects_ambiguous_or_trained_sources(self):
        for changes in (dict(base_model=['a', 'b']), dict(training_claim=True),
                        dict(weight_files=0), dict(lane='merge-review')):
            self.assertIsNone(evidence(dict(self.item, **changes), None, self.card))
