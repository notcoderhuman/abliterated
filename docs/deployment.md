# Deployment

Production: [Abliterated Forge](https://abliterated-forge.vercel.app/).

The Vercel project `abliterated-forge` uses the `notcoderhuman/abliterated` GitHub repository, production branch `main`, root directory `.`, and Node.js 24. Git pushes to `main` deploy automatically. No application secrets or paid AI APIs are required.

The committed `vercel.json` selects Next.js and explicitly sets `outputDirectory` to `null`. This resets a persisted dashboard override: setting it to `out` prevents the Next.js adapter from finding its build manifests. Next.js detects `output: 'export'` and publishes the static export itself.

## Production validation

Commit `bf1b29f77a419640a17f4de2286da42265e477e0` reached Ready on 2026-12-23. All six browser tests passed against the public domain, covering search, comparison, pinned downloads, local hardware estimates, mobile behavior, themes, reduced motion, error feedback and automated WCAG A/AA checks. Hardware analysis sent no POST requests.

The route audit checks every locally exported page, expects 404 for the exported error page and an unknown route, and compares the deployed SVG and full variant inventory with the repository. The deployment contains 166 content routes and a 404 page, with 770 configurations. Publisher claims remain distinct from independent verification.

To repeat after a local production build:

```powershell
python -m scripts.check_deployment
$env:FORGE_BASE_URL='https://abliterated-forge.vercel.app'
npm run test:web
Remove-Item Env:FORGE_BASE_URL
```

Without `FORGE_BASE_URL`, browser tests start the local static server. These checks read public content and do not download model weights.

## Maintenance

Keep catalogue refresh pull requests as drafts until source changes are reviewed and all validation jobs pass. Automation does not approve new evidence or merge changes. Phase 6 operational validation is tracked in `IMPLEMENTATION_PLAN.md`.
