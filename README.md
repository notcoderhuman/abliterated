![Abliterated Forge](assets/abliterated-forge.svg)

# Abliterated Forge

**Discover. Compare. Run.**

An evidence-led catalogue of locally downloadable, weight-abliterated AI checkpoints and their published conversions.

**Creator and maintainer: Ayush Vij ([@notcoderhuman](https://github.com/notcoderhuman)).**

> [Explore Abliterated Forge](https://abliterated-forge.vercel.app/) — an initial research catalogue with conservative, browser-local hardware estimates. Publisher claims are not independent verification.

**30,129 candidates discovered · 13 reviewed checkpoints · 770 available weight configurations · 4/13 categories populated**

Independent verification: **0**. Publisher-claimed: **13**. Statistics snapshot: `2026-12-23T11:25:01.393157Z`.

## Contents

[Inclusion policy](#inclusion-policy) · [Catalogue](#catalogue) · [Categories](#categories) · [Most downloaded](#most-downloaded) · [Recently added](#recently-added) · [Hardware](#hardware) · [Contribute](#contribute)

## Inclusion policy

Only checkpoints with reviewed documentation of weight-space abliteration are listed. Ordinary uncensored fine-tunes, prompt jailbreaks, runtime-only suppression and unsupported marketing claims are excluded. Quantizations remain linked to their parent checkpoint and do not inflate checkpoint counts.

- **Verified:** independent checkpoint-specific evidence supports the modification.
- **Publisher-claimed:** the publisher documents weight modification; independent confirmation is unavailable.
- **Unverified:** insufficient evidence; retained only in the candidate queue.

See [verification methodology](docs/methodology.md), [coverage and limitations](docs/coverage.md), and the [review ledger](data/sources/reviews.json). No weights were executed or physically benchmarked.

## Catalogue

| Model | Parameters | Evidence | Formats | Weight size¹ | Downloads (30d) | Likes |
|---|---:|---|---|---:|---:|---:|
| [failspy/Codestral-22B-v0.1-abliterated-v3](https://huggingface.co/failspy/Codestral-22B-v0.1-abliterated-v3) | 22.25B | [publisher-claimed](https://huggingface.co/failspy/Codestral-22B-v0.1-abliterated-v3/blob/ce64ab19702acc673d6369f7bb018b2b1407e3c2/README.md) | GGUF, Safetensors | 4.50–41.44 GiB | 8956 | 14 |
| [failspy/Llama-3-8B-Instruct-abliterated](https://huggingface.co/failspy/Llama-3-8B-Instruct-abliterated) | 8.03B | [publisher-claimed](https://huggingface.co/failspy/Llama-3-8B-Instruct-abliterated/blob/dd67dd055661e4cbcedb0ed2431693d9cc3be6e0/README.md) | GGUF, Safetensors | 1.88–14.97 GiB | 606 | 14 |
| [failspy/Phi-3-mini-128k-instruct-abliterated-v3](https://huggingface.co/failspy/Phi-3-mini-128k-instruct-abliterated-v3) | 3.82B | [publisher-claimed](https://huggingface.co/failspy/Phi-3-mini-128k-instruct-abliterated-v3/blob/4d7bf11e0b03ac88c33d5f45130e8428bc1a93e9/README.md) | GGUF, Safetensors | 1.32–7.12 GiB | 96 | 16 |
| [failspy/llama-3-70B-Instruct-abliterated](https://huggingface.co/failspy/llama-3-70B-Instruct-abliterated) | 70.55B | [publisher-claimed](https://huggingface.co/failspy/llama-3-70B-Instruct-abliterated/blob/53ae9dafe8b3d163e05d75387575f8e9f43253d0/README.md) | GGUF, Safetensors | 14.29–131.43 GiB | 9111 | 155 |
| [huihui-ai/DeepSeek-R1-Distill-Qwen-7B-abliterated-v2](https://huggingface.co/huihui-ai/DeepSeek-R1-Distill-Qwen-7B-abliterated-v2) | 7.62B | [publisher-claimed](https://huggingface.co/huihui-ai/DeepSeek-R1-Distill-Qwen-7B-abliterated-v2/blob/03f2ebe6efc082cd416af9bce842c8b65f7484a2/README.md) | GGUF, MLX, Safetensors | 1.77–14.19 GiB | 873 | 58 |
| [huihui-ai/Huihui-Qwen3-0.6B-abliterated-v2](https://huggingface.co/huihui-ai/Huihui-Qwen3-0.6B-abliterated-v2) | 0.60B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3-0.6B-abliterated-v2/blob/0b07fe64bac9f656135b4f79d9cc6a19ef9d98f9/README.md) | GGUF, Safetensors | 0.19–1.12 GiB | 915 | 15 |
| [huihui-ai/Huihui-Qwen3-30B-A3B-Instruct-2507-abliterated](https://huggingface.co/huihui-ai/Huihui-Qwen3-30B-A3B-Instruct-2507-abliterated) | 30.53B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3-30B-A3B-Instruct-2507-abliterated/blob/e2f73ec7e99ee316beb8069ca90e4c3cbef8aa0f/README.md) | GGUF, MLX, Safetensors | 5.98–56.87 GiB | 2558 | 42 |
| [huihui-ai/Huihui-Qwen3-4B-abliterated-v2](https://huggingface.co/huihui-ai/Huihui-Qwen3-4B-abliterated-v2) | 4.02B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3-4B-abliterated-v2/blob/a494c65b10bf8fdc56c0ff11d36987c1d018f162/README.md) | GGUF, Safetensors | 0.98–7.50 GiB | 2373 | 71 |
| [huihui-ai/Huihui-Qwen3-8B-abliterated-v2](https://huggingface.co/huihui-ai/Huihui-Qwen3-8B-abliterated-v2) | 8.19B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3-8B-abliterated-v2/blob/7d89db76029281fd8f3e6698a8e30738608105a9/README.md) | GGUF, Safetensors | 1.97–15.26 GiB | 19420 | 103 |
| [huihui-ai/Huihui-Qwen3-VL-2B-Instruct-abliterated](https://huggingface.co/huihui-ai/Huihui-Qwen3-VL-2B-Instruct-abliterated) | 2.13B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3-VL-2B-Instruct-abliterated/blob/96b5bc67c206b3bf4456e3245a8d162ef5d87719/README.md) | GGUF, MLX, Safetensors | 0.48–6.42 GiB | 612 | 24 |
| [huihui-ai/Qwen2.5-7B-Instruct-abliterated-v2](https://huggingface.co/huihui-ai/Qwen2.5-7B-Instruct-abliterated-v2) | 7.62B | [publisher-claimed](https://huggingface.co/huihui-ai/Qwen2.5-7B-Instruct-abliterated-v2/blob/447ff10df7c9b7031f28eec54b9042a362d09696/README.md) | GGUF, Safetensors | 1.77–14.19 GiB | 6833 | 86 |
| [mlabonne/Meta-Llama-3.1-8B-Instruct-abliterated](https://huggingface.co/mlabonne/Meta-Llama-3.1-8B-Instruct-abliterated) | 8.03B | [publisher-claimed](https://huggingface.co/mlabonne/Meta-Llama-3.1-8B-Instruct-abliterated/blob/368c8ed94ce4c986e7b9ca5c159651ef753908ce/README.md) | AWQ, GGUF, MLX, Safetensors | 1.88–29.92 GiB | 6667 | 230 |
| [mlabonne/Qwen3-0.6B-abliterated](https://huggingface.co/mlabonne/Qwen3-0.6B-abliterated) | 0.60B | [publisher-claimed](https://huggingface.co/mlabonne/Qwen3-0.6B-abliterated/blob/41f8d678c35975a24212ba092993ac034e2fccdc/README.md) | GGUF, Safetensors | 0.25–2.22 GiB | 814 | 16 |

¹ Weight-file size is **not** required RAM or VRAM. Runtime buffers, context-dependent KV cache and encoders require additional memory. Statistics are repository-level observations, not per-file download counts.

Complete revision-pinned files and sizes: [variant database](data/quantizations/variants.json). Detailed evidence and capabilities: [model records](data/models/catalogue.json).

## Categories

- [General AI](docs/categories/general-ai.md) — 10 reviewed checkpoints
- [Coding](docs/categories/coding.md) — 1 reviewed checkpoints
- [Cybersecurity](docs/categories/cybersecurity.md) — 0 reviewed checkpoints
- [Image AI](docs/categories/image-ai.md) — 1 reviewed checkpoints
- [Video AI](docs/categories/video-ai.md) — 0 reviewed checkpoints
- [Audio AI](docs/categories/audio-ai.md) — 0 reviewed checkpoints
- [Reasoning](docs/categories/reasoning.md) — 1 reviewed checkpoints
- [Research](docs/categories/research.md) — 0 reviewed checkpoints
- [Creative AI](docs/categories/creative-ai.md) — 0 reviewed checkpoints
- [Agentic AI](docs/categories/agentic-ai.md) — 0 reviewed checkpoints
- [Mathematics and Science](docs/categories/mathematics-and-science.md) — 0 reviewed checkpoints
- [Data and Business](docs/categories/data-and-business.md) — 0 reviewed checkpoints
- [Other AI tasks](docs/categories/other-ai-tasks.md) — 0 reviewed checkpoints

## Most downloaded

Repository download counts are a popularity signal, not a capability ranking.

| Model | Parameters | Evidence | Formats | Weight size¹ | Downloads (30d) | Likes |
|---|---:|---|---|---:|---:|---:|
| [huihui-ai/Huihui-Qwen3-8B-abliterated-v2](https://huggingface.co/huihui-ai/Huihui-Qwen3-8B-abliterated-v2) | 8.19B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3-8B-abliterated-v2/blob/7d89db76029281fd8f3e6698a8e30738608105a9/README.md) | GGUF, Safetensors | 1.97–15.26 GiB | 19420 | 103 |
| [failspy/llama-3-70B-Instruct-abliterated](https://huggingface.co/failspy/llama-3-70B-Instruct-abliterated) | 70.55B | [publisher-claimed](https://huggingface.co/failspy/llama-3-70B-Instruct-abliterated/blob/53ae9dafe8b3d163e05d75387575f8e9f43253d0/README.md) | GGUF, Safetensors | 14.29–131.43 GiB | 9111 | 155 |
| [failspy/Codestral-22B-v0.1-abliterated-v3](https://huggingface.co/failspy/Codestral-22B-v0.1-abliterated-v3) | 22.25B | [publisher-claimed](https://huggingface.co/failspy/Codestral-22B-v0.1-abliterated-v3/blob/ce64ab19702acc673d6369f7bb018b2b1407e3c2/README.md) | GGUF, Safetensors | 4.50–41.44 GiB | 8956 | 14 |
| [huihui-ai/Qwen2.5-7B-Instruct-abliterated-v2](https://huggingface.co/huihui-ai/Qwen2.5-7B-Instruct-abliterated-v2) | 7.62B | [publisher-claimed](https://huggingface.co/huihui-ai/Qwen2.5-7B-Instruct-abliterated-v2/blob/447ff10df7c9b7031f28eec54b9042a362d09696/README.md) | GGUF, Safetensors | 1.77–14.19 GiB | 6833 | 86 |
| [mlabonne/Meta-Llama-3.1-8B-Instruct-abliterated](https://huggingface.co/mlabonne/Meta-Llama-3.1-8B-Instruct-abliterated) | 8.03B | [publisher-claimed](https://huggingface.co/mlabonne/Meta-Llama-3.1-8B-Instruct-abliterated/blob/368c8ed94ce4c986e7b9ca5c159651ef753908ce/README.md) | AWQ, GGUF, MLX, Safetensors | 1.88–29.92 GiB | 6667 | 230 |
| [huihui-ai/Huihui-Qwen3-30B-A3B-Instruct-2507-abliterated](https://huggingface.co/huihui-ai/Huihui-Qwen3-30B-A3B-Instruct-2507-abliterated) | 30.53B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3-30B-A3B-Instruct-2507-abliterated/blob/e2f73ec7e99ee316beb8069ca90e4c3cbef8aa0f/README.md) | GGUF, MLX, Safetensors | 5.98–56.87 GiB | 2558 | 42 |
| [huihui-ai/Huihui-Qwen3-4B-abliterated-v2](https://huggingface.co/huihui-ai/Huihui-Qwen3-4B-abliterated-v2) | 4.02B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3-4B-abliterated-v2/blob/a494c65b10bf8fdc56c0ff11d36987c1d018f162/README.md) | GGUF, Safetensors | 0.98–7.50 GiB | 2373 | 71 |
| [huihui-ai/Huihui-Qwen3-0.6B-abliterated-v2](https://huggingface.co/huihui-ai/Huihui-Qwen3-0.6B-abliterated-v2) | 0.60B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3-0.6B-abliterated-v2/blob/0b07fe64bac9f656135b4f79d9cc6a19ef9d98f9/README.md) | GGUF, Safetensors | 0.19–1.12 GiB | 915 | 15 |
| [huihui-ai/DeepSeek-R1-Distill-Qwen-7B-abliterated-v2](https://huggingface.co/huihui-ai/DeepSeek-R1-Distill-Qwen-7B-abliterated-v2) | 7.62B | [publisher-claimed](https://huggingface.co/huihui-ai/DeepSeek-R1-Distill-Qwen-7B-abliterated-v2/blob/03f2ebe6efc082cd416af9bce842c8b65f7484a2/README.md) | GGUF, MLX, Safetensors | 1.77–14.19 GiB | 873 | 58 |
| [mlabonne/Qwen3-0.6B-abliterated](https://huggingface.co/mlabonne/Qwen3-0.6B-abliterated) | 0.60B | [publisher-claimed](https://huggingface.co/mlabonne/Qwen3-0.6B-abliterated/blob/41f8d678c35975a24212ba092993ac034e2fccdc/README.md) | GGUF, Safetensors | 0.25–2.22 GiB | 814 | 16 |

## Recently added

Ordered by catalogue review time; source publication dates are preserved separately.

| Model | Parameters | Evidence | Formats | Weight size¹ | Downloads (30d) | Likes |
|---|---:|---|---|---:|---:|---:|
| [mlabonne/Qwen3-0.6B-abliterated](https://huggingface.co/mlabonne/Qwen3-0.6B-abliterated) | 0.60B | [publisher-claimed](https://huggingface.co/mlabonne/Qwen3-0.6B-abliterated/blob/41f8d678c35975a24212ba092993ac034e2fccdc/README.md) | GGUF, Safetensors | 0.25–2.22 GiB | 814 | 16 |
| [huihui-ai/Huihui-Qwen3-VL-2B-Instruct-abliterated](https://huggingface.co/huihui-ai/Huihui-Qwen3-VL-2B-Instruct-abliterated) | 2.13B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3-VL-2B-Instruct-abliterated/blob/96b5bc67c206b3bf4456e3245a8d162ef5d87719/README.md) | GGUF, MLX, Safetensors | 0.48–6.42 GiB | 612 | 24 |
| [huihui-ai/Huihui-Qwen3-30B-A3B-Instruct-2507-abliterated](https://huggingface.co/huihui-ai/Huihui-Qwen3-30B-A3B-Instruct-2507-abliterated) | 30.53B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3-30B-A3B-Instruct-2507-abliterated/blob/e2f73ec7e99ee316beb8069ca90e4c3cbef8aa0f/README.md) | GGUF, MLX, Safetensors | 5.98–56.87 GiB | 2558 | 42 |
| [huihui-ai/Huihui-Qwen3-8B-abliterated-v2](https://huggingface.co/huihui-ai/Huihui-Qwen3-8B-abliterated-v2) | 8.19B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3-8B-abliterated-v2/blob/7d89db76029281fd8f3e6698a8e30738608105a9/README.md) | GGUF, Safetensors | 1.97–15.26 GiB | 19420 | 103 |
| [huihui-ai/Huihui-Qwen3-4B-abliterated-v2](https://huggingface.co/huihui-ai/Huihui-Qwen3-4B-abliterated-v2) | 4.02B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3-4B-abliterated-v2/blob/a494c65b10bf8fdc56c0ff11d36987c1d018f162/README.md) | GGUF, Safetensors | 0.98–7.50 GiB | 2373 | 71 |
| [huihui-ai/Huihui-Qwen3-0.6B-abliterated-v2](https://huggingface.co/huihui-ai/Huihui-Qwen3-0.6B-abliterated-v2) | 0.60B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3-0.6B-abliterated-v2/blob/0b07fe64bac9f656135b4f79d9cc6a19ef9d98f9/README.md) | GGUF, Safetensors | 0.19–1.12 GiB | 915 | 15 |
| [huihui-ai/DeepSeek-R1-Distill-Qwen-7B-abliterated-v2](https://huggingface.co/huihui-ai/DeepSeek-R1-Distill-Qwen-7B-abliterated-v2) | 7.62B | [publisher-claimed](https://huggingface.co/huihui-ai/DeepSeek-R1-Distill-Qwen-7B-abliterated-v2/blob/03f2ebe6efc082cd416af9bce842c8b65f7484a2/README.md) | GGUF, MLX, Safetensors | 1.77–14.19 GiB | 873 | 58 |
| [huihui-ai/Qwen2.5-7B-Instruct-abliterated-v2](https://huggingface.co/huihui-ai/Qwen2.5-7B-Instruct-abliterated-v2) | 7.62B | [publisher-claimed](https://huggingface.co/huihui-ai/Qwen2.5-7B-Instruct-abliterated-v2/blob/447ff10df7c9b7031f28eec54b9042a362d09696/README.md) | GGUF, Safetensors | 1.77–14.19 GiB | 6833 | 86 |
| [mlabonne/Meta-Llama-3.1-8B-Instruct-abliterated](https://huggingface.co/mlabonne/Meta-Llama-3.1-8B-Instruct-abliterated) | 8.03B | [publisher-claimed](https://huggingface.co/mlabonne/Meta-Llama-3.1-8B-Instruct-abliterated/blob/368c8ed94ce4c986e7b9ca5c159651ef753908ce/README.md) | AWQ, GGUF, MLX, Safetensors | 1.88–29.92 GiB | 6667 | 230 |
| [failspy/Phi-3-mini-128k-instruct-abliterated-v3](https://huggingface.co/failspy/Phi-3-mini-128k-instruct-abliterated-v3) | 3.82B | [publisher-claimed](https://huggingface.co/failspy/Phi-3-mini-128k-instruct-abliterated-v3/blob/4d7bf11e0b03ac88c33d5f45130e8428bc1a93e9/README.md) | GGUF, Safetensors | 1.32–7.12 GiB | 96 | 16 |

## Hardware

The [recommendation engine](src/engine/index.ts) estimates supported llama.cpp GGUF decoder configurations using actual weight sizes, architecture-specific KV cache and explicit reserves. CPU, dedicated GPU, unified memory and confirmed CUDA layer splitting are supported conservatively. No physical speed measurements or Optimal recommendations are claimed. See [memory methodology](docs/hardware/memory-methodology.md) and [sourced hardware](data/hardware/components.json).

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

Code is MIT licensed. Model weights and third-party metadata remain subject to their respective licenses and access terms. Check the source license before use.
