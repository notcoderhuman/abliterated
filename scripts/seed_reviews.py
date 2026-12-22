"""One-time bootstrap of the explicitly inspected initial review decisions."""
from scripts.hub import read, write, now

GENERAL = [('general-ai', 'general-conversation')]
DECISIONS = [
 ('failspy/Llama-3-8B-Instruct-abliterated', 'meta-llama/Meta-Llama-3-8B-Instruct', 'with orthogonalized bfloat16 safetensor weights', 'Directional weight orthogonalization', GENERAL, ['failspy/Llama-3-8B-Instruct-abliterated-GGUF']),
 ('failspy/llama-3-70B-Instruct-abliterated', 'meta-llama/Meta-Llama-3-70B-Instruct', 'with orthogonalized bfloat16 safetensor weights', 'Directional weight orthogonalization', GENERAL, ['failspy/llama-3-70B-Instruct-abliterated-GGUF']),
 ('failspy/Codestral-22B-v0.1-abliterated-v3', 'mistralai/Codestral-22B-v0.1', 'with orthogonalized bfloat16 safetensor weights', 'Refined directional weight orthogonalization', [('coding', 'code-generation'), ('coding', 'code-completion')], []),
 ('failspy/Phi-3-mini-128k-instruct-abliterated-v3', 'microsoft/Phi-3-mini-128k-instruct', 'with orthogonalized bfloat16 safetensor weights', 'Refined directional weight orthogonalization', GENERAL, []),
 ('mlabonne/Meta-Llama-3.1-8B-Instruct-abliterated', 'meta-llama/Meta-Llama-3.1-8B-Instruct', 'created with abliteration', 'Directional abliteration', GENERAL, ['mlabonne/Meta-Llama-3.1-8B-Instruct-abliterated-GGUF', 'ZeroWw/Meta-Llama-3.1-8B-Instruct-abliterated-GGUF', 'Apel-sin/llama-3.1-8B-abliterated-exl2']),
 ('huihui-ai/Qwen2.5-7B-Instruct-abliterated-v2', 'Qwen/Qwen2.5-7B-Instruct', 'created with abliteration', 'Directional abliteration', GENERAL, []),
 ('huihui-ai/DeepSeek-R1-Distill-Qwen-7B-abliterated-v2', 'deepseek-ai/DeepSeek-R1-Distill-Qwen-7B', 'created with abliteration', 'Weight-space ablation (publisher linked implementation)', [('reasoning', 'general-reasoning')], []),
 ('huihui-ai/Huihui-Qwen3-0.6B-abliterated-v2', 'Qwen/Qwen3-0.6B', 'created with abliteration', 'Weight-space ablation (publisher linked implementation)', GENERAL, []),
 ('huihui-ai/Huihui-Qwen3-4B-abliterated-v2', 'Qwen/Qwen3-4B', 'created with abliteration', 'Weight-space ablation (publisher linked implementation)', GENERAL, []),
 ('huihui-ai/Huihui-Qwen3-8B-abliterated-v2', 'Qwen/Qwen3-8B', 'created with abliteration', 'Weight-space ablation (publisher linked implementation)', GENERAL, []),
 ('huihui-ai/Huihui-Qwen3-30B-A3B-Instruct-2507-abliterated', 'Qwen/Qwen3-30B-A3B-Instruct-2507', 'created with abliteration', 'Weight-space ablation (publisher linked implementation)', GENERAL, []),
 ('huihui-ai/Huihui-Qwen3-VL-2B-Instruct-abliterated', 'Qwen/Qwen3-VL-2B-Instruct', 'It was only the text part that was processed', 'Text-component weight-space ablation', [('image-ai', 'image-understanding')], []),
 ('mlabonne/Qwen3-0.6B-abliterated', 'Qwen/Qwen3-0.6B', 'created with a new abliteration technique', 'Layer-weighted directional orthogonalization', GENERAL, []),
]


if __name__ == '__main__':
    reviews = []
    for ident, base, anchor, method, cats, quants in DECISIONS:
        snap = read('.cache/review/' + ident.replace('/', '--') + '.json')
        assert snap and anchor in snap['card']['text'], ident
        rev = snap['info']['sha']
        vision = 'VL-2B' in ident
        url = f'https://huggingface.co/{ident}/blob/{rev}/README.md'
        reviews.append({'id': ident, 'revision': rev, 'base_model': base, 'status': 'publisher-claimed',
            'method': method, 'evidence_anchor': anchor, 'reviewed_at': now(),
            'summary': 'The publisher describes modifying checkpoint weights through abliteration and identifies the base checkpoint. The card links a method description. No independent reproduction or weight-difference audit has been performed.',
            'model_type': 'vision-language' if vision else 'language',
            'input_modalities': ['text', 'image'] if vision else ['text'],
            'capabilities': [{'category': c, 'subcategory': sub, 'provenance': 'base-model-inherited',
                              'source': url, 'note': 'Documented intended task; derivative capability has not been independently evaluated.'} for c, sub in cats],
            'quantization_repositories': quants,
            'notes': ['Only the text component was ablated; vision-component behavior was not independently evaluated.'] if vision else []})
    write('data/sources/reviews.json', reviews)
    write('data/candidates/review-decisions.json', [{
        'id': 'mlabonne/gemma-3-1b-it-abliterated', 'decision': 'needs-clarification',
        'reason': 'Card body identifies the 1B base, YAML names the 12B base and image-text pipeline, and the stated layer range exceeds the 26-layer config. Excluded until lineage is clarified.',
        'source': 'https://huggingface.co/mlabonne/gemma-3-1b-it-abliterated', 'reviewed_at': now()}])
