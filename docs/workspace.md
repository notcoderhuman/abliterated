# Forge workspace design review

## Research and decisions

- [Superdesign](https://github.com/superdesigndev/superdesign-skill), [Better Design](https://github.com/marvkr/better-design) and [Design Taste](https://github.com/madebymustafa/design-taste) informed the reference review, token hierarchy, type scale and restrained surface treatment. Reviewed installation and skill sources as guidance. No external agents, account connections, installers or MCP servers were required.
- [GHUF](https://design.ghuf.app/) led to [Radix](https://radix-ui.com/) and [Motion Primitives](https://motion-primitives.com/). Retain existing Radix dialog and collapsible primitives for focus and disclosure. Use short opacity and transform transitions without a second animation abstraction.
- Adapted the [ObsidianUI Discover Button](https://www.obsidianui.dev/docs/discover-button) fill interaction to the existing shiny hero link and local arrow. See [MIT notice](ObsidianUI-LICENSE.txt). Native link, static rendering, keyboard focus, reduced motion, no extra package. The pipeline uses real links and CSS with a visibility observer. It remains a complete diagram without JS.
- [Canvas UI](https://github.com/DavidHDev/canvas-ui) and [Paper Shaders](https://github.com/paper-design/shaders) would require a rendering surface and extra mobile work for semantic links. [UI Layouts](https://github.com/ui-layouts/uilayouts) and [Hyperiux](https://github.com/Hyperiux-Immersion-Labs/hyperiux-components) overlap existing components. [Cursify](https://github.com/ui-layouts/cursify) adds no touch benefit. [Trickle](https://github.com/akaieuan/trickle-UI-kit) text effects would duplicate the existing shiny label.
- Geist Sans/Mono would change both faces. Inter/JetBrains Mono offers clear code glyphs but wider identifiers compete with narrow file columns. Manrope/IBM Plex Mono keeps the technical face but changes heading metrics. Retain local DM Sans and IBM Plex Mono for continuity, compact identifiers and zero new font downloads. Christmas Matcha remains limited to eyebrows. This was a qualitative comparison.
- Preserve both theme palettes. Use consistent rules, narrow radii and tabular numbers on data surfaces. Keep the existing 22px hero frame. Mobile catalogue rows expose the same fields as desktop. Hardware and comparison drafts live only in tab memory. Backend confirmation resets when the form remounts.

## Static navigation

A shared root layout retains the sidebar and theme control. Next Link requests routes on activation. Automatic prefetch in the static build requested flat segment paths that returned 404 while the files were nested. Disable speculative requests to avoid repeated misses. Test history traversal and DOM continuity against the exported site. The UI milestone contains no catalogue or estimator changes.

## Measurement notes

Three local 390px Chromium runs per build, reduced motion, same scripted Codestral search and basic CPU analysis. Median elapsed times were 126 ms and 429 ms before, 41 ms and 178 ms after. The catalogue heap was 11 MiB in both samples. Post-analysis heap medians were 33 and 25 MiB. The on-demand inventory remained 639,937 compressed bytes and 12,246,546 decoded bytes. The last measured UI build took 19.48 seconds for 579 HTML files. Machine load varied, so these figures are descriptive only.

On production, two desktop samples and one 390px sample gave median overview-to-catalogue intervals of 304 ms before and 103 ms after. Chromium reported 347,981 vs 350,986 transferred script bytes for overview, three WOFF resources and no additional JS transfer on the new catalogue transition. Median sampled overview LCP was 420 vs 584 ms with high network variability. CLS stayed below 0.002. Mean frame intervals were about 16.7 ms across 30 visible frames. Browser main-thread task duration varied substantially during the short frame samples. No sustained idle CPU or real device battery conclusion is supported.

The static browser audit covered 17 route examples across 320, 360, 390, 428, 768, 1024, 1280, 1366, 1440, 1920 and 2560 CSS pixels. Before/after captures include both themes at 390, 768, 1024 and 1440. Automated accessibility tests supplement keyboard and screenshot checks. No formal WCAG certification or physical screen-reader test was performed.

## Phase 3E measurements

Six local 390px Chromium samples across two runs gave median search time 70 ms and CPU analysis time 277.5 ms, up from 41 ms and 178 ms in the earlier session. Heap medians were 12 MiB and 30.5 MiB respectively. The inventory transferred 641,505 compressed bytes and decoded to 12,257,597 bytes. The timing difference reproduced across both batches. These measurements do not isolate the contribution of machine load, data growth or engine changes. No catalogue index was fetched before analysis. All 17 route examples passed the page overflow check at the eleven widths above.
