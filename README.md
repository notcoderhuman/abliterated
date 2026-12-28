![Abliterated Forge](assets/abliterated-forge.svg)

# Abliterated Forge

**Discover. Compare. Run.**

An evidence-led catalogue of locally downloadable, weight-abliterated AI checkpoints and their published conversions.

**Creator and maintainer: Ayush Vij ([@notcoderhuman](https://github.com/notcoderhuman)).**

> [Explore Abliterated Forge](https://abliterated-forge.vercel.app/) — an initial research catalogue with conservative, browser-local hardware estimates. Publisher claims are not independent verification.

**31,301 candidates discovered · 421 reviewed checkpoints · 11397 available weight configurations · 13/13 categories populated**

Independent verification: **0**. Publisher-claimed: **421**. Statistics snapshot: `2026-12-27T12:35:26.644945Z`.

## Contents

[Inclusion policy](#inclusion-policy) · [Catalogue](#catalogue) · [Categories](#categories) · [Most downloaded](#most-downloaded) · [Recently added](#recently-added) · [Hardware](#hardware) · [Contribute](#contribute)

## Inclusion policy

Only checkpoints with reviewed documentation of weight-space abliteration are listed. Ordinary uncensored fine-tunes, prompt jailbreaks, runtime-only suppression and unsupported marketing claims are excluded. Quantizations remain linked to their parent checkpoint and do not inflate checkpoint counts.

- **Verified:** independent checkpoint-specific evidence supports the modification.
- **Publisher-claimed:** the publisher documents weight modification; independent confirmation is unavailable.
- **Unverified:** insufficient evidence; retained only in the candidate queue.

See [verification methodology](docs/methodology.md), [coverage and limitations](docs/coverage.md), and the [review ledger](data/sources/reviews.json). No weights were executed or physically benchmarked.

## Catalogue statistics

Generated from validated datasets by `python -m scripts.generate`; see [progress counters](data/statistics/progress.json).

| Measure | Count |
|---|---:|
| Discovered candidates | 31,301 |
| Candidates with source inspection | 31,200 |
| Awaiting source inspection | 88 |
| Failed requests queued for retry | 0 |
| Access restricted | 88 |
| Confirmed conversion identities | 7,234 |
| Accepted checkpoints | 421 |
| Independently verified | 0 |
| Publisher-claimed | 421 |
| Rejected | 1,813 |
| Conflicting evidence | 340 |
| Insufficient evidence | 6,082 |
| Deferred for derivative, lineage, modality or manual review | 14,503 |
| Pending without a decision | 632 |
| Weight configurations | 11,397 |
| Categories populated | 13 |
| Hardware records | 189 |
| Runtimes documented / with estimator | 14 / 8 |

Decision outcomes: confirmed-conversion 7,234, conflicting-evidence 340, conversion-lineage 666, duplicate-mirror 279, insufficient-evidence 6,082, needs-adapter-review 3, needs-clarification 10, needs-derivative-review 2,718, needs-duplicate-review 1, needs-lineage-review 10,948, needs-manual-review 50, needs-modality-review 107, rejected 1,813.

Formats: AWQ 10, EXL2 21, GGUF 10,340, GPTQ 7, MLX 198, PyTorch 1, Safetensors 820. Largest families: qwen3 (48), qwen2 (47), llama (41), qwen3_5 (41), qwen3_vl (29), gemma4 (20), gemma3 (16), qwen3_5_moe (15).

Hardware by platform: cloud 18, datacenter 11, desktop 67, embedded 2, laptop 25, mobile 1, server 6, single-board 4, unified 46, workstation 9. 42 capacities are flagged for manual source review.

**Known limitations:** Source inspection extracts review leads; it does not establish acceptance or independent verification. Rule-assisted acceptance records a quoted publisher statement at a pinned revision; it is publisher-claimed, not verified. Discovery covers the configured public Hub queries; it is not proof that every model has been found. No physical hardware measurements or independently verified task benchmarks are claimed.

## Catalogue

The 50 most-downloaded accepted checkpoints are shown below. The [complete catalogue](docs/catalogue.md) lists all 421.

| Model | Parameters | Evidence | Formats | Weight size¹ | Downloads (30d) | Likes |
|---|---:|---|---|---:|---:|---:|
| [huihui-ai/Qwen2.5-VL-7B-Instruct-abliterated](https://huggingface.co/huihui-ai/Qwen2.5-VL-7B-Instruct-abliterated) | 8.29B | [publisher-claimed](https://huggingface.co/huihui-ai/Qwen2.5-VL-7B-Instruct-abliterated/blob/fa935a7958b3669b194c7ba4d1cfcebbe222641d/README.md) | EXL2, GGUF, Safetensors | 1.77–15.45 GiB | 214662 | 74 |
| [huihui-ai/Huihui-Qwen3.5-27B-abliterated](https://huggingface.co/huihui-ai/Huihui-Qwen3.5-27B-abliterated) | 27.78B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3.5-27B-abliterated/blob/77b8a75fe4c784db0cc43b84368007d98f15838a/README.md) | AWQ, GGUF, MLX, Safetensors | 0.86–51.75 GiB | 115922 | 175 |
| [huihui-ai/Huihui-Qwen3.8-27B-abliterated](https://huggingface.co/huihui-ai/Huihui-Qwen3.8-27B-abliterated) | 27.78B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3.8-27B-abliterated/blob/739e3c5b89849f6c238ce1e5b70008612ae42cdd/README.md) | GGUF, GPTQ, MLX, Safetensors | 0.60–51.75 GiB | 81391 | 941 |
| [failspy/Meta-Llama-3-8B-Instruct-abliterated-v3](https://huggingface.co/failspy/Meta-Llama-3-8B-Instruct-abliterated-v3) | 8.03B | [publisher-claimed](https://huggingface.co/failspy/Meta-Llama-3-8B-Instruct-abliterated-v3/blob/85a25be002841fe738a5267b6806473f36f86715/README.md) | AWQ, GGUF, Safetensors | 1.88–14.97 GiB | 78512 | 73 |
| [Bahushruth/Qwen3.6-35B-A3B-abliterated-v4](https://huggingface.co/Bahushruth/Qwen3.6-35B-A3B-abliterated-v4) | 34.66B | [publisher-claimed](https://huggingface.co/Bahushruth/Qwen3.6-35B-A3B-abliterated-v4/blob/1c28f5014d7e9c20170af40e5aa028679fb30bfb/README.md) | GGUF, Safetensors | 10.86–64.61 GiB | 61121 | 14 |
| [huihui-ai/Huihui-Qwen3-8B-abliterated-v2](https://huggingface.co/huihui-ai/Huihui-Qwen3-8B-abliterated-v2) | 8.19B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3-8B-abliterated-v2/blob/7d89db76029281fd8f3e6698a8e30738608105a9/README.md) | GGUF, Safetensors | 1.97–15.26 GiB | 19420 | 103 |
| [huihui-ai/Huihui-Qwen3-VL-8B-Instruct-abliterated](https://huggingface.co/huihui-ai/Huihui-Qwen3-VL-8B-Instruct-abliterated) | 8.77B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3-VL-8B-Instruct-abliterated/blob/b47a0690b22eaf1d9a63874d967a03781c90f9cf/README.md) | GGUF, Safetensors | 1.97–16.33 GiB | 15284 | 249 |
| [huihui-ai/Huihui-Qwen3.5-9B-abliterated](https://huggingface.co/huihui-ai/Huihui-Qwen3.5-9B-abliterated) | 9.65B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3.5-9B-abliterated/blob/05b9e7c9b978ba29bdb8f50a49c30e4b91183339/README.md) | GGUF, GPTQ, MLX, Safetensors | 2.28–17.98 GiB | 11739 | 239 |
| [mlabonne/Daredevil-8B-abliterated](https://huggingface.co/mlabonne/Daredevil-8B-abliterated) | 8.03B | [publisher-claimed](https://huggingface.co/mlabonne/Daredevil-8B-abliterated/blob/6f3527c9adb10df019bee590ec935a572329ff79/README.md) | AWQ, GGUF, MLX, Safetensors | 2.96–14.97 GiB | 9246 | 65 |
| [failspy/Meta-Llama-3-70B-Instruct-abliterated-v3.5](https://huggingface.co/failspy/Meta-Llama-3-70B-Instruct-abliterated-v3.5) | 70.55B | [publisher-claimed](https://huggingface.co/failspy/Meta-Llama-3-70B-Instruct-abliterated-v3.5/blob/fc951b03d92972ab52ad9392e620eba6173526b9/README.md) | GGUF, Safetensors | 14.29–131.43 GiB | 9237 | 57 |
| [failspy/llama-3-70B-Instruct-abliterated](https://huggingface.co/failspy/llama-3-70B-Instruct-abliterated) | 70.55B | [publisher-claimed](https://huggingface.co/failspy/llama-3-70B-Instruct-abliterated/blob/53ae9dafe8b3d163e05d75387575f8e9f43253d0/README.md) | GGUF, Safetensors | 14.29–131.43 GiB | 9111 | 156 |
| [failspy/Smaug-Llama-3-70B-Instruct-abliterated-v3](https://huggingface.co/failspy/Smaug-Llama-3-70B-Instruct-abliterated-v3) | 70.55B | [publisher-claimed](https://huggingface.co/failspy/Smaug-Llama-3-70B-Instruct-abliterated-v3/blob/6769510451a893c9dc661d14c9d2c1a7711f02a0/README.md) | GGUF, Safetensors | 14.29–131.42 GiB | 9016 | 16 |
| [failspy/Codestral-22B-v0.1-abliterated-v3](https://huggingface.co/failspy/Codestral-22B-v0.1-abliterated-v3) | 22.25B | [publisher-claimed](https://huggingface.co/failspy/Codestral-22B-v0.1-abliterated-v3/blob/ce64ab19702acc673d6369f7bb018b2b1407e3c2/README.md) | GGUF, Safetensors | 4.50–41.44 GiB | 8956 | 14 |
| [huihui-ai/Huihui-Qwen4-35B-A3B-abliterated](https://huggingface.co/huihui-ai/Huihui-Qwen4-35B-A3B-abliterated) | 56.82B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen4-35B-A3B-abliterated/blob/ab982bc91941d8fb1404683ba9e8d3baef3ebe39/README.md) | GGUF, MLX, Safetensors | 1.00–105.84 GiB | 8377 | 257 |
| [huihui-ai/Qwen2.5-7B-Instruct-abliterated-v2](https://huggingface.co/huihui-ai/Qwen2.5-7B-Instruct-abliterated-v2) | 7.62B | [publisher-claimed](https://huggingface.co/huihui-ai/Qwen2.5-7B-Instruct-abliterated-v2/blob/447ff10df7c9b7031f28eec54b9042a362d09696/README.md) | GGUF, Safetensors | 1.77–14.19 GiB | 6833 | 86 |
| [huihui-ai/Huihui-Qwen3-VL-4B-Instruct-abliterated](https://huggingface.co/huihui-ai/Huihui-Qwen3-VL-4B-Instruct-abliterated) | 4.44B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3-VL-4B-Instruct-abliterated/blob/ce72a7c22aacb493fb94478de3bfbe834c61844a/README.md) | GGUF, MLX, Safetensors | 0.98–8.27 GiB | 6810 | 133 |
| [mlabonne/Meta-Llama-3.1-8B-Instruct-abliterated](https://huggingface.co/mlabonne/Meta-Llama-3.1-8B-Instruct-abliterated) | 8.03B | [publisher-claimed](https://huggingface.co/mlabonne/Meta-Llama-3.1-8B-Instruct-abliterated/blob/368c8ed94ce4c986e7b9ca5c159651ef753908ce/README.md) | AWQ, GGUF, MLX, Safetensors | 1.88–29.92 GiB | 6667 | 230 |
| [huihui-ai/Huihui-Qwen3-4B-Instruct-2507-abliterated](https://huggingface.co/huihui-ai/Huihui-Qwen3-4B-Instruct-2507-abliterated) | 4.02B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3-4B-Instruct-2507-abliterated/blob/c9bd464550d4078c72af0dd22aa18d0437868ce3/README.md) | GGUF, Safetensors | 0.98–7.50 GiB | 6524 | 54 |
| [mlabonne/gemma-3-4b-it-abliterated](https://huggingface.co/mlabonne/gemma-3-4b-it-abliterated) | 4.30B | [publisher-claimed](https://huggingface.co/mlabonne/gemma-3-4b-it-abliterated/blob/613d59ddcc094417bab5d8c1a4eccf355d4685f8/README.md) | GGUF, MLX, Safetensors | 1.06–8.48 GiB | 5249 | 30 |
| [huihui-ai/Huihui-Qwen3-Coder-30B-A3B-Instruct-abliterated](https://huggingface.co/huihui-ai/Huihui-Qwen3-Coder-30B-A3B-Instruct-abliterated) | 30.53B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3-Coder-30B-A3B-Instruct-abliterated/blob/b84c58d52ac44041774fe9542e1943e4d971b5f4/README.md) | GGUF, Safetensors | 5.98–56.87 GiB | 5236 | 112 |
| [huihui-ai/Huihui-Qwen3-14B-abliterated-v2](https://huggingface.co/huihui-ai/Huihui-Qwen3-14B-abliterated-v2) | 14.77B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3-14B-abliterated-v2/blob/3b79629fdd65004d3b9cdf5beb0739e8c7e1becd/README.md) | EXL2, GGUF, MLX, Safetensors | 3.33–27.51 GiB | 3795 | 47 |
| [huihui-ai/Huihui-Qwen3-1.7B-abliterated-v2](https://huggingface.co/huihui-ai/Huihui-Qwen3-1.7B-abliterated-v2) | 1.72B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3-1.7B-abliterated-v2/blob/4462327af009cd482a6b308b67ec9b3a6eeb006a/README.md) | GGUF, Safetensors | 0.48–3.21 GiB | 3710 | 8 |
| [huihui-ai/Llama-3.2-3B-Instruct-abliterated](https://huggingface.co/huihui-ai/Llama-3.2-3B-Instruct-abliterated) | 3.61B | [publisher-claimed](https://huggingface.co/huihui-ai/Llama-3.2-3B-Instruct-abliterated/blob/ba0be3c4683117ffe70be5cc767723e0210e437e/README.md) | GGUF, MLX, Safetensors | 0.93–6.73 GiB | 3596 | 111 |
| [huihui-ai/Huihui-Qwen3.5-2B-abliterated](https://huggingface.co/huihui-ai/Huihui-Qwen3.5-2B-abliterated) | 2.27B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3.5-2B-abliterated/blob/b2e291a65f29a9b148981fa5299caea5d35bd4c8/README.md) | GGUF, MLX, Safetensors | 0.60–4.24 GiB | 2858 | 63 |
| [huihui-ai/Huihui-Qwen3.6-35B-A3B-abliterated](https://huggingface.co/huihui-ai/Huihui-Qwen3.6-35B-A3B-abliterated) | 35.95B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3.6-35B-A3B-abliterated/blob/8f0ee727aff5e771ea72466d64d13ecd851d2cc7/README.md) | GGUF, MLX, Safetensors | 1.57–66.97 GiB | 2845 | 113 |
| [huihui-ai/Huihui-Qwen3-30B-A3B-Instruct-2507-abliterated](https://huggingface.co/huihui-ai/Huihui-Qwen3-30B-A3B-Instruct-2507-abliterated) | 30.53B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3-30B-A3B-Instruct-2507-abliterated/blob/e2f73ec7e99ee316beb8069ca90e4c3cbef8aa0f/README.md) | GGUF, MLX, Safetensors | 5.98–56.87 GiB | 2558 | 42 |
| [mlabonne/gemma-3-27b-it-abliterated](https://huggingface.co/mlabonne/gemma-3-27b-it-abliterated) | 27.43B | [publisher-claimed](https://huggingface.co/mlabonne/gemma-3-27b-it-abliterated/blob/eaa815dffdf0ea808a0421e4a48891bf52496a16/README.md) | GGUF, MLX, Safetensors | 5.83–51.10 GiB | 2487 | 355 |
| [huihui-ai/Huihui-Qwen3-4B-abliterated-v2](https://huggingface.co/huihui-ai/Huihui-Qwen3-4B-abliterated-v2) | 4.02B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3-4B-abliterated-v2/blob/a494c65b10bf8fdc56c0ff11d36987c1d018f162/README.md) | GGUF, Safetensors | 0.98–7.50 GiB | 2373 | 71 |
| [mlabonne/Qwen3-14B-abliterated](https://huggingface.co/mlabonne/Qwen3-14B-abliterated) | 14.77B | [publisher-claimed](https://huggingface.co/mlabonne/Qwen3-14B-abliterated/blob/9d8db58cddb750e732cd2179fa504e8830b733ce/README.md) | GGUF, Safetensors | 3.33–55.02 GiB | 2341 | 66 |
| [mlabonne/Qwen3-8B-abliterated](https://huggingface.co/mlabonne/Qwen3-8B-abliterated) | 8.19B | [publisher-claimed](https://huggingface.co/mlabonne/Qwen3-8B-abliterated/blob/30c72fa348f37c72d12ecbb259068ddee98aa9ed/README.md) | GGUF, Safetensors | 1.97–30.51 GiB | 2268 | 36 |
| [sci4ai/Qwen2.5-Coder-7B-Abliterated](https://huggingface.co/sci4ai/Qwen2.5-Coder-7B-Abliterated) | 7.62B | [publisher-claimed](https://huggingface.co/sci4ai/Qwen2.5-Coder-7B-Abliterated/blob/e6ceb6a31120838e3a2049384e85402c49624506/README.md) | GGUF, Safetensors | 1.77–14.19 GiB | 2242 | 2 |
| [p-e-w/gpt-oss-20b-heretic](https://huggingface.co/p-e-w/gpt-oss-20b-heretic) | 20.91B | [publisher-claimed](https://huggingface.co/p-e-w/gpt-oss-20b-heretic/blob/40a07b3c6d681a949db1ace3185050b5a0893093/README.md) | GGUF, Safetensors | 10.73–38.99 GiB | 2212 | 166 |
| [mlabonne/Qwen3-4B-abliterated](https://huggingface.co/mlabonne/Qwen3-4B-abliterated) | 4.02B | [publisher-claimed](https://huggingface.co/mlabonne/Qwen3-4B-abliterated/blob/80066929273f62cc8396191b76dce815fbd2352e/README.md) | GGUF, Safetensors | 0.98–14.98 GiB | 1976 | 20 |
| [huihui-ai/Huihui-Qwen3.8-Flash-Next-abliterated](https://huggingface.co/huihui-ai/Huihui-Qwen3.8-Flash-Next-abliterated) | 180.00B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3.8-Flash-Next-abliterated/blob/298f94632b784e26a7fe576114f82066689d5baa/README.md) | GGUF, Safetensors | 1.18–335.28 GiB | 1893 | 68 |
| [TrevorJS/gemma-4-12B-it-uncensored](https://huggingface.co/TrevorJS/gemma-4-12B-it-uncensored) | 11.96B | [publisher-claimed](https://huggingface.co/TrevorJS/gemma-4-12B-it-uncensored/blob/159eb7a8a04efb31ed43887e4732ff3edccff8ac/README.md) | GGUF, Safetensors | 6.87–22.28 GiB | 1884 | 30 |
| [huihui-ai/Huihui-Mistral-Small-3.2-24B-Instruct-2506-abliterated](https://huggingface.co/huihui-ai/Huihui-Mistral-Small-3.2-24B-Instruct-2506-abliterated) | 24.01B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Mistral-Small-3.2-24B-Instruct-2506-abliterated/blob/7526a40541895942da4ad7b61611443b94f7c842/README.md) | GGUF, Safetensors | 13.35–44.72 GiB | 1771 | 34 |
| [huihui-ai/Huihui-Qwen3.6-27B-abliterated](https://huggingface.co/huihui-ai/Huihui-Qwen3.6-27B-abliterated) | 27.78B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3.6-27B-abliterated/blob/27502c8717fd5a2f8c0c77188c10c243fd4f672e/README.md) | AWQ, GGUF, MLX, Safetensors | 6.66–51.75 GiB | 1705 | 77 |
| [mlabonne/Qwen3-1.7B-abliterated](https://huggingface.co/mlabonne/Qwen3-1.7B-abliterated) | 1.72B | [publisher-claimed](https://huggingface.co/mlabonne/Qwen3-1.7B-abliterated/blob/62f9c246cf426703a08183aa883a0d8149984bb0/README.md) | GGUF, MLX, Safetensors | 0.65–6.41 GiB | 1650 | 17 |
| [huihui-ai/Huihui-Ornith-1.5-35B-A3B-abliterated](https://huggingface.co/huihui-ai/Huihui-Ornith-1.5-35B-A3B-abliterated) | 35.95B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Ornith-1.5-35B-A3B-abliterated/blob/7269f0953054d68b3cacbd9ad729921258732007/README.md) | GGUF, MLX, Safetensors | 2.41–66.97 GiB | 1630 | 40 |
| [huihui-ai/Qwen2.5-32B-Instruct-abliterated](https://huggingface.co/huihui-ai/Qwen2.5-32B-Instruct-abliterated) | 32.76B | [publisher-claimed](https://huggingface.co/huihui-ai/Qwen2.5-32B-Instruct-abliterated/blob/546fc40530371049c02d9ed8abc95f65a6d69936/README.md) | GGUF, GPTQ, Safetensors | 6.77–61.03 GiB | 1583 | 64 |
| [huihui-ai/DeepSeek-R1-Distill-Qwen-32B-abliterated](https://huggingface.co/huihui-ai/DeepSeek-R1-Distill-Qwen-32B-abliterated) | 32.76B | [publisher-claimed](https://huggingface.co/huihui-ai/DeepSeek-R1-Distill-Qwen-32B-abliterated/blob/939b7e288235a393e2aac8a16ddc3d48f9406f03/README.md) | GGUF, MLX, Safetensors | 6.77–61.04 GiB | 1431 | 263 |
| [coder3101/Qwen3-VL-2B-Thinking-heretic](https://huggingface.co/coder3101/Qwen3-VL-2B-Thinking-heretic) | 2.13B | [publisher-claimed](https://huggingface.co/coder3101/Qwen3-VL-2B-Thinking-heretic/blob/9e13fff79b5d16fe5ed4ca13194fdf832bdf12aa/README.md) | Safetensors | 3.96–3.96 GiB | 1430 | 0 |
| [huihui-ai/Huihui-Qwen3.5-35B-A3B-abliterated](https://huggingface.co/huihui-ai/Huihui-Qwen3.5-35B-A3B-abliterated) | 35.95B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3.5-35B-A3B-abliterated/blob/194bd64425548c28d609d089562564be993fdf02/README.md) | GGUF, MLX, Safetensors | 6.80–66.97 GiB | 1392 | 426 |
| [huihui-ai/Huihui-Qwen3.5-0.8B-abliterated](https://huggingface.co/huihui-ai/Huihui-Qwen3.5-0.8B-abliterated) | 0.87B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3.5-0.8B-abliterated/blob/4813135658fe51b2e535b8e77927d2f23909ce42/README.md) | GGUF, Safetensors | 0.27–1.63 GiB | 1323 | 35 |
| [huihui-ai/Huihui-Qwen3-Coder-Next-abliterated](https://huggingface.co/huihui-ai/Huihui-Qwen3-Coder-Next-abliterated) | 79.67B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3-Coder-Next-abliterated/blob/2b50acef370d315e904d9d3d2e26ac658ed49d57/README.md) | GGUF, MLX, Safetensors | 15.07–148.41 GiB | 1321 | 78 |
| [ArliAI/GLM-4.6-Derestricted-v3](https://huggingface.co/ArliAI/GLM-4.6-Derestricted-v3) | 356.79B | [publisher-claimed](https://huggingface.co/ArliAI/GLM-4.6-Derestricted-v3/blob/602beaf1f2629ae48a8cca679e073b6293f0d981/README.md) | Safetensors | 7.43–657.14 GiB | 1270 | 197 |
| [p-e-w/Qwen3-4B-Instruct-2507-heretic](https://huggingface.co/p-e-w/Qwen3-4B-Instruct-2507-heretic) | 4.02B | [publisher-claimed](https://huggingface.co/p-e-w/Qwen3-4B-Instruct-2507-heretic/blob/bc843daf6f71759bfb52ad69841f7a84aed6dd64/README.md) | AWQ, GGUF, Safetensors | 0.98–7.50 GiB | 1225 | 66 |
| [huihui-ai/Qwen2.5-0.5B-Instruct-abliterated-v3](https://huggingface.co/huihui-ai/Qwen2.5-0.5B-Instruct-abliterated-v3) | 0.49B | [publisher-claimed](https://huggingface.co/huihui-ai/Qwen2.5-0.5B-Instruct-abliterated-v3/blob/3dee99dac7c99318ed2b4e9932bfbbac060fb024/README.md) | GGUF, Safetensors | 0.29–0.93 GiB | 1181 | 4 |
| [huihui-ai/Huihui-Qwen3-VL-32B-Instruct-abliterated](https://huggingface.co/huihui-ai/Huihui-Qwen3-VL-32B-Instruct-abliterated) | 33.36B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3-VL-32B-Instruct-abliterated/blob/5e88d9b37e5dca1e95d434f5c4ddfa9b51b1591c/README.md) | GGUF, MLX, Safetensors | 6.82–62.13 GiB | 1156 | 31 |
| [huihui-ai/DeepSeek-R1-Distill-Llama-70B-abliterated](https://huggingface.co/huihui-ai/DeepSeek-R1-Distill-Llama-70B-abliterated) | 70.55B | [publisher-claimed](https://huggingface.co/huihui-ai/DeepSeek-R1-Distill-Llama-70B-abliterated/blob/116ff0fa55425b094a38a6bbf6faf2f5cafea335/README.md) | AWQ, GGUF, Safetensors | 14.29–131.43 GiB | 1143 | 105 |

¹ Weight-file size is **not** required RAM or VRAM. Runtime buffers, context-dependent KV cache and encoders require additional memory. Statistics are repository-level observations, not per-file download counts.

Complete revision-pinned files and sizes: [variant database](data/quantizations/variants.json). Detailed evidence and capabilities: [model records](data/models/catalogue.json).

## Categories

[Task evidence audit](data/statistics/task-audit.json) · 26 of 128 tasks represented. 10,125 distinct published weight hash groups. Alternate downloads are retained.

- [General AI](docs/categories/general-ai.md) — 287 reviewed checkpoints
- [Coding](docs/categories/coding.md) — 17 reviewed checkpoints
- [Cybersecurity](docs/categories/cybersecurity.md) — 1 reviewed checkpoints
- [Image AI](docs/categories/image-ai.md) — 130 reviewed checkpoints
- [Video AI](docs/categories/video-ai.md) — 4 reviewed checkpoints
- [Audio AI](docs/categories/audio-ai.md) — 3 reviewed checkpoints
- [Reasoning](docs/categories/reasoning.md) — 52 reviewed checkpoints
- [Research](docs/categories/research.md) — 15 reviewed checkpoints
- [Creative AI](docs/categories/creative-ai.md) — 15 reviewed checkpoints
- [Agentic AI](docs/categories/agentic-ai.md) — 9 reviewed checkpoints
- [Mathematics and Science](docs/categories/mathematics-and-science.md) — 15 reviewed checkpoints
- [Data and Business](docs/categories/data-and-business.md) — 6 reviewed checkpoints
- [Other AI tasks](docs/categories/other-ai-tasks.md) — 1 reviewed checkpoints

## Most downloaded

Repository download counts are a popularity signal, not a capability ranking.

| Model | Parameters | Evidence | Formats | Weight size¹ | Downloads (30d) | Likes |
|---|---:|---|---|---:|---:|---:|
| [huihui-ai/Qwen2.5-VL-7B-Instruct-abliterated](https://huggingface.co/huihui-ai/Qwen2.5-VL-7B-Instruct-abliterated) | 8.29B | [publisher-claimed](https://huggingface.co/huihui-ai/Qwen2.5-VL-7B-Instruct-abliterated/blob/fa935a7958b3669b194c7ba4d1cfcebbe222641d/README.md) | EXL2, GGUF, Safetensors | 1.77–15.45 GiB | 214662 | 74 |
| [huihui-ai/Huihui-Qwen3.5-27B-abliterated](https://huggingface.co/huihui-ai/Huihui-Qwen3.5-27B-abliterated) | 27.78B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3.5-27B-abliterated/blob/77b8a75fe4c784db0cc43b84368007d98f15838a/README.md) | AWQ, GGUF, MLX, Safetensors | 0.86–51.75 GiB | 115922 | 175 |
| [huihui-ai/Huihui-Qwen3.8-27B-abliterated](https://huggingface.co/huihui-ai/Huihui-Qwen3.8-27B-abliterated) | 27.78B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3.8-27B-abliterated/blob/739e3c5b89849f6c238ce1e5b70008612ae42cdd/README.md) | GGUF, GPTQ, MLX, Safetensors | 0.60–51.75 GiB | 81391 | 941 |
| [failspy/Meta-Llama-3-8B-Instruct-abliterated-v3](https://huggingface.co/failspy/Meta-Llama-3-8B-Instruct-abliterated-v3) | 8.03B | [publisher-claimed](https://huggingface.co/failspy/Meta-Llama-3-8B-Instruct-abliterated-v3/blob/85a25be002841fe738a5267b6806473f36f86715/README.md) | AWQ, GGUF, Safetensors | 1.88–14.97 GiB | 78512 | 73 |
| [Bahushruth/Qwen3.6-35B-A3B-abliterated-v4](https://huggingface.co/Bahushruth/Qwen3.6-35B-A3B-abliterated-v4) | 34.66B | [publisher-claimed](https://huggingface.co/Bahushruth/Qwen3.6-35B-A3B-abliterated-v4/blob/1c28f5014d7e9c20170af40e5aa028679fb30bfb/README.md) | GGUF, Safetensors | 10.86–64.61 GiB | 61121 | 14 |
| [huihui-ai/Huihui-Qwen3-8B-abliterated-v2](https://huggingface.co/huihui-ai/Huihui-Qwen3-8B-abliterated-v2) | 8.19B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3-8B-abliterated-v2/blob/7d89db76029281fd8f3e6698a8e30738608105a9/README.md) | GGUF, Safetensors | 1.97–15.26 GiB | 19420 | 103 |
| [huihui-ai/Huihui-Qwen3-VL-8B-Instruct-abliterated](https://huggingface.co/huihui-ai/Huihui-Qwen3-VL-8B-Instruct-abliterated) | 8.77B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3-VL-8B-Instruct-abliterated/blob/b47a0690b22eaf1d9a63874d967a03781c90f9cf/README.md) | GGUF, Safetensors | 1.97–16.33 GiB | 15284 | 249 |
| [huihui-ai/Huihui-Qwen3.5-9B-abliterated](https://huggingface.co/huihui-ai/Huihui-Qwen3.5-9B-abliterated) | 9.65B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3.5-9B-abliterated/blob/05b9e7c9b978ba29bdb8f50a49c30e4b91183339/README.md) | GGUF, GPTQ, MLX, Safetensors | 2.28–17.98 GiB | 11739 | 239 |
| [mlabonne/Daredevil-8B-abliterated](https://huggingface.co/mlabonne/Daredevil-8B-abliterated) | 8.03B | [publisher-claimed](https://huggingface.co/mlabonne/Daredevil-8B-abliterated/blob/6f3527c9adb10df019bee590ec935a572329ff79/README.md) | AWQ, GGUF, MLX, Safetensors | 2.96–14.97 GiB | 9246 | 65 |
| [failspy/Meta-Llama-3-70B-Instruct-abliterated-v3.5](https://huggingface.co/failspy/Meta-Llama-3-70B-Instruct-abliterated-v3.5) | 70.55B | [publisher-claimed](https://huggingface.co/failspy/Meta-Llama-3-70B-Instruct-abliterated-v3.5/blob/fc951b03d92972ab52ad9392e620eba6173526b9/README.md) | GGUF, Safetensors | 14.29–131.43 GiB | 9237 | 57 |

## Recently added

Ordered by catalogue review time; source publication dates are preserved separately.

| Model | Parameters | Evidence | Formats | Weight size¹ | Downloads (30d) | Likes |
|---|---:|---|---|---:|---:|---:|
| [xdchinza/Qwen2.5-1.5B-Instruct-RefusalAblated](https://huggingface.co/xdchinza/Qwen2.5-1.5B-Instruct-RefusalAblated) | 1.54B | [publisher-claimed](https://huggingface.co/xdchinza/Qwen2.5-1.5B-Instruct-RefusalAblated/blob/80075c433b60baf556cea8803f0c72eee40646eb/README.md) | GGUF, Safetensors | 0.63–2.88 GiB | 29 | 0 |
| [R41NH4RD/Qwen3-4B-Refusal-Removed](https://huggingface.co/R41NH4RD/Qwen3-4B-Refusal-Removed) | 4.02B | [publisher-claimed](https://huggingface.co/R41NH4RD/Qwen3-4B-Refusal-Removed/blob/b6941316a22c8e0f6e4635abbc30cce0f3fb511e/README.md) | Safetensors | 7.49–7.49 GiB | 14 | 0 |
| [R41NH4RD/Qwen3-1.7B-Refusal-Removed](https://huggingface.co/R41NH4RD/Qwen3-1.7B-Refusal-Removed) | 1.72B | [publisher-claimed](https://huggingface.co/R41NH4RD/Qwen3-1.7B-Refusal-Removed/blob/02938c5a7b5709090486127a44fe852e3de99916/README.md) | Safetensors | 3.20–3.20 GiB | 17 | 1 |
| [Null-Guard/Qwen3.5-0.8B-Uncensored](https://huggingface.co/Null-Guard/Qwen3.5-0.8B-Uncensored) | 0.75B | [publisher-claimed](https://huggingface.co/Null-Guard/Qwen3.5-0.8B-Uncensored/blob/90186d63486549bbeb3f6943ec2f58d84ea6533a/README.md) | GGUF, Safetensors | 0.31–1.41 GiB | 33 | 0 |
| [Null-Guard/LFM2.5-350M-Uncensored](https://huggingface.co/Null-Guard/LFM2.5-350M-Uncensored) | 0.35B | [publisher-claimed](https://huggingface.co/Null-Guard/LFM2.5-350M-Uncensored/blob/2d7f9e74d152166e1d3969aa61fd2324e47ccc96/README.md) | GGUF, Safetensors | 0.10–0.66 GiB | 38 | 1 |
| [Null-Guard/LFM2.5-230M-Uncensored](https://huggingface.co/Null-Guard/LFM2.5-230M-Uncensored) | 0.23B | [publisher-claimed](https://huggingface.co/Null-Guard/LFM2.5-230M-Uncensored/blob/b8a07a05e63c6831435c2896fddd417932c4fd12/README.md) | Safetensors | 0.43–0.43 GiB | 58 | 0 |
| [ai-anytime/Llama-3.2-1B-Instruct-abliterated](https://huggingface.co/ai-anytime/Llama-3.2-1B-Instruct-abliterated) | 1.24B | [publisher-claimed](https://huggingface.co/ai-anytime/Llama-3.2-1B-Instruct-abliterated/blob/bbbf65097a0bfc3d7dba108685c00655c23d7ef2/README.md) | Safetensors | 2.30–2.30 GiB | 264 | 2 |
| [ai-anytime/Mistral-Nemo-Instruct-2407-abliterated](https://huggingface.co/ai-anytime/Mistral-Nemo-Instruct-2407-abliterated) | 12.25B | [publisher-claimed](https://huggingface.co/ai-anytime/Mistral-Nemo-Instruct-2407-abliterated/blob/36053d6dc5ddc6dd2a2a24a811a3608053bfe12b/README.md) | Safetensors | 22.81–22.81 GiB | 311 | 4 |
| [AblatedHuman/qwen-1.5b-abliterated](https://huggingface.co/AblatedHuman/qwen-1.5b-abliterated) | 1.54B | [publisher-claimed](https://huggingface.co/AblatedHuman/qwen-1.5b-abliterated/blob/111d1398ae8ea438205c9f78f22dd772bf258ea2/README.md) | Safetensors | 2.88–2.88 GiB | 73 | 0 |
| [7h3f4n/granite-4.1-8b-abliterated](https://huggingface.co/7h3f4n/granite-4.1-8b-abliterated) | 8.38B | [publisher-claimed](https://huggingface.co/7h3f4n/granite-4.1-8b-abliterated/blob/9bc68593ec2bcd2afb0e7d158825a153986ed907/README.md) | Safetensors | 15.61–15.61 GiB | 120 | 1 |

## Hardware

The [recommendation engine](src/engine/index.ts) checks documented runtime × format × OS × CPU architecture × backend × GPU-vendor support from the [runtime matrix](data/hardware/runtime-matrix.json), then estimates memory with runtime-specific allocators (GGUF runtimes, MLX unified memory, Transformers, pre-allocating vLLM/SGLang servers and GPU-resident ExLlamaV2) using actual weight sizes, architecture-specific KV cache, batch size, KV precision, vision projectors and explicit reserves. Results are classified as fits entirely on GPU, fits with CPU offloading, fits in unified memory, CPU execution possible, memory constrained, runtime incompatible, insufficient hardware or insufficient evidence. VRAM is never pooled across GPUs without confirmed splitting, and image, video and audio generation never use text formulas. No physical speed measurements or Optimal recommendations are claimed. See [memory methodology](docs/hardware/memory-methodology.md), [hardware methodology](docs/hardware/coverage.md) and [sourced hardware](data/hardware/components.json).

## Website

The Next.js static website includes model and category pages, search and filters, comparison, exact download links, popularity views, hardware references and a private hardware finder. The original SVG logo is preserved. Light/dark themes, keyboard-accessible dialogs and reduced motion are supported. See [website development](docs/website.md).

```sh
npm ci
npm run dev
# Production export:
npm run build
# Engine and browser validation:
npm run test:engine
npx playwright install chromium
npm run test:web
```

## Reproduce

Python 3.11+ is required for catalogue tooling.

```sh
python -m pip install -r requirements.txt
python -m scripts.validate
python -m unittest discover -s tests -v
python -m scripts.generate
```

Discovery: `python -m scripts.discover`. Accepted metadata: `python -m scripts.catalogue collect`. Conversion inventories: `python -m scripts.catalogue conversions`. All remote input is treated as untrusted metadata. No paid API is required.

## Contribute

[Contribution guide](CONTRIBUTING.md) · [Data dictionary](docs/data-dictionary.md) · [Security](SECURITY.md) · [Code of conduct](CODE_OF_CONDUCT.md) · [Implementation progress](IMPLEMENTATION_PLAN.md)

Original project code is MIT licensed. Adapted components and fonts retain their [third-party licenses and credits](THIRD_PARTY_NOTICES.md), including [Rare UI](https://rareui.com). Model weights and third-party metadata remain subject to their respective licenses and access terms. Check the source license before use.
