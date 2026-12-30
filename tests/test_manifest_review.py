import unittest
from scripts.manifest_review import manifest
from scripts.hub import read


class PublisherManifestTests(unittest.TestCase):
    record = dict(id='mradermacher/export', formats=['GGUF'], base_model='org/model',
                  lane='merge-review', training_claim=True, weight_files=2)
    card = """---
base_model: org/model
quantized_by: mradermacher
tags:
- finetune
---
## About
<!-- ### quantize_version: 2 -->
static quants of https://huggingface.co/org/model
<!-- provided-files -->
"""

    def test_explicit_distribution_survives_inherited_tags(self):
        self.assertEqual(manifest(self.record,self.card),'publisher-manifest')
        other = self.card.replace('quantize_version: 2','quants: Q4_K_M').replace('static','weighted/imatrix')
        self.assertEqual(manifest(self.record,other),'publisher-manifest')

    def test_source_and_parent_disagreement(self):
        for card in (self.card.replace('co/org','co/other'),self.card.replace('model: org','model: other'),
                     self.card+'static quants of https://huggingface.co/org/other'):
            self.assertEqual(manifest(self.record,card),'parent-conflict')

    def test_ambiguous_or_modified_is_never_promoted(self):
        for change in [dict(weight_files=0),dict(base_model_relation='merge'),dict(id='org/export'),
                       dict(formats=['MLX','GGUF']),dict(base_model=['org/model','org/other'])]:
            self.assertNotEqual(manifest(dict(self.record,**change),self.card),'publisher-manifest')
        for text in ['Fine-tuned after conversion.', 'Alternative model: org/other']:
            self.assertEqual(manifest(self.record,self.card.replace('## About',text)),'additional-claims')

    def test_all_backlog_dimensions_cover_same_unique_queue(self):
        queues = read('data/sources/review-priorities.json')['groups']
        ids = [k for group in queues.values() for k in group]
        self.assertEqual(len(ids),len(set(ids)))
        for dimension in read('data/sources/backlog-profile.json').values():
            self.assertEqual(sum(dimension.values()),len(ids))

    def test_new_apus_do_not_invent_installed_memory(self):
        hw = {x['id']:x for x in read('data/hardware/components.json')}
        for ident in ('5-7640u','7-8840u','ai-7-350','ai-5-340','7-7735u','5-8540u'):
            item=hw['ryzen-'+ident]
            for field in ('ram_gib','vram_gib','backend_support'):
                self.assertIsNone(item[field]['value'])
