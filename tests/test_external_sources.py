import json
import unittest
from scripts.external_sources import github, kaggle, arxiv, signature, payload_index, releases
from scripts.lineage_index import classify


class ExternalMetadata(unittest.TestCase):
    def test_complete_multisets_only(self):
        f = dict(sha256='a'*64, size_bytes=21)
        g = dict(sha256='b'*64, size_bytes=45)
        index = payload_index([dict(files=[f,g],checkpoint_id='org/id')])
        self.assertEqual(index[signature([g,f])], {'org/id'})
        self.assertNotIn(signature([f]), index)
        self.assertNotIn(signature([f,g,g]), index)
        self.assertIsNone(signature([f,dict(g, sha256=None)]))
        self.assertNotIn(signature([f,dict(g,size_bytes=47)]),index)

    def test_public_references_are_leads(self):
        x = dict(id=2, html_url='https://github.com/team/work', owner=dict(login='team'),
                 description='See https://huggingface.co/org/model',fork=False)
        row, = github(json.dumps(dict(incomplete_results=False,items=[x])))
        self.assertEqual(row['references'], ['org/model'])
        self.assertEqual(row['status'],'manual-review')
        self.assertIsNone(row['revision'])
        self.assertEqual(list(kaggle('{"models":[{"isPrivate":true}]}')),[])
        with self.assertRaises(ValueError):
            list(arxiv(b'<!DOCTYPE foo><foo/>'))

    def test_assets_without_digests_never_match(self):
        row, = releases(json.dumps([dict(id=2,tag_name='v1',html_url='https://github.com/a/b/releases/tag/v1',
                        assets=[dict(name='a.gguf',size=4,browser_download_url='https://example.org/a.gguf')])]))
        self.assertIsNone(signature(row['assets']))

    def test_quantized_relationship_requires_single_consistent_parent(self):
        r = dict(id='other/test', revision='b'*40, base_model='org/model',base_model_relation='quantized',
                 card_url='https://huggingface.co/other/test',formats=['GGUF'],lane='conversion-lineage-review',weight_files=1)
        card = '---\nbase_model_relation: quantized\nbase_model: org/model\n---\n'
        tensor = dict(r, formats=['Safetensors'])
        self.assertEqual(classify(tensor,card)['outcome'],'confirmed-conversion')
        self.assertEqual(classify(dict(tensor,training_claim=True),card)['outcome'],'manual')
        self.assertEqual(classify(dict(tensor,base_model_relation=None),card)['outcome'],'manual')
        self.assertEqual(classify(r,card)['outcome'],'confirmed-conversion')
        self.assertEqual(classify(r,card.replace('org/', 'wrong/'))['outcome'],'conflict')
        self.assertEqual(classify(dict(r,training_claim=True),card)['outcome'],'manual')
        self.assertEqual(classify(dict(r,base_model=['org/model','org/other']),card)['outcome'],'manual')

    def test_second_level_parent_requires_pinned_statement(self):
        from scripts.catalogue import reviewed_conversion
        anchor = "GGUF of [model](https://huggingface.co/org/model) based on [base](https://huggingface.co/org/base)"
        review = dict(id='org/model',base_model='org/base',quantization_repositories=['org/quant'],
                      conversion_evidence={'org/quant':dict(revision='a'*40,anchor=anchor)})
        info = dict(id='org/quant',sha='a'*40,cardData=dict(base_model='org/base',base_model_relation='quantized'))
        self.assertTrue(reviewed_conversion(review,info,anchor))
        self.assertFalse(reviewed_conversion(review,dict(info,sha='b'*40),anchor))
        self.assertFalse(reviewed_conversion(review,info,anchor.replace('org/model','org/other')))
        self.assertFalse(reviewed_conversion(review,dict(info,cardData={}),anchor))

    def test_public_registry_excludes_private_and_never_infers_revision(self):
        from scripts.external_sources import modelscope
        rows = [dict(id='org/private',private=True),dict(id='org/public',last_modified='today')]
        row, = modelscope(json.dumps(dict(success=True,data=dict(models=rows))))
        self.assertEqual(row['id'],'org/public')
        self.assertIsNone(row['revision'])
        self.assertEqual(row['status'],'manual-review')

    def test_archive_doi_is_not_a_weight_claim(self):
        from scripts.external_sources import zenodo
        hit = dict(id=23,doi='10.1/test',metadata=dict(description='https://huggingface.co/org/model'))
        row, = zenodo(json.dumps(dict(hits=dict(hits=[hit]))))
        self.assertEqual(row['kind'],'research-reference')
        self.assertEqual(row['references'],['org/model'])
        self.assertIsNone(row['license'])
