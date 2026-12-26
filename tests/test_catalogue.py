import copy
import json
import unittest
from unittest.mock import patch
from scripts.catalogue import fact, group_gguf, make_variants, materialize, lineage_eligible, claims_further_training
from scripts.hub import Hub, read, safe_url
from scripts.validate import validate_data
from scripts.generate import escape


class CatalogueTests(unittest.TestCase):
    def test_gpt_oss_expert_aliases_preserve_moe_and_unknown_active_parameters(self):
        review = {'id': 'publisher/model', 'revision': 'a' * 40,
                  'base_model': 'base/model', 'status': 'publisher-claimed',
                  'method': 'Directional ablation', 'evidence_anchor': 'ablation',
                  'summary': 'Publisher claim', 'reviewed_at': '2026-12-24T00:00:00Z',
                  'model_type': 'language', 'input_modalities': ['text'], 'capabilities': []}
        snapshot = {'info': {'id': review['id'], 'sha': review['revision'],
                            'siblings': [{'rfilename': 'model.safetensors', 'size': 100}]},
                    'card': {'text': 'ablation', 'retrieved_at': review['reviewed_at']},
                    'config': {'model_type': 'gpt_oss', 'num_local_experts': 32,
                               'experts_per_token': 4, 'num_hidden_layers': 24}}
        model, _ = materialize(review, snapshot)
        self.assertEqual(model['density']['value'], 'moe')
        self.assertEqual(model['dimensions']['value']['num_experts'], 32)
        self.assertEqual(model['dimensions']['value']['num_experts_per_tok'], 4)
        self.assertIsNone(model['active_parameters']['value'])

    def test_unknown_is_not_zero(self):
        self.assertEqual(fact()['provenance'], 'unknown')
        self.assertEqual(fact(0, 'https://huggingface.co')['value'], 0)

    def test_partial_shards_are_not_downloadable(self):
        files = [{'path': 'Model-Q4_K_M-00001-of-00002.gguf'}]
        self.assertEqual(group_gguf(files), [])
        files.append({'path': 'Model-Q4_K_M-00002-of-00002.gguf'})
        self.assertEqual(len(group_gguf(files)), 1)
        self.assertEqual(group_gguf(files)[0][1], 'Q4_K_M')

    def test_projector_is_not_standalone_model(self):
        self.assertEqual(group_gguf([{'path': 'mmproj-model-f16.gguf'}]), [])

    def test_calibration_artifact_is_not_model_weights(self):
        for path in ['imatrix.gguf', 'Model.imatrix.gguf', 'data/importance_matrix.gguf', 'calibration.gguf']:
            self.assertEqual(group_gguf([{'path': path}]), [])
        actual = group_gguf([{'path': 'Model-imatrix-Q4_K_M.gguf'}])
        self.assertEqual(actual[0][1], 'Q4_K_M')

    def test_rejects_mixed_shard_counts(self):
        self.assertEqual(group_gguf([{'path': 'M-Q4-00001-of-00002.gguf'}, {'path': 'M-Q4-00002-of-00003.gguf'}]), [])

    def test_copied_ancestor_metadata_is_not_direct_lineage(self):
        info = {'id': 'x/Another-Merge-GGUF', 'tags': ['merge'], 'cardData': {'base_model': 'a/Original'}}
        self.assertFalse(lineage_eligible(info, 'a/Original'))
        info['tags'] = []
        self.assertFalse(lineage_eligible(info, 'a/Original'))
        info['id'] = 'x/Original-GGUF'
        self.assertTrue(lineage_eligible(info, 'a/Original'))
        info['cardData']['base_model'] = 'a/Other'
        self.assertFalse(lineage_eligible(info, 'a/Original'))

    def test_normal_finetune_not_treated_as_conversion(self):
        info = {'id': 'x/Original-finetune', 'sha': 'a'*40, 'siblings': [{'rfilename': 'model.safetensors', 'size': 10}]}
        self.assertEqual(make_variants(info, 'a/Original', 'https://huggingface.co', '2026-01-01T00:00:00Z'), [])

    def test_quantized_finetune_card_overrides_automatic_hub_lineage_tags(self):
        self.assertTrue(claims_further_training('A fine-tune of `Qwen3-8B-abliterated` that drives an agent.'))
        self.assertTrue(claims_further_training('This model was fine-tuned for a new task.'))
        self.assertFalse(claims_further_training('GGUF conversion of the original model.\nNo further training was performed.'))

    def test_legacy_weights_require_complete_shards_and_exclude_training_state(self):
        info = {'id': 'a/model', 'sha': 'a'*40, 'siblings': [
            {'rfilename': 'pytorch_model-00001-of-00002.bin', 'size': 12},
            {'rfilename': 'optimizer.bin', 'size': 90},
        ]}
        self.assertEqual(make_variants(info, 'a/model', 'https://huggingface.co', 't'), [])
        info['siblings'].append({'rfilename': 'pytorch_model-00002-of-00002.bin', 'size': 8})
        variants = make_variants(info, 'a/model', 'https://huggingface.co', 't')
        self.assertEqual(len(variants), 1)
        self.assertEqual(variants[0]['format'], 'PyTorch')
        self.assertEqual(variants[0]['weight_size_bytes']['value'], 20)
        self.assertIsNone(variants[0]['precision']['value'])
        self.assertIsNone(variants[0]['runtime_support']['value'])

    def test_incomplete_safetensors_are_not_downloadable(self):
        info = {'id': 'a/model', 'sha': 'a'*40, 'siblings': [
            {'rfilename': 'model-00001-of-00002.safetensors', 'size': 12},
        ]}
        self.assertEqual(make_variants(info, 'a/model', 'https://huggingface.co', 't'), [])

    def test_monolithic_and_sharded_weights_are_alternative_downloads(self):
        info = {'id': 'a/model', 'sha': 'a'*40, 'safetensors': {
            'parameters': {'BF16': 10}, 'totalFileSize': 20}, 'siblings': [
            {'rfilename': 'model.safetensors', 'size': 20},
            {'rfilename': 'model-00001-of-00002.safetensors', 'size': 25},
            {'rfilename': 'model-00002-of-00002.safetensors', 'size': 15},
        ]}
        variants = make_variants(info, 'a/model', 'https://huggingface.co', 't')
        self.assertEqual([v['weight_size_bytes']['value'] for v in variants], [20, 40])
        self.assertEqual([v['precision']['value'] for v in variants], ['BF16', None])

    def test_pagination_follows_all_pages_and_stops(self):
        hub = Hub()
        responses = [{'text': '[{"id":"a/one"}]', 'retrieved_at': 't', 'link': '<https://huggingface.co/api/models?cursor=2>; rel="next"'},
                     {'text': '[{"id":"a/two"}]', 'retrieved_at': 't', 'link': ''}]
        with patch.object(hub, 'get', side_effect=responses) as get:
            self.assertEqual(len(list(hub.pages('https://huggingface.co/api/models'))), 2)
            self.assertEqual(get.call_count, 2)

    def test_pagination_cycle_and_foreign_next_rejected(self):
        for target in ['https://huggingface.co/api/models', 'https://evil.example/api/models']:
            hub = Hub()
            with patch.object(hub, 'get', return_value={'text': '[]', 'retrieved_at': 't', 'link': f'<{target}>; rel="next"'}):
                with self.assertRaises(ValueError):
                    list(hub.pages('https://huggingface.co/api/models'))

    def test_urls_and_markdown_are_safe(self):
        for url in ['http://huggingface.co/a', 'https://huggingface.co.evil.test/a', 'https://u:p@huggingface.co/a', 'file:///x']:
            with self.assertRaises(ValueError):
                safe_url(url)
        self.assertNotIn('<script>', escape('<script>|[link]'))
        self.assertNotIn('|', escape('a|b'))

    def test_live_dataset_and_relational_failures(self):
        models = read('data/models/catalogue.json')
        variants = read('data/quantizations/variants.json')
        cats = read('data/categories/taxonomy.json')
        self.assertEqual(validate_data(models, variants, cats), [])
        self.assertTrue(validate_data(models + models[:1], variants, cats))
        broken = copy.deepcopy(variants[:1])
        broken[0]['checkpoint_id'] = 'missing/model'
        self.assertTrue(validate_data(models, broken, cats))

    def test_independent_verification_cannot_be_invented(self):
        models = copy.deepcopy(read('data/models/catalogue.json'))
        models[0]['abliteration']['status'] = 'verified'
        self.assertTrue(any('independent verification' in e for e in validate_data(models, read('data/quantizations/variants.json'), read('data/categories/taxonomy.json'))))

    def test_schema_rejects_claim_without_source(self):
        models = copy.deepcopy(read('data/models/catalogue.json'))
        models[0]['parameter_count']['source'] = None
        self.assertTrue(validate_data(models, read('data/quantizations/variants.json'), read('data/categories/taxonomy.json')))


if __name__ == '__main__':
    unittest.main()
