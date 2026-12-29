"""Generate the sourced hardware matrix grouped by actual deployment class."""
from collections import defaultdict
from scripts.hub import ROOT, read

GAPS = {
    'NVIDIA': 'Older laptop VRAM options, OEM power limits and heterogeneous multi-GPU splits',
    'AMD': 'Integrated Radeon shared-memory limits and ROCm coverage per OS',
    'Intel': 'Mobile Arc variants and Core Ultra NPU runtime-specific budgets',
    'Apple': 'Mobile application memory ceilings and model-specific Metal allocations',
    'Qualcomm': 'Snapdragon SoC and Android vendor-specific NPU support'
}


def generate():
    records = read('data/hardware/components.json')
    groups = defaultdict(list)
    for item in records:
        groups[item['manufacturer'], item['kind'], item['variant']].append(item)
    lines = ['# Hardware coverage', '', f'{len(records)} documented profiles. '
             'Nominal capacity and runtime support are separate. Select the exact form factor.', '',
             '| Manufacturer | Kind | Form factor | Profiles | Manufacturer references |',
             '|---|---|---|---:|---|']
    for (maker, kind, variant), rows in sorted(groups.items()):
        refs = ', '.join(f"[{x['name']}]({x['source']})" for x in rows)
        lines.append(f'| {maker} | {kind} | {variant} | {len(rows)} | {refs} |')
    lines.extend(['', '## Remaining gaps', ''])
    lines.extend(f'- **{maker}** — {gap}' for maker, gap in GAPS.items())
    lines.append('- **ARM, workstations and cloud** — Board-specific RAM, partitioned accelerators and runtime sharding constraints')
    (ROOT / 'docs/hardware/matrix.md').write_text('\n'.join(lines)+'\n', encoding='utf-8')


if __name__ == '__main__':
    generate()
