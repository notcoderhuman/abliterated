import unittest

from scripts.lineage_index import classify


class PublisherHeaderTest(unittest.TestCase):
    def test_bnb_header(self):
        record = dict(id='RichardErkhov/Q', revision='abc', card_url='url', weight_files=1,
                      formats=['Safetensors'], lane='conversion-lineage-review')
        text = """Quantization made by Richard Erkhov.
[Github](https://github.com/RichardErkhov)
[Discord](https://discord.gg/pvy7H8DZMG)
[Request more models](https://github.com/RichardErkhov/quant_request)
Base - bnb 4bits
- Model creator: https://huggingface.co/Owner/
- Original model: https://huggingface.co/Owner/Base/
Original model description:
training information"""
        self.assertEqual(classify(record, text)['parent'], 'Owner/Base')
        awq = record | dict(formats=['AWQ', 'Safetensors'])
        card = text.replace('bnb 4bits', 'AWQ')
        self.assertEqual(classify(awq, card)['reason'], 'publisher-awq-header')
        for invalid in [card.replace('Base - AWQ', 'Other - AWQ'),
                        card.replace('Base - AWQ', 'Base - AWQ\nAdditional claims'), text]:
            self.assertEqual(classify(awq, invalid)['outcome'], 'manual')
        for changes in [dict(base_model='Other/Base'), dict(training_claim=True),
                        dict(id='Other/Q'), dict(base_model_relation='adapter')]:
            self.assertEqual(classify(record | changes, text)['outcome'], 'manual')
        for bad in ['Owner/', 'bnb', 'Original model description:']:
            self.assertEqual(classify(record, text.replace(bad, '', 1))['outcome'], 'manual')

    def test_source_retry_cooldown(self):
        from unittest.mock import MagicMock, patch
        from scripts import external_sources as sources
        cache = MagicMock()
        with patch.object(sources, 'read', return_value=cache), patch.object(
                sources.time, 'time', return_value=1000), patch.object(
                sources.time, 'sleep'), patch.object(sources, 'fetch') as fetch:
            for error in ('URLError', 'TimeoutError', 'HTTPError'):
                cache.get.return_value = dict(status='retry-later', error=error,
                                              attempted='1970-01-01T00:08:20+00:00')
                self.assertFalse(sources.scan('zenodo', 1))
            cache.get.return_value = dict(status='restricted')
            sources.scan('zenodo', 1)
            fetch.assert_not_called()
            cache.get.return_value = dict(status='retry-later', error='URLError',
                                          attempted='1970-01-01T00:00:00+00:00')
            fetch.side_effect = RuntimeError('retry due')
            with self.assertRaisesRegex(RuntimeError, 'retry due'):
                sources.scan('zenodo', 1)
