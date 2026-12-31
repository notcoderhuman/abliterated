# Abliterated Forge 0.1.0 release candidate

## Proposed GitHub release notes

Search publisher-documented checkpoints, inspect revision-pinned files and estimate hardware fit offline. The Node CLI and typed SDK share the website engine. API v1 offers individual inventories and a digest-checked snapshot. Unknown estimates indicate missing evidence. No model weights or measured benchmarks are bundled.

The MIT package contains project code and sourced runtime metadata. Publisher documentation and model licenses remain separate. No third-party runtime modules are bundled. See [developer integrations](developers.md) and [measurement review](compatibility-testing.md).

## Install the local candidate

Use Node 24 for the repository build. Run the following from a clean checkout.

```sh
npm ci
npm run build
npm run test:sdk
python -m scripts.release_candidate
npm install --global ./.cache/release/abliterated-forge-0.1.0.tgz
abliterated-forge update --source out/api/v1
abliterated-forge stats --json
abliterated-forge search qwen --format GGUF --json | python -c "import json,sys; print([m['id'] for m in json.load(sys.stdin)['result']])"
```

The packer normalizes text endings, stages twelve allowed files, packs twice with the same local toolchain and rejects byte differences. Compare SHA256SUMS with Get-FileHash on Windows or sha256sum on Linux. Repeat checks after any metadata change. The private candidate digest does not identify a future public tarball.

## Release gates

No tag, GitHub release or npm publication is authorized. After explicit approval, verify registry ownership, branch checks, MIT license and notices. Remove private only in packages/forge/package.json via a reviewed change. Rebuild and inspect the exact tarball. Verify npm account identity with npm whoami and use interactive MFA. Run from the repository root after review.

```sh
npm publish ./.cache/release/abliterated-forge-0.1.0.tgz --access public --dry-run
npm publish ./.cache/release/abliterated-forge-0.1.0.tgz --access public
npm view abliterated-forge@0.1.0 dist.integrity
```

Compare registry integrity against the approved tarball's base64 SHA-512. With separate release approval, tag the audited commit v0.1.0 and attach the approved tarball and SHA256SUMS to its GitHub release using the proposed notes above. Keep a single audited artifact across both destinations.

For future [npm trusted publishing](https://docs.npmjs.com/trusted-publishers/), configure the package for notcoderhuman/abliterated and an exact workflow filename with a protected release environment. Use a supported current npm CLI on a GitHub-hosted runner. Grant contents read and id-token write only to a reviewed publishing job. Never expose publish permissions to pull requests. Verify the public repository association and provenance attestation on npm. The initial manual release does not establish OIDC provenance. No publisher or release credentials are configured by these instructions.

## Windows 11 Lenovo LOQ procedure

The scenario uses an i5-12450HX, RTX 3050 Laptop 6 GiB and 16 GiB RAM. Use the CUDA build of llama.cpp b6000 with a compatible driver. Verify the actual device listing and build before testing. The [original](https://huggingface.co/huihui-ai/Huihui-Qwen3-0.6B-abliterated-v2/tree/0b07fe64bac9f656135b4f79d9cc6a19ef9d98f9) and [Q4_K_M distribution](https://huggingface.co/mradermacher/Huihui-Qwen3-0.6B-abliterated-v2-GGUF/tree/a79680f3df75798d82d8b84d69054d34ef67ab19) report Apache-2.0. Review the license before acquiring the single 396,701,280-byte GGUF. No download is performed here.

At 2048 tokens, one sequence, the engine estimates 0.369 GiB weights, 0.219 GiB FP16 cache and 0.5 GiB runtime allowance. Budget 1.37 GiB storage including a 1 GiB temporary reserve plus separately installed runtime and driver space. The example assumes 4 GiB free. Actual peak RAM and VRAM remain unknown. Generate planning data first.

```powershell
New-Item -ItemType Directory -Force .cache | Out-Null
node scripts/compatibility.mjs estimate data/benchmarks/loq-small.input.json
node scripts/compatibility.mjs template data/benchmarks/loq-small.input.json | Set-Content -Encoding utf8NoBOM .cache/loq-receipt.json
```

Use PowerShell 7. Only after separate approval and local provisioning, run from the directory containing the approved GGUF with llama-cli.exe on PATH.

```powershell
$model = 'Huihui-Qwen3-0.6B-abliterated-v2.Q4_K_M.gguf'
if ((Get-FileHash $model).Hash -ne 'c11db99f54750f60dae1c6a429a72055ff5d5a04684a06392075d8441354afba') { throw 'Unexpected file digest' }
llama-cli.exe --version
llama-cli.exe --list-devices
nvidia-smi
llama-cli.exe -m $model -ngl 99 -c 2048 -n 64 -s 42 -no-cnv -p "Summarize the water cycle in two sentences."
```

Record actual offload, driver, OS build, runtime, prompt and generation timings, peak process RAM and dedicated GPU memory with sampling method and interval. Record sequence count separately from runtime microbatch size. Measure time to first token only with an instrumented timer. Preserve nulls where unmeasured. Report failed loads with the error and no throughput. Replace all scenario assumptions with actual settings, date, source and reproduction steps. Run from the repository root.

```powershell
node scripts/compatibility.mjs check .cache/loq-receipt.json
```

Submit the sanitized receipt for evidence review. Validation alone does not authorize ledger inclusion or independent-verification claims.
