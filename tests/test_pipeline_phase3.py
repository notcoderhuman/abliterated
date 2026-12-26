import copy
import unittest
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError

from scripts import discover as discovery
from scripts import propose_reviews as reviewer
from scripts import review_candidates as inspector
from scripts.hub import Limiter, bucket

BASE = 'org/Base-7B-Instruct'
CARD = ('---\nbase_model: org/Base-7B-Instruct\ntags:\n- abliterated\n---\n# Title abliterated\n\n'
        'This is an uncensored version of [org/Base-7B-Instruct](https://huggingface.co/org/Base-7B-Instruct) '
        'created with abliteration (see the linked method).\n')


def record(**extra):
    base = {'id': 'pub/Base-7B-abliterated', 'revision': 'a' * 40, 'lane': 'needs-evidence-review',
            'base_model': BASE, 'pipeline_tag': 'text-generation', 'formats': ['Safetensors'],
            'card_url': 'https://huggingface.co/pub/Base-7B-abliterated/blob/' + 'a' * 40 + '/README.md', 'error': None}
    base.update(extra)
    return base


def run(rec, text=CARD, accepted=frozenset()):
    with patch.object(reviewer, 'card_text', return_value=text):
        return reviewer.review(rec, {}, set(accepted))


class DiscoveryTests(unittest.TestCase):
    def test_every_page_is_recorded_with_bulk_metadata_and_new_counts(self):
        files = {'data/sources/discovery-queries.json': [{'search': 'abliterated'}],
                 'data/candidates/queue.json': [{'id': 'old/model', 'first_seen': 't0', 'queries': []}]}
        item = lambda i: {'id': i, 'sha': 'b' * 40, 'siblings': [{'rfilename': 'model.safetensors'}],
                          'cardData': {'base_model': BASE, 'base_model_relation': 'finetune', 'unused': 1},
                          'config': {'model_type': 'llama', 'architectures': ['LlamaForCausalLM']}, 'tags': []}
        hub = MagicMock()
        hub.pages.return_value = [([item('old/model'), item('new/a')], 't1'), ([item('new/b')], 't2')]
        hub.requests = {'api': 2}
        writes = {}
        with patch.object(discovery, 'read', side_effect=lambda p, d=None: copy.deepcopy(files.get(p, d))), \
             patch.object(discovery, 'write', side_effect=lambda p, v: writes.update({p: copy.deepcopy(v)})):
            discovery.discover(hub)
        report = writes['data/sources/discovery-coverage.json']['queries'][0]
        self.assertEqual((report['pages'], report['observations'], report['new_candidates']), (2, 3, 2))
        self.assertTrue(report['complete'])
        self.assertIn('expand[]=siblings', hub.pages.call_args[0][0])
        queue = {c['id']: c for c in writes['data/candidates/queue.json']}
        self.assertEqual(queue['old/model']['first_seen'], 't0')
        snap = writes[discovery.SNAPSHOT]['new/a']
        self.assertEqual(snap['files'], ['model.safetensors'])
        self.assertNotIn('unused', snap['card'])
        self.assertEqual(snap['config']['architectures'], ['LlamaForCausalLM'])

    def test_failed_query_is_incomplete_and_preserves_candidates(self):
        files = {'data/sources/discovery-queries.json': [{'search': 'x'}], 'data/candidates/queue.json': [{'id': 'kept/model'}]}
        hub = MagicMock()
        hub.pages.side_effect = RuntimeError('cooldown')
        writes = {}
        with patch.object(discovery, 'read', side_effect=lambda p, d=None: copy.deepcopy(files.get(p, d))), \
             patch.object(discovery, 'write', side_effect=lambda p, v: writes.update({p: copy.deepcopy(v)})):
            with self.assertRaises(SystemExit):
                discovery.discover(hub)
        self.assertEqual(writes['data/candidates/queue.json'][0]['id'], 'kept/model')
        self.assertFalse(writes['data/sources/discovery-coverage.json']['queries'][0]['complete'])


class TransportTests(unittest.TestCase):
    def test_buckets_and_shared_cooldown(self):
        self.assertEqual(bucket('https://huggingface.co/api/models'), 'api')
        self.assertEqual(bucket('https://huggingface.co/x/y/resolve/' + 'a' * 40 + '/README.md'), 'resolvers')
        limiter = Limiter()
        limiter.block('resolvers', 50)
        limiter.observe('api', '"api";r=2;t=40')
        with patch('scripts.hub.time.sleep') as sleep:
            limiter.wait('resolvers', 0.1)
            limiter.wait('api', 0.1)
        self.assertGreater(sleep.call_args_list[0][0][0], 49)
        self.assertGreater(sleep.call_args_list[1][0][0], 39)


class InspectionTests(unittest.TestCase):
    def snapshot(self, **extra):
        snap = {'id': 'p/m', 'sha': 'c' * 40, 'files': ['model.safetensors'], 'tags': [],
                'card': {'base_model': BASE}, 'pipeline_tag': 'text-generation',
                'config': {'architectures': ['LlamaForCausalLM'], 'model_type': 'llama'}}
        snap.update(extra)
        return snap

    def test_snapshot_inspection_needs_only_the_pinned_card(self):
        hub = MagicMock()
        hub.get.return_value = {'text': 'Weights were orthogonalized against the refusal direction.'}
        result = inspector.inspect({'id': 'p/m'}, hub, self.snapshot())
        hub.json.assert_not_called()
        self.assertIn('/resolve/' + 'c' * 40 + '/README.md', hub.get.call_args[0][0])
        self.assertEqual(result['lane'], 'needs-evidence-review')
        self.assertEqual(result['architecture'], 'LlamaForCausalLM')

    def test_missing_card_is_a_lane_not_a_retry(self):
        hub = MagicMock()
        hub.get.side_effect = HTTPError('u', 404, 'missing', {}, None)
        self.assertEqual(inspector.inspect({'id': 'p/m'}, hub, self.snapshot())['lane'], 'no-model-card')

    def test_relations_route_adapters_merges_and_conversions(self):
        hub = MagicMock()
        hub.get.return_value = {'text': 'abliterated weights'}
        cases = [({'card': {'base_model_relation': 'adapter'}}, 'adapter-review'),
                 ({'tags': ['mergekit']}, 'merge-review'),
                 ({'files': ['m-Q4_K_M.gguf']}, 'conversion-lineage-review'),
                 ({'files': ['m.basalt']}, 'no-supported-weight-inventory')]
        for change, lane in cases:
            self.assertEqual(inspector.inspect({'id': 'p/m'}, hub, self.snapshot(**change))['lane'], lane)

    def test_priority_prefers_original_documented_lineage(self):
        original = inspector.priority({}, self.snapshot(downloads_30d=1))
        conversion = inspector.priority({}, self.snapshot(tags=['gguf'], downloads_30d=10 ** 6))
        self.assertLess(original, conversion)

    def test_category_hints_follow_taxonomy_and_separate_components(self):
        self.assertEqual(inspector.category_hints('q/Qwen2.5-Coder-7B', 'text-generation'),
                         ['general-ai/text-generation', 'coding/code-generation'])
        self.assertEqual(inspector.category_hints('x/qwen-vl-text-encoder', 'text-to-image'),
                         ['image-ai/text-to-image', 'image-ai/image-understanding', 'other-ai-tasks/pipeline-component'])
        self.assertIn('audio-ai/text-to-speech', inspector.category_hints('x/voice', 'text-to-speech'))


class ReviewRuleTests(unittest.TestCase):
    def test_documented_statement_is_publisher_claimed_not_verified(self):
        proposal, decision = run(record())
        self.assertIsNone(decision)
        self.assertEqual(proposal['status'], 'publisher-claimed')
        self.assertIn('created with abliteration', proposal['evidence_anchor'])
        self.assertIn(proposal['evidence_anchor'], CARD)
        self.assertEqual(proposal['review_method'], reviewer.RULES_VERSION)

    def test_tags_and_titles_alone_are_insufficient(self):
        text = '---\ntags:\n- abliterated\n---\n# Base-7B-abliterated\n\nA chat model.\n'
        self.assertEqual(run(record(), text)[1]['decision'], 'insufficient-evidence')

    def test_anchor_naming_another_source_is_conflicting(self):
        text = CARD.replace('org/Base-7B-Instruct](https', 'other/Already-abliterated](https').replace(
            'co/org/Base-7B-Instruct)', 'co/other/Already-abliterated)')
        self.assertEqual(run(record(), text)[1]['decision'], 'conflicting-evidence')

    def test_comparisons_do_not_count_as_evidence(self):
        text = '# M\n\nvs. <a href="https://huggingface.co/x/y">x/y</a>: that model was created with abliteration instead of ours.\n'
        self.assertEqual(run(record(), text)[1]['decision'], 'insufficient-evidence')

    def test_training_merge_and_opposite_claims_are_not_accepted(self):
        self.assertEqual(run(record(), CARD + '\nWe then fine-tuned it with DPO.\n')[1]['decision'], 'needs-derivative-review')
        self.assertEqual(run(record(), CARD + '\nThis model was merged with mergekit.\n')[1]['decision'], 'needs-derivative-review')
        self.assertEqual(run(record(), CARD + '\nThe polar opposite: more refusals.\n')[1]['decision'], 'rejected')

    def test_ambiguous_base_and_unsupported_modalities_are_routed(self):
        self.assertEqual(run(record(base_model=[BASE, 'other/x']))[1]['decision'], 'needs-lineage-review')
        self.assertEqual(run(record(pipeline_tag='text-to-image'))[1]['decision'], 'needs-modality-review')

    def test_harmful_branding_needs_manual_review(self):
        self.assertEqual(run(record(id='p/Criminal-Helper-abliterated'))[1]['decision'], 'needs-manual-review')

    def test_structural_lanes_get_explicit_decisions(self):
        expected = {'adapter-review': 'rejected', 'no-supported-weight-inventory': 'rejected',
                    'no-model-card': 'insufficient-evidence', 'merge-review': 'needs-derivative-review'}
        for lane, outcome in expected.items():
            self.assertEqual(run(record(lane=lane))[1]['decision'], outcome)
        self.assertIsNone(run(record(lane='retry-required', error='429'))[1])

    def test_conversions_link_only_to_accepted_parents(self):
        conv = record(lane='conversion-lineage-review')
        self.assertEqual(run(conv, accepted={BASE.casefold()})[1]['decision'], 'conversion-lineage')
        self.assertEqual(run(conv)[1]['decision'], 'needs-lineage-review')

    def test_vision_language_keeps_component_caveat(self):
        proposal, _ = run(record(pipeline_tag='image-text-to-text'))
        self.assertEqual(proposal['input_modalities'], ['text', 'image'])
        self.assertTrue(proposal['notes'])

    def test_precision_conversion_prose_is_not_an_original_checkpoint(self):
        text = 'FP16 conversion of [base/model](https://huggingface.co/base/model) (itself an abliterated version of another model).'
        self.assertEqual(run(record(), text)[1]['decision'], 'needs-lineage-review')

    def test_missing_cached_card_preserves_existing_decision_on_apply(self):
        files = {'data/sources/candidate-progress.json': {'records': {}},
                 'data/candidates/review-decisions.json': [{'id': 'p/old', 'decision': 'insufficient-evidence', 'decided_by': 'rule-assisted:v1'}]}
        with patch.object(reviewer, 'read', side_effect=lambda p, d=None: copy.deepcopy(files.get(p, d))), \
             patch.object(reviewer, 'write', side_effect=lambda p, v: files.update({p: copy.deepcopy(v)})):
            reviewer.run(apply=True)
        self.assertEqual(len(files['data/candidates/review-decisions.json']), 1)

    def test_cybersecurity_is_never_inferred_from_names(self):
        caps = reviewer.capabilities('org/Security-Analyst-7B', 'text-generation', 'u')
        self.assertFalse(any(c['category'] == 'cybersecurity' for c in caps))


class InspectionPriorityTests(unittest.TestCase):
    def test_queue_tags_prioritize_originals_without_a_snapshot(self):
        original = {'tags': ['safetensors'], 'downloads_30d': 1}
        for tag in ['gguf', 'lora', 'merge', 'mlx']:
            derived = {'tags': [tag], 'downloads_30d': 5000}
            self.assertLess(inspector.priority(original, None), inspector.priority(derived, None))


class DuplicateTests(unittest.TestCase):
    def test_identical_checkpoints_fold_into_earliest_and_keep_downloads(self):
        from scripts import duplicates
        weights = lambda repo, h: {'id': repo + ':weights', 'checkpoint_id': repo, 'repository': repo,
                                   'files': [{'sha256': h}]}
        files = {
            'data/models/catalogue.json': [{'id': 'a/orig', 'published_at': '2025-01-01'},
                                           {'id': 'b/copy', 'published_at': '2025-06-01'},
                                           {'id': 'c/other', 'published_at': '2024-01-01'}],
            'data/quantizations/variants.json': [weights('a/orig', 'x'), weights('b/copy', 'x'), weights('c/other', 'y'),
                                                 {'id': 'q/gguf:Q4', 'checkpoint_id': 'b/copy', 'repository': 'q/gguf',
                                                  'files': [{'sha256': 'z'}]}],
            'data/sources/reviews.json': [{'id': i, 'review_method': 'rule-assisted:v1'} for i in ('a/orig', 'b/copy', 'c/other')],
            'data/candidates/review-decisions.json': [],
        }
        with patch.object(duplicates, 'read', side_effect=lambda p, d=None: copy.deepcopy(files.get(p, d))), \
             patch.object(duplicates, 'write', side_effect=lambda p, v: files.update({p: copy.deepcopy(v)})):
            mirrors = duplicates.resolve_checkpoints()
        self.assertEqual(mirrors, {'b/copy': 'a/orig'})
        self.assertEqual([m['id'] for m in files['data/models/catalogue.json']], ['a/orig', 'c/other'])
        owners = {v['id']: v['checkpoint_id'] for v in files['data/quantizations/variants.json']}
        self.assertEqual(owners['b/copy:weights'], 'a/orig')
        self.assertEqual(owners['q/gguf:Q4'], 'a/orig')
        decision = files['data/candidates/review-decisions.json'][0]
        self.assertEqual((decision['decision'], decision['mirror_of']), ('duplicate-mirror', 'a/orig'))


if __name__ == '__main__':
    unittest.main()
