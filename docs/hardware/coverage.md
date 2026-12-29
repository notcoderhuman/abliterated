# Hardware coverage and methodology

See the [current hardware matrix](matrix.md). The original reference database contained **167 records** (from 30), built by `python -m scripts.hardware`:

- **NVIDIA**: GTX 10 and 16 series, RTX 20/30/40/50 desktop, RTX 20/30/40/50 laptop variants, RTX A-series, Ada and Blackwell workstation GPUs, T4, L4, A10, L40S, A100, H100, H200, B200, DGX Spark (GB10) and Jetson Orin.
- **AMD**: Radeon RX 5000/6000/7000/9000, Radeon PRO W7800/W7900, Instinct MI250X/MI300X/MI325X/MI355X, Ryzen AI Max+ 395 unified memory, Ryzen AI 9 HX 370, desktop Ryzen, Threadripper PRO and EPYC.
- **Intel**: Arc A380/A750/A770/B570/B580, Gaudi 3, Core i5/i7, Core Ultra 7 155H and 258V (on-package memory), Core Ultra 9 285K and Xeon.
- **Apple**: M1, M2, M3, M4 and M5 families, including Pro, Max and Ultra, as separate unified-memory configurations (8 GB to 512 GB).
- **Qualcomm and mobile**: Snapdragon X Elite and Snapdragon 8 Elite. Raspberry Pi 5.
- **Cloud**: AWS g4dn, g5, g6 and p5, and Google Cloud g2 and a2 instances, with per-accelerator memory and instance RAM.

## Source checking

Every generated record cites one official manufacturer or cloud-provider page and a `checked_at` date. The builder fetches that page and records in `source_check` whether each capacity and bandwidth value appears in its text ([report](../../data/hardware/source-checks.json)):

- Bandwidth that is not found on the cited page is set to **unknown**; no throughput figure is kept on memory alone.
- Capacity that is not machine-confirmed (client-rendered pages or blocked automation, e.g. Intel ARK) is retained but flagged `manual_review_required` and noted on the record. 30 records currently carry this flag.
- Records from earlier phases were hand-reviewed and are preserved.

## Variant rules

- Desktop and laptop GPUs that share a name are separate records. Laptop GPUs have OEM-configurable power limits and memory clocks, so they carry **no** bandwidth or performance figure.
- Unified-memory devices never have dedicated VRAM; RAM and VRAM are never added.
- Boards sold with multiple capacities (RTX 3080 Laptop, RX 9060 XT) note the alternative; GDDR5/GDDR6 variants without a single bandwidth keep it unknown.
- Cloud instances keep separate accelerator pools (`gpu_count`). They are never merged into one device.
- NPUs are documented only where a runtime supports them (OpenVINO on Intel NPU, ONNX Runtime QNN on Qualcomm). They are not assumed for GGUF runtimes.

Backend support depends on the installed runtime build, drivers and operating system. It is evaluated by the runtime matrix, not inferred from a component record. There are still no physical performance measurements: inference speed, latency, quality deltas and thermals remain unknown.

## Known gaps

Hardware announced after the last source check, Apple configurations whose exact capacity is not stated on a newsroom page, phone RAM (not published by Apple for iPhones), and Intel specification pages that block automation need manual source review. Users can always enter any hardware manually; an absent record never imposes a model-size cutoff.

Bandwidth is explicitly GB/s (decimal gigabytes per second), with manufacturer qualifiers (`up-to`, `more-than`, `approximately`) retained. It is not converted into tokens-per-second estimates.

## December 26 update

The [AWS G5 table](https://aws.amazon.com/ec2/instance-types/g5/) lists one A10G
with 24 GB for g5.2xlarge, g5.4xlarge, g5.8xlarge and g5.16xlarge. Host RAM is
32, 64, 128 and 256 GiB respectively. The automated checker flags the RAM values
because the unit appears in a column heading. These are nominal provider
capacities. Enter usable memory when it differs.

[KoboldCpp](https://github.com/LostRuins/koboldcpp) documents CPU execution
of GGUF language models. Only the Windows and Linux x86-64 CPU path is recorded.
Its memory overhead remains uncalibrated, so fit remains Unknown. The matrix
now lists 12 runtimes, eight with estimators.
