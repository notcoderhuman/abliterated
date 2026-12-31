"""Generate GitHub documentation from validated JSON. No network calls."""
import html
from pathlib import Path
from scripts.hub import ROOT, read, write
from scripts.validate import main as validate


def escape(text):
    return html.escape(str(text)).replace('|', '&#124;').replace('\n', ' ').replace('[', '&#91;').replace(']', '&#93;').replace('`', '&#96;')


def render_table(models, variants):
    rows = ['| Model | Parameters | Evidence | Formats | Weight size¹ | Downloads (30d) | Likes |',
            '|---|---:|---|---|---:|---:|---:|']
    for m in models:
        choices = [v for v in variants if v['checkpoint_id'] == m['id']]
        sizes = [v['weight_size_bytes']['value'] for v in choices if v['weight_size_bytes']['value'] is not None]
        p = m['parameter_count']['value']
        params = f'{p / 1e9:.2f}B' if p is not None else 'Unknown'
        weight = f'{min(sizes) / 1024**3:.2f}–{max(sizes) / 1024**3:.2f} GiB' if sizes else 'Unknown'
        stats = m['statistics']
        rows.append(f'| [{escape(m["id"])}]({m["source_url"]}) | {params} | [{m["abliteration"]["status"]}]({m["abliteration"]["evidence_url"]}) | {", ".join(sorted({v["format"] for v in choices}))} | {weight} | {stats["downloads_30d"] if stats["downloads_30d"] is not None else "Unknown"} | {stats["likes"] if stats["likes"] is not None else "Unknown"} |')
    return '\n'.join(rows)


def statistics_section(report, models):
    families = {}
    for m in models:
        key = m['family']['value'] or 'unknown'
        families[key] = families.get(key, 0) + 1
    top_families = ', '.join(f'{k} ({v})' for k, v in sorted(families.items(), key=lambda kv: (-kv[1], kv[0]))[:8])
    outcomes = report.get('decision_outcomes', {})
    return [
        '## Catalogue statistics', '',
        'Generated from validated datasets by `python -m scripts.generate`; see [progress counters](data/statistics/progress.json).', '',
        '| Measure | Count |', '|---|---:|',
        f'| Discovered candidates | {report["discovered_candidates"]:,} |',
        f'| Candidates with source inspection | {report["source_inspected_candidates"]:,} |',
        f'| Awaiting source inspection | {report["remaining_source_inspection"]:,} |',
        f'| Failed requests queued for retry | {report["failed_requests_pending_retry"]:,} |',
        f'| Access restricted | {report["access_restricted"]:,} |',
        f'| Confirmed conversion identities | {report["confirmed_conversions"]:,} |',
        f'| Accepted checkpoints | {report["accepted_checkpoints"]:,} |',
        f'| Independently verified | {report["independently_verified"]:,} |',
        f'| Publisher-claimed | {report["publisher_claimed"]:,} |',
        f'| Rejected | {report["rejected_candidates"]:,} |',
        f'| Conflicting evidence | {report["conflicting_evidence"]:,} |',
        f'| Insufficient evidence | {report["insufficient_evidence"]:,} |',
        f'| Deferred for derivative, lineage, modality or manual review | {report["deferred_for_review"]:,} |',
        f'| Pending without a decision | {report["pending_without_decision"]:,} |',
        f'| Weight configurations | {report["weight_configurations"]:,} |',
        f'| Categories populated | {report["categories_populated"]} |',
        f'| Hardware records | {report["hardware_components"]} |',
        f'| Runtimes documented / with estimator | {report["runtimes_documented"]} / {report["runtimes_with_estimator"]} |', '',
        f'Decision outcomes: {", ".join(f"{k} {v:,}" for k, v in outcomes.items()) or "none"}.', '',
        f'Formats: {", ".join(f"{k} {v:,}" for k, v in report.get("formats", {}).items())}. Largest families: {top_families}.', '',
        f'Hardware by platform: {", ".join(f"{k} {v}" for k, v in report.get("hardware_by_platform", {}).items())}. '
        f'{report["hardware_manual_review_required"]} capacities are flagged for manual source review.', '',
        '**Known limitations:** ' + ' '.join(report['limitations']), '',
    ]


def generate():
    validate()
    from scripts.progress import progress
    report = progress()
    models = read('data/models/catalogue.json')
    variants = read('data/quantizations/variants.json')
    categories = read('data/categories/taxonomy.json')
    from scripts.task_audit import audit
    task_report = audit(models, variants, categories)
    counts = {'candidates': report['discovered_candidates'], 'checkpoints': len(models),
              'independently_verified': sum(m['abliteration']['status'] == 'verified' for m in models),
              'publisher_claimed': sum(m['abliteration']['status'] == 'publisher-claimed' for m in models),
              'variants': len(variants), 'conversion_repositories': len({v['repository'] for v in variants if v['repository'] not in {m['id'] for m in models}}),
              'download_files': len({f['url'] for v in variants for f in v['files']}),
              'categories_populated': len({cap['category'] for m in models for cap in m['capabilities']}),
              'categories_total': len(categories), 'snapshot_at': max(m['statistics']['retrieved_at'] for m in models)}
    write('data/statistics/summary.json', counts)
    lines = ['![Abliterated Forge](assets/abliterated-forge.svg)', '', '# Abliterated Forge', '', '**Discover. Compare. Run.**', '',
        'An evidence-led catalogue of locally downloadable, weight-abliterated AI checkpoints and their published conversions.', '',
        '**Creator and maintainer: Ayush Vij ([@notcoderhuman](https://github.com/notcoderhuman)).**', '',
        '[Website](https://abliterated-forge.vercel.app/) | [API v1](https://abliterated-forge.vercel.app/api/v1/index.json) | [CLI and TypeScript SDK](docs/developers.md) | [Release candidate and LOQ test](docs/release-0.1.md)', '',
        *['## Install the CLI', '', '[abliterated-forge on npm](https://www.npmjs.com/package/abliterated-forge) | [v0.1.0 release and checksums](https://github.com/notcoderhuman/abliterated/releases/tag/v0.1.0)', '', 'Use Node 22.18+ within 22.x, 24.x or 26.x.', '', '```sh', 'npm install -g abliterated-forge', 'abliterated-forge update', 'abliterated-forge stats', 'abliterated-forge search qwen', 'abliterated-forge hardware list', '```', '', 'The update command downloads catalogue metadata only. Install the SDK in a project with `npm install abliterated-forge`.', ''],
        '> [Explore Abliterated Forge](https://abliterated-forge.vercel.app/) — an initial research catalogue with conservative, browser-local hardware estimates. Publisher claims are not independent verification.', '',
        f'**{counts["candidates"]:,} candidates discovered · {counts["checkpoints"]} reviewed checkpoints · {counts["variants"]} available weight configurations · {counts["categories_populated"]}/{len(categories)} categories populated**', '',
        f'Independent verification: **{counts["independently_verified"]}**. Publisher-claimed: **{counts["publisher_claimed"]}**. Statistics snapshot: `{counts["snapshot_at"]}`.', '',
        '## Contents', '', '[Inclusion policy](#inclusion-policy) · [Catalogue](#catalogue) · [Categories](#categories) · [Most downloaded](#most-downloaded) · [Recently added](#recently-added) · [Hardware](#hardware) · [Contribute](#contribute)', '',
        '## Inclusion policy', '',
        'Only checkpoints with reviewed documentation of weight-space abliteration are listed. Ordinary uncensored fine-tunes, prompt jailbreaks, runtime-only suppression and unsupported marketing claims are excluded. Quantizations remain linked to their parent checkpoint and do not inflate checkpoint counts.', '',
        '- **Verified:** independent checkpoint-specific evidence supports the modification.',
        '- **Publisher-claimed:** the publisher documents weight modification; independent confirmation is unavailable.',
        '- **Unverified:** insufficient evidence; retained only in the candidate queue.', '',
        'See [verification methodology](docs/methodology.md), [coverage and limitations](docs/coverage.md), and the [review ledger](data/sources/reviews.json). No weights were executed or physically benchmarked.', '',
        *statistics_section(report, models),
        '## Catalogue', '',
        f'The 50 most-downloaded accepted checkpoints are shown below. The [complete catalogue](docs/catalogue.md) lists all {len(models)}.', '',
        render_table(sorted(models, key=lambda m: (-(m['statistics']['downloads_30d'] or 0), m['id']))[:50], variants), '',
        '¹ Weight-file size is **not** required RAM or VRAM. Runtime buffers, context-dependent KV cache and encoders require additional memory. Statistics are repository-level observations, not per-file download counts.', '',
        'Complete revision-pinned files and sizes: [variant database](data/quantizations/variants.json). Detailed evidence and capabilities: [model records](data/models/catalogue.json).', '',
        '## Categories', '',
        f"[Task evidence audit](data/statistics/task-audit.json) · {task_report['represented']} of {len(task_report['tasks'])} tasks represented. "
        f"{task_report['distinct_published_weight_groups']:,} distinct published weight hash groups. Alternate downloads are retained.", '']
    for cat in categories:
        members = [m for m in models if any(c['category'] == cat['id'] for c in m['capabilities'])]
        lines.append(f'- [{cat["name"]}](docs/categories/{cat["id"]}.md) — {len(members)} reviewed checkpoints')
        page = [f'# {cat["name"]}', '', '[Back to catalogue](../../README.md)', '',
                'Capability assignments retain publisher or base-model provenance; they are not measured derivative scores.', '']
        if not members:
            page += ['No qualifying checkpoints have been accepted into this category in the current review. This is a coverage gap, not proof that none exist.', '']
        direct = sum(any(c['category'] == cat['id'] and c['provenance'] == 'publisher-reported'
                         for c in m['capabilities']) for m in members)
        inherited = sum(all(c['provenance'] == 'base-model-inherited'
                            for c in m['capabilities'] if c['category'] == cat['id']) for m in members)
        covered = {c['subcategory'] for m in members for c in m['capabilities'] if c['category'] == cat['id']}
        page += [f"**Coverage** · {len(covered)} of {len(cat['subcategories'])} tasks represented · "
                 f"{direct} with publisher task claims · {inherited} with inherited evidence only.",
                 '', 'Neither a general task claim nor an inherited label establishes specialist training.', '']
        for sub in cat['subcategories']:
            matches = [m for m in members if any(c['category'] == cat['id'] and c['subcategory'] == sub['id'] for c in m['capabilities'])]
            page += [f'## {sub["name"]}', '', render_table(matches, variants) if matches else 'No reviewed qualifying checkpoint currently recorded.', '']
        target = ROOT / f'docs/categories/{cat["id"]}.md'
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text('\n'.join(page), encoding='utf-8')
    lines += ['', '## Most downloaded', '', 'Repository download counts are a popularity signal, not a capability ranking.', '',
        render_table(sorted(models, key=lambda m: (-(m['statistics']['downloads_30d'] or 0), m['id']))[:10], variants), '',
        '## Recently added', '', 'Ordered by catalogue review time; source publication dates are preserved separately.', '',
        render_table(sorted(models, key=lambda m: (m['abliteration']['reviewed_at'], m['id']), reverse=True)[:10], variants), '',
        '## Hardware', '', 'The [recommendation engine](src/engine/index.ts) checks documented runtime × format × OS × CPU architecture × backend × GPU-vendor support from the [runtime matrix](data/hardware/runtime-matrix.json), then estimates memory with runtime-specific allocators (GGUF runtimes, MLX unified memory, Transformers, pre-allocating vLLM/SGLang servers and GPU-resident ExLlamaV2) using actual weight sizes, architecture-specific KV cache, batch size, KV precision, vision projectors and explicit reserves. Results are classified as fits entirely on GPU, fits with CPU offloading, fits in unified memory, CPU execution possible, memory constrained, runtime incompatible, insufficient hardware or insufficient evidence. VRAM is never pooled across GPUs without confirmed splitting, and image, video and audio generation never use text formulas. No physical speed measurements or Optimal recommendations are claimed. See [memory methodology](docs/hardware/memory-methodology.md), [hardware methodology](docs/hardware/coverage.md) and [sourced hardware](data/hardware/components.json).', '',
        '## Website', '', 'The Next.js static website includes model and category pages, search and filters, comparison, exact download links, popularity views, hardware references and a private hardware finder. The original SVG logo is preserved. Light/dark themes, keyboard-accessible dialogs and reduced motion are supported. See [website development](docs/website.md).', '',
        '```sh\nnpm ci\nnpm run dev\n# Production export:\nnpm run build\n# Engine and browser validation:\nnpm run test:engine\nnpx playwright install chromium\nnpm run test:web\n```', '',
        '## Reproduce', '', 'Python 3.11+ is required for catalogue tooling.', '',
        '```sh\npython -m pip install -r requirements.txt\npython -m scripts.validate\npython -m unittest discover -s tests -v\npython -m scripts.generate\n```', '',
        'Discovery: `python -m scripts.discover`. Accepted metadata: `python -m scripts.catalogue collect`. Conversion inventories: `python -m scripts.catalogue conversions`. All remote input is treated as untrusted metadata. No paid API is required.', '',
        '## Contribute', '', '[Contribution guide](CONTRIBUTING.md) · [Data dictionary](docs/data-dictionary.md) · [Security](SECURITY.md) · [Code of conduct](CODE_OF_CONDUCT.md) · [Implementation progress](IMPLEMENTATION_PLAN.md)', '',
        'Original project code is MIT licensed. Adapted components and fonts retain their [third-party licenses and credits](THIRD_PARTY_NOTICES.md), including [Rare UI](https://rareui.com). Model weights and third-party metadata remain subject to their respective licenses and access terms. Check the source license before use.', '']
    (ROOT / 'README.md').write_text('\n'.join(lines), encoding='utf-8')
    (ROOT / 'docs/catalogue.md').write_text('\n'.join([
        '# Complete catalogue', '', '[Back to README](../README.md)', '',
        f'{len(models)} accepted checkpoints, alphabetical. Evidence links are revision-pinned.', '',
        render_table(models, variants), '']), encoding='utf-8')
    print('Generated README and', len(categories), 'category pages.')


if __name__ == '__main__':
    generate()
