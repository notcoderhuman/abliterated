# Hardware coverage

The reference database now contains 30 sourced components, expanded from 17.
It includes desktop and laptop NVIDIA GPUs, AMD Radeon and Radeon PRO, Intel Arc,
NVIDIA enterprise accelerators and AMD Instinct, Apple M1 Max and M4 Max unified
memory, Raspberry Pi configurations, Intel and AMD desktop/laptop CPUs, Xeon,
EPYC and Threadripper PRO. This remains a reference set, not a complete inventory.

Exact device variants remain distinct. Installed RAM, storage, CPU architecture, GPU quantities and per-device VRAM can be entered manually, so an absent component does not impose a model-size cutoff. Mobile devices, further CPU families, professional GPUs and other accelerators require continued source collection. A browser does not reliably detect this information.

Backend support depends on the installed runtime build, drivers and operating system. Manufacturer specifications alone do not certify it. There are no physical performance measurements in the initial benchmark database. Inference speed, latency, quality deltas and thermal behavior remain unknown.

CPU selection preserves an already selected dedicated GPU. Exact selected CPU
and GPU identifiers are retained in the saved profile; manual edits clear an
identifier when its specifications no longer match. Changing OS, architecture,
runtime, backend, compute path or GPU configuration invalidates previous backend
and multi-GPU confirmations. Restoring a saved profile requires reconfirmation.
Apple unified devices are recognized by their documented properties, not an
M1-specific name prefix.

Bandwidth is explicitly GB/s (decimal gigabytes per second), with manufacturer
upper-bound qualifiers retained. For example, Apple specifies M1 Max at **up to
400 GB/s** and M4 Max at **up to 546 GB/s**. These are not measured inference
results. The 20 engine tests include simulated 2–192 GiB GPU capacities,
4–16 GiB CPU systems, unified memory, multi-GPU allocation, context boundaries,
unsupported formats/modalities and backend confirmation. These are software
regressions, not physical hardware benchmarks.
