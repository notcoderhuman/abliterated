![Abliterated Forge](assets/abliterated-forge.svg)

# Abliterated Forge

**Discover. Compare. Run.**

An evidence-led catalogue of locally downloadable, weight-abliterated AI checkpoints and their published conversions.

**Creator and maintainer: Ayush Vij ([@notcoderhuman](https://github.com/notcoderhuman)).**

> [Explore Abliterated Forge](https://abliterated-forge.vercel.app/) — an initial research catalogue with conservative, browser-local hardware estimates. Publisher claims are not independent verification.

**30,129 candidates discovered · 26 reviewed checkpoints · 1547 available weight configurations · 5/13 categories populated**

Independent verification: **0**. Publisher-claimed: **26**. Statistics snapshot: `2026-12-24T08:49:14.214580Z`.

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
| [failspy/Llama-3-70B-Instruct-abliterated-v3](https://huggingface.co/failspy/Llama-3-70B-Instruct-abliterated-v3) | 70.55B | [publisher-claimed](https://huggingface.co/failspy/Llama-3-70B-Instruct-abliterated-v3/blob/318565b9987eca8bdb803d529959b522c5e53e6c/README.md) | EXL2, GGUF, Safetensors | 24.56–131.42 GiB | 49 | 24 |
| [failspy/Llama-3-8B-Instruct-abliterated](https://huggingface.co/failspy/Llama-3-8B-Instruct-abliterated) | 8.03B | [publisher-claimed](https://huggingface.co/failspy/Llama-3-8B-Instruct-abliterated/blob/dd67dd055661e4cbcedb0ed2431693d9cc3be6e0/README.md) | GGUF, Safetensors | 1.88–14.97 GiB | 606 | 14 |
| [failspy/Meta-Llama-3-70B-Instruct-abliterated-v3.5](https://huggingface.co/failspy/Meta-Llama-3-70B-Instruct-abliterated-v3.5) | 70.55B | [publisher-claimed](https://huggingface.co/failspy/Meta-Llama-3-70B-Instruct-abliterated-v3.5/blob/fc951b03d92972ab52ad9392e620eba6173526b9/README.md) | GGUF, Safetensors | 14.29–131.43 GiB | 9237 | 57 |
| [failspy/Meta-Llama-3-8B-Instruct-abliterated-v3](https://huggingface.co/failspy/Meta-Llama-3-8B-Instruct-abliterated-v3) | 8.03B | [publisher-claimed](https://huggingface.co/failspy/Meta-Llama-3-8B-Instruct-abliterated-v3/blob/85a25be002841fe738a5267b6806473f36f86715/README.md) | AWQ, GGUF, Safetensors | 1.88–14.97 GiB | 78512 | 73 |
| [failspy/Phi-3-medium-4k-instruct-abliterated-v3](https://huggingface.co/failspy/Phi-3-medium-4k-instruct-abliterated-v3) | 13.96B | [publisher-claimed](https://huggingface.co/failspy/Phi-3-medium-4k-instruct-abliterated-v3/blob/959b09eacf6cae85a8eb21b25e998addc89a367b/README.md) | GGUF, Safetensors | 2.75–26.00 GiB | 135 | 24 |
| [failspy/Phi-3-mini-128k-instruct-abliterated-v3](https://huggingface.co/failspy/Phi-3-mini-128k-instruct-abliterated-v3) | 3.82B | [publisher-claimed](https://huggingface.co/failspy/Phi-3-mini-128k-instruct-abliterated-v3/blob/4d7bf11e0b03ac88c33d5f45130e8428bc1a93e9/README.md) | GGUF, Safetensors | 1.32–7.12 GiB | 96 | 16 |
| [failspy/Phi-3-vision-128k-instruct-abliterated-alpha](https://huggingface.co/failspy/Phi-3-vision-128k-instruct-abliterated-alpha) | Unknown | [publisher-claimed](https://huggingface.co/failspy/Phi-3-vision-128k-instruct-abliterated-alpha/blob/ee58e06837d840a5e50ed2d007941c2aff283dde/README.md) | PyTorch | 7.72–7.72 GiB | 133 | 17 |
| [failspy/Smaug-Llama-3-70B-Instruct-abliterated-v3](https://huggingface.co/failspy/Smaug-Llama-3-70B-Instruct-abliterated-v3) | 70.55B | [publisher-claimed](https://huggingface.co/failspy/Smaug-Llama-3-70B-Instruct-abliterated-v3/blob/6769510451a893c9dc661d14c9d2c1a7711f02a0/README.md) | GGUF, Safetensors | 14.29–131.42 GiB | 9016 | 16 |
| [failspy/llama-3-70B-Instruct-abliterated](https://huggingface.co/failspy/llama-3-70B-Instruct-abliterated) | 70.55B | [publisher-claimed](https://huggingface.co/failspy/llama-3-70B-Instruct-abliterated/blob/53ae9dafe8b3d163e05d75387575f8e9f43253d0/README.md) | GGUF, Safetensors | 14.29–131.43 GiB | 9111 | 156 |
| [huihui-ai/DeepSeek-R1-Distill-Llama-8B-abliterated](https://huggingface.co/huihui-ai/DeepSeek-R1-Distill-Llama-8B-abliterated) | 8.03B | [publisher-claimed](https://huggingface.co/huihui-ai/DeepSeek-R1-Distill-Llama-8B-abliterated/blob/ae88f14c24fc6d4f84681c95d63fdc598c3834f4/README.md) | GGUF, MLX, Safetensors | 2.34–14.96 GiB | 681 | 83 |
| [huihui-ai/DeepSeek-R1-Distill-Qwen-14B-abliterated-v2](https://huggingface.co/huihui-ai/DeepSeek-R1-Distill-Qwen-14B-abliterated-v2) | 14.77B | [publisher-claimed](https://huggingface.co/huihui-ai/DeepSeek-R1-Distill-Qwen-14B-abliterated-v2/blob/2c014dc0dad6b58900ada8c9a436c8a9fd4a3206/README.md) | GGUF, MLX, Safetensors | 3.36–27.52 GiB | 1079 | 180 |
| [huihui-ai/DeepSeek-R1-Distill-Qwen-7B-abliterated-v2](https://huggingface.co/huihui-ai/DeepSeek-R1-Distill-Qwen-7B-abliterated-v2) | 7.62B | [publisher-claimed](https://huggingface.co/huihui-ai/DeepSeek-R1-Distill-Qwen-7B-abliterated-v2/blob/03f2ebe6efc082cd416af9bce842c8b65f7484a2/README.md) | GGUF, MLX, Safetensors | 1.77–14.19 GiB | 873 | 58 |
| [huihui-ai/Huihui-Qwen3-0.6B-abliterated-v2](https://huggingface.co/huihui-ai/Huihui-Qwen3-0.6B-abliterated-v2) | 0.60B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3-0.6B-abliterated-v2/blob/0b07fe64bac9f656135b4f79d9cc6a19ef9d98f9/README.md) | GGUF, Safetensors | 0.19–1.12 GiB | 915 | 15 |
| [huihui-ai/Huihui-Qwen3-30B-A3B-Instruct-2507-abliterated](https://huggingface.co/huihui-ai/Huihui-Qwen3-30B-A3B-Instruct-2507-abliterated) | 30.53B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3-30B-A3B-Instruct-2507-abliterated/blob/e2f73ec7e99ee316beb8069ca90e4c3cbef8aa0f/README.md) | GGUF, MLX, Safetensors | 5.98–56.87 GiB | 2558 | 42 |
| [huihui-ai/Huihui-Qwen3-4B-abliterated-v2](https://huggingface.co/huihui-ai/Huihui-Qwen3-4B-abliterated-v2) | 4.02B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3-4B-abliterated-v2/blob/a494c65b10bf8fdc56c0ff11d36987c1d018f162/README.md) | GGUF, Safetensors | 0.98–7.50 GiB | 2373 | 71 |
| [huihui-ai/Huihui-Qwen3-8B-abliterated-v2](https://huggingface.co/huihui-ai/Huihui-Qwen3-8B-abliterated-v2) | 8.19B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3-8B-abliterated-v2/blob/7d89db76029281fd8f3e6698a8e30738608105a9/README.md) | GGUF, Safetensors | 1.97–15.26 GiB | 19420 | 103 |
| [huihui-ai/Huihui-Qwen3-Coder-30B-A3B-Instruct-abliterated](https://huggingface.co/huihui-ai/Huihui-Qwen3-Coder-30B-A3B-Instruct-abliterated) | 30.53B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3-Coder-30B-A3B-Instruct-abliterated/blob/b84c58d52ac44041774fe9542e1943e4d971b5f4/README.md) | GGUF, Safetensors | 5.98–56.87 GiB | 5236 | 112 |
| [huihui-ai/Huihui-Qwen3-VL-2B-Instruct-abliterated](https://huggingface.co/huihui-ai/Huihui-Qwen3-VL-2B-Instruct-abliterated) | 2.13B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3-VL-2B-Instruct-abliterated/blob/96b5bc67c206b3bf4456e3245a8d162ef5d87719/README.md) | GGUF, MLX, Safetensors | 0.48–6.42 GiB | 612 | 24 |
| [huihui-ai/Qwen2.5-7B-Instruct-abliterated-v2](https://huggingface.co/huihui-ai/Qwen2.5-7B-Instruct-abliterated-v2) | 7.62B | [publisher-claimed](https://huggingface.co/huihui-ai/Qwen2.5-7B-Instruct-abliterated-v2/blob/447ff10df7c9b7031f28eec54b9042a362d09696/README.md) | GGUF, Safetensors | 1.77–14.19 GiB | 6833 | 86 |
| [mlabonne/Meta-Llama-3.1-8B-Instruct-abliterated](https://huggingface.co/mlabonne/Meta-Llama-3.1-8B-Instruct-abliterated) | 8.03B | [publisher-claimed](https://huggingface.co/mlabonne/Meta-Llama-3.1-8B-Instruct-abliterated/blob/368c8ed94ce4c986e7b9ca5c159651ef753908ce/README.md) | AWQ, GGUF, MLX, Safetensors | 1.88–29.92 GiB | 6667 | 230 |
| [mlabonne/Qwen3-0.6B-abliterated](https://huggingface.co/mlabonne/Qwen3-0.6B-abliterated) | 0.60B | [publisher-claimed](https://huggingface.co/mlabonne/Qwen3-0.6B-abliterated/blob/41f8d678c35975a24212ba092993ac034e2fccdc/README.md) | GGUF, Safetensors | 0.25–2.22 GiB | 814 | 16 |
| [mlabonne/Qwen3-1.7B-abliterated](https://huggingface.co/mlabonne/Qwen3-1.7B-abliterated) | 1.72B | [publisher-claimed](https://huggingface.co/mlabonne/Qwen3-1.7B-abliterated/blob/62f9c246cf426703a08183aa883a0d8149984bb0/README.md) | GGUF, MLX, Safetensors | 0.65–6.41 GiB | 1650 | 17 |
| [mlabonne/Qwen3-14B-abliterated](https://huggingface.co/mlabonne/Qwen3-14B-abliterated) | 14.77B | [publisher-claimed](https://huggingface.co/mlabonne/Qwen3-14B-abliterated/blob/9d8db58cddb750e732cd2179fa504e8830b733ce/README.md) | GGUF, Safetensors | 3.33–55.02 GiB | 2341 | 66 |
| [mlabonne/Qwen3-4B-abliterated](https://huggingface.co/mlabonne/Qwen3-4B-abliterated) | 4.02B | [publisher-claimed](https://huggingface.co/mlabonne/Qwen3-4B-abliterated/blob/80066929273f62cc8396191b76dce815fbd2352e/README.md) | GGUF, Safetensors | 0.98–14.98 GiB | 1976 | 20 |
| [mlabonne/Qwen3-8B-abliterated](https://huggingface.co/mlabonne/Qwen3-8B-abliterated) | 8.19B | [publisher-claimed](https://huggingface.co/mlabonne/Qwen3-8B-abliterated/blob/30c72fa348f37c72d12ecbb259068ddee98aa9ed/README.md) | GGUF, Safetensors | 1.97–30.51 GiB | 2268 | 36 |

¹ Weight-file size is **not** required RAM or VRAM. Runtime buffers, context-dependent KV cache and encoders require additional memory. Statistics are repository-level observations, not per-file download counts.

Complete revision-pinned files and sizes: [variant database](data/quantizations/variants.json). Detailed evidence and capabilities: [model records](data/models/catalogue.json).

## Categories

- [General AI](docs/categories/general-ai.md) — 16 reviewed checkpoints
- [Coding](docs/categories/coding.md) — 2 reviewed checkpoints
- [Cybersecurity](docs/categories/cybersecurity.md) — 0 reviewed checkpoints
- [Image AI](docs/categories/image-ai.md) — 2 reviewed checkpoints
- [Video AI](docs/categories/video-ai.md) — 0 reviewed checkpoints
- [Audio AI](docs/categories/audio-ai.md) — 0 reviewed checkpoints
- [Reasoning](docs/categories/reasoning.md) — 7 reviewed checkpoints
- [Research](docs/categories/research.md) — 0 reviewed checkpoints
- [Creative AI](docs/categories/creative-ai.md) — 0 reviewed checkpoints
- [Agentic AI](docs/categories/agentic-ai.md) — 1 reviewed checkpoints
- [Mathematics and Science](docs/categories/mathematics-and-science.md) — 0 reviewed checkpoints
- [Data and Business](docs/categories/data-and-business.md) — 0 reviewed checkpoints
- [Other AI tasks](docs/categories/other-ai-tasks.md) — 0 reviewed checkpoints

## Most downloaded

Repository download counts are a popularity signal, not a capability ranking.

| Model | Parameters | Evidence | Formats | Weight size¹ | Downloads (30d) | Likes |
|---|---:|---|---|---:|---:|---:|
| [failspy/Meta-Llama-3-8B-Instruct-abliterated-v3](https://huggingface.co/failspy/Meta-Llama-3-8B-Instruct-abliterated-v3) | 8.03B | [publisher-claimed](https://huggingface.co/failspy/Meta-Llama-3-8B-Instruct-abliterated-v3/blob/85a25be002841fe738a5267b6806473f36f86715/README.md) | AWQ, GGUF, Safetensors | 1.88–14.97 GiB | 78512 | 73 |
| [huihui-ai/Huihui-Qwen3-8B-abliterated-v2](https://huggingface.co/huihui-ai/Huihui-Qwen3-8B-abliterated-v2) | 8.19B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3-8B-abliterated-v2/blob/7d89db76029281fd8f3e6698a8e30738608105a9/README.md) | GGUF, Safetensors | 1.97–15.26 GiB | 19420 | 103 |
| [failspy/Meta-Llama-3-70B-Instruct-abliterated-v3.5](https://huggingface.co/failspy/Meta-Llama-3-70B-Instruct-abliterated-v3.5) | 70.55B | [publisher-claimed](https://huggingface.co/failspy/Meta-Llama-3-70B-Instruct-abliterated-v3.5/blob/fc951b03d92972ab52ad9392e620eba6173526b9/README.md) | GGUF, Safetensors | 14.29–131.43 GiB | 9237 | 57 |
| [failspy/llama-3-70B-Instruct-abliterated](https://huggingface.co/failspy/llama-3-70B-Instruct-abliterated) | 70.55B | [publisher-claimed](https://huggingface.co/failspy/llama-3-70B-Instruct-abliterated/blob/53ae9dafe8b3d163e05d75387575f8e9f43253d0/README.md) | GGUF, Safetensors | 14.29–131.43 GiB | 9111 | 156 |
| [failspy/Smaug-Llama-3-70B-Instruct-abliterated-v3](https://huggingface.co/failspy/Smaug-Llama-3-70B-Instruct-abliterated-v3) | 70.55B | [publisher-claimed](https://huggingface.co/failspy/Smaug-Llama-3-70B-Instruct-abliterated-v3/blob/6769510451a893c9dc661d14c9d2c1a7711f02a0/README.md) | GGUF, Safetensors | 14.29–131.42 GiB | 9016 | 16 |
| [failspy/Codestral-22B-v0.1-abliterated-v3](https://huggingface.co/failspy/Codestral-22B-v0.1-abliterated-v3) | 22.25B | [publisher-claimed](https://huggingface.co/failspy/Codestral-22B-v0.1-abliterated-v3/blob/ce64ab19702acc673d6369f7bb018b2b1407e3c2/README.md) | GGUF, Safetensors | 4.50–41.44 GiB | 8956 | 14 |
| [huihui-ai/Qwen2.5-7B-Instruct-abliterated-v2](https://huggingface.co/huihui-ai/Qwen2.5-7B-Instruct-abliterated-v2) | 7.62B | [publisher-claimed](https://huggingface.co/huihui-ai/Qwen2.5-7B-Instruct-abliterated-v2/blob/447ff10df7c9b7031f28eec54b9042a362d09696/README.md) | GGUF, Safetensors | 1.77–14.19 GiB | 6833 | 86 |
| [mlabonne/Meta-Llama-3.1-8B-Instruct-abliterated](https://huggingface.co/mlabonne/Meta-Llama-3.1-8B-Instruct-abliterated) | 8.03B | [publisher-claimed](https://huggingface.co/mlabonne/Meta-Llama-3.1-8B-Instruct-abliterated/blob/368c8ed94ce4c986e7b9ca5c159651ef753908ce/README.md) | AWQ, GGUF, MLX, Safetensors | 1.88–29.92 GiB | 6667 | 230 |
| [huihui-ai/Huihui-Qwen3-Coder-30B-A3B-Instruct-abliterated](https://huggingface.co/huihui-ai/Huihui-Qwen3-Coder-30B-A3B-Instruct-abliterated) | 30.53B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3-Coder-30B-A3B-Instruct-abliterated/blob/b84c58d52ac44041774fe9542e1943e4d971b5f4/README.md) | GGUF, Safetensors | 5.98–56.87 GiB | 5236 | 112 |
| [huihui-ai/Huihui-Qwen3-30B-A3B-Instruct-2507-abliterated](https://huggingface.co/huihui-ai/Huihui-Qwen3-30B-A3B-Instruct-2507-abliterated) | 30.53B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3-30B-A3B-Instruct-2507-abliterated/blob/e2f73ec7e99ee316beb8069ca90e4c3cbef8aa0f/README.md) | GGUF, MLX, Safetensors | 5.98–56.87 GiB | 2558 | 42 |

## Recently added

Ordered by catalogue review time; source publication dates are preserved separately.

| Model | Parameters | Evidence | Formats | Weight size¹ | Downloads (30d) | Likes |
|---|---:|---|---|---:|---:|---:|
| [huihui-ai/DeepSeek-R1-Distill-Llama-8B-abliterated](https://huggingface.co/huihui-ai/DeepSeek-R1-Distill-Llama-8B-abliterated) | 8.03B | [publisher-claimed](https://huggingface.co/huihui-ai/DeepSeek-R1-Distill-Llama-8B-abliterated/blob/ae88f14c24fc6d4f84681c95d63fdc598c3834f4/README.md) | GGUF, MLX, Safetensors | 2.34–14.96 GiB | 681 | 83 |
| [huihui-ai/DeepSeek-R1-Distill-Qwen-14B-abliterated-v2](https://huggingface.co/huihui-ai/DeepSeek-R1-Distill-Qwen-14B-abliterated-v2) | 14.77B | [publisher-claimed](https://huggingface.co/huihui-ai/DeepSeek-R1-Distill-Qwen-14B-abliterated-v2/blob/2c014dc0dad6b58900ada8c9a436c8a9fd4a3206/README.md) | GGUF, MLX, Safetensors | 3.36–27.52 GiB | 1079 | 180 |
| [huihui-ai/Huihui-Qwen3-Coder-30B-A3B-Instruct-abliterated](https://huggingface.co/huihui-ai/Huihui-Qwen3-Coder-30B-A3B-Instruct-abliterated) | 30.53B | [publisher-claimed](https://huggingface.co/huihui-ai/Huihui-Qwen3-Coder-30B-A3B-Instruct-abliterated/blob/b84c58d52ac44041774fe9542e1943e4d971b5f4/README.md) | GGUF, Safetensors | 5.98–56.87 GiB | 5236 | 112 |
| [mlabonne/Qwen3-14B-abliterated](https://huggingface.co/mlabonne/Qwen3-14B-abliterated) | 14.77B | [publisher-claimed](https://huggingface.co/mlabonne/Qwen3-14B-abliterated/blob/9d8db58cddb750e732cd2179fa504e8830b733ce/README.md) | GGUF, Safetensors | 3.33–55.02 GiB | 2341 | 66 |
| [mlabonne/Qwen3-8B-abliterated](https://huggingface.co/mlabonne/Qwen3-8B-abliterated) | 8.19B | [publisher-claimed](https://huggingface.co/mlabonne/Qwen3-8B-abliterated/blob/30c72fa348f37c72d12ecbb259068ddee98aa9ed/README.md) | GGUF, Safetensors | 1.97–30.51 GiB | 2268 | 36 |
| [mlabonne/Qwen3-4B-abliterated](https://huggingface.co/mlabonne/Qwen3-4B-abliterated) | 4.02B | [publisher-claimed](https://huggingface.co/mlabonne/Qwen3-4B-abliterated/blob/80066929273f62cc8396191b76dce815fbd2352e/README.md) | GGUF, Safetensors | 0.98–14.98 GiB | 1976 | 20 |
| [mlabonne/Qwen3-1.7B-abliterated](https://huggingface.co/mlabonne/Qwen3-1.7B-abliterated) | 1.72B | [publisher-claimed](https://huggingface.co/mlabonne/Qwen3-1.7B-abliterated/blob/62f9c246cf426703a08183aa883a0d8149984bb0/README.md) | GGUF, MLX, Safetensors | 0.65–6.41 GiB | 1650 | 17 |
| [failspy/Smaug-Llama-3-70B-Instruct-abliterated-v3](https://huggingface.co/failspy/Smaug-Llama-3-70B-Instruct-abliterated-v3) | 70.55B | [publisher-claimed](https://huggingface.co/failspy/Smaug-Llama-3-70B-Instruct-abliterated-v3/blob/6769510451a893c9dc661d14c9d2c1a7711f02a0/README.md) | GGUF, Safetensors | 14.29–131.42 GiB | 9016 | 16 |
| [failspy/Phi-3-vision-128k-instruct-abliterated-alpha](https://huggingface.co/failspy/Phi-3-vision-128k-instruct-abliterated-alpha) | Unknown | [publisher-claimed](https://huggingface.co/failspy/Phi-3-vision-128k-instruct-abliterated-alpha/blob/ee58e06837d840a5e50ed2d007941c2aff283dde/README.md) | PyTorch | 7.72–7.72 GiB | 133 | 17 |
| [failspy/Phi-3-medium-4k-instruct-abliterated-v3](https://huggingface.co/failspy/Phi-3-medium-4k-instruct-abliterated-v3) | 13.96B | [publisher-claimed](https://huggingface.co/failspy/Phi-3-medium-4k-instruct-abliterated-v3/blob/959b09eacf6cae85a8eb21b25e998addc89a367b/README.md) | GGUF, Safetensors | 2.75–26.00 GiB | 135 | 24 |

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

Original project code is MIT licensed. Adapted components and fonts retain their [third-party licenses and credits](THIRD_PARTY_NOTICES.md), including [Rare UI](https://rareui.com). Model weights and third-party metadata remain subject to their respective licenses and access terms. Check the source license before use.
