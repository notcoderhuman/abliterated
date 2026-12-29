import json
import unittest
from unittest.mock import patch

from scripts.catalogue import make_variants, annotate_mlx
from scripts.coverage_matrix import band, classify_reference
from scripts.hub import read
from scripts.lineage_index import classify
from scripts.task_search import search


class CoverageTests(unittest.TestCase):
    def test_task_search_saves_pages_and_ignores_duplicates(self):
        groups = {}
        def load(path, *args):
            if path.endswith('task-audit.json'):
                return dict(tasks={'coding/refactoring': dict(gap=True)})
            if path.endswith('supplemental-search.json'):
                return groups
            return []
        rows = [dict(id='org/model', sha='a'*40, tags=['abliterated'])]
        rows += [dict(rows[0], gated=True, id='org/gated'), rows[0]]
        with patch('scripts.task_search.read', side_effect=load), patch('scripts.task_search.write'), \
             patch('scripts.task_search.time.sleep'), patch('scripts.task_search.Hub.get',
             return_value=dict(text=json.dumps(rows), retrieved_at='now')) as fetch:
            search()
            search()
            self.assertEqual(fetch.call_count,1)
            self.assertEqual(len(groups['task:coding/refactoring']['new_leads']),1)

    def test_discovery_boundaries(self):
        self.assertEqual(band(None),'unknown')
        self.assertEqual(band(4_000_000_000),'under-8B')
        self.assertEqual(classify_reference(dict(kind='paper')),'research-reference')
        self.assertEqual(classify_reference(dict(kind='release',assets=[])),'no-listed-assets')
        self.assertEqual(classify_reference(dict(kind='release',matching_payloads=['x'])),'possible-mirror')

    def test_linked_parent_needs_consistent_evidence(self):
        r = dict(id='org/output', revision='b'*40, base_model='org/base',
                 card_url='pinned',formats=['GGUF'],lane='conversion-lineage-review',weight_files=1)
        line = 'GGUF quantizations of [org/base](https://huggingface.co/org/base).'
        self.assertEqual(classify(r,line)['outcome'],'confirmed-conversion')
        self.assertEqual(classify(r,line.replace('co/org','co/another'))['outcome'],'conflict')
        self.assertEqual(classify(r,line+'\n'+line)['outcome'],'conflict')
        self.assertEqual(classify(dict(r,training_claim=True),line)['outcome'],'manual')
        self.assertEqual(classify(dict(r,base_model_relation='quantized'),
            '---\nbase_model: other/base\n---\n'+line)['outcome'],'conflict')

    def test_nested_mlx_isolation_and_auxiliaries(self):
        files = ['cal_data.safetensors','hidden_states.safetensors','mtp.safetensors',
                 'mtp/model.safetensors','8bit/model.safetensors','6bit/model.safetensors',
                 '6bit/tokenizer.json','6bit/config.json']
        info = dict(id='a/b',sha='1'*40,tags=['mlx'],siblings=[dict(rfilename=f,size=10) for f in files])
        v, = make_variants(info,'a/b','test','now')
        self.assertEqual(v['format'],'MLX')
        self.assertEqual(v['files'][0]['path'],'6bit/model.safetensors')
        self.assertEqual(len(v['companion_files']),2)
        self.assertIsNone(v['precision']['value'])
        with patch('scripts.task_search.Hub') as hub:
            hub.json.return_value = dict(quantization=dict(bits=8))
            annotate_mlx(v,hub)
            self.assertIsNone(v['precision']['value'])
            hub.json.return_value = dict(quantization=dict(bits=6))
            annotate_mlx(v,hub)
            self.assertEqual(v['precision']['value'],'6-bit')

    def test_mobile_capacities_not_backend_promises(self):
        hw = {r['id']: r for r in read('data/hardware/components.json')}
        for ident,size in zip(('rx-6600m','rx-6700m','rx-6800m','arc-a350m','arc-a370m',
                               'arc-a550m','arc-a730m','arc-a770m'),(8,10,12,4,4,8,12,16)):
            self.assertEqual(hw[ident]['variant'],'laptop')
            self.assertEqual(hw[ident]['vram_gib']['value'],size)
            self.assertIsNone(hw[ident]['backend_support']['value'])
