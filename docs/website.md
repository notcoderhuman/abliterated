# Website development

The website is a Next.js static export. JSON in `data/` remains authoritative. `scripts/prepare-web.mjs` copies the original logo, builds small model summaries, and generates lazily requested configuration inventories. No model weights are served. Build with Node.js 24 and `npm ci && npm run build`; the result is in `out/`.

## Product behavior

- The home page and hardware finder run the shared pure TypeScript recommendation engine in the browser. Hardware is stored only when the user selects **Save on this device**. No hardware is sent to an API.
- Search includes canonical name, publisher, family, architecture, parameters, tasks, formats and precision. Shareable URLs retain catalogue filters but exclude hardware. Model comparisons support up to four checkpoints.
- Detail pages show pinned evidence, base-model provenance, actual configurations, complete weight shard links and source licenses. Weight size is distinct from runtime RAM or VRAM.
- Empty categories and unavailable trending scores stay explicit. All current entries are publisher-claimed; none is independently verified. Unsupported runtime and model configurations are not given fabricated estimates.
- The original SVG is copied byte-for-byte. Copper colors, responsive navigation, light/dark themes, reduced-motion-aware counters and restrained transitions support the branding. Radix Dialog is the only additional UI primitive dependency.

## Validation

`npm run test:engine` checks memory boundaries, GQA cache, MoE residency, unified memory, individual GPUs, backend restrictions and real-variant ranking. `npm run test:web` runs against the production export and checks filters, comparison keyboard dismissal, theme persistence, local estimates, unsupported runtimes, inventory loading, pinned links, saved setup, error feedback and mobile overflow. Automated axe WCAG A/AA checks cover the home page in light/dark and mobile configurations. These checks do not replace manual assistive-technology testing or cross-browser certification.

`npm run build` includes TypeScript validation and generates all model, taxonomy and informational routes. Run the build before browser tests. CI installs Chromium and runs the same production-export tests.

## Known limits

The initial engine estimates decoder-only GGUF workloads in llama.cpp, with one sequence and F16 KV cache. Multimodal, diffusion, audio, MLX, AWQ, EXL2 and other paths remain visible in the inventory but do not receive unsupported memory or speed claims. Physical inference measurements are absent. Coverage is an initial curated subset of the discovered candidate queue; discovery is not approval.

Fonts currently load from Google Fonts with system fallbacks and `display=swap`. Application scripts and catalogue assets are local; no analytics are installed. The first version targets current Chromium and requires JavaScript for filtering and hardware analysis. Static model metadata remains present in exported HTML.
