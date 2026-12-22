# Deployment

## Prepared configuration

Import the existing `notcoderhuman/abliterated` GitHub repository into the owner's Vercel account. Use project name `abliterated-forge`, root directory `.`, production branch `main`, Node.js 24, and the committed `vercel.json`. The project uses Next.js with `output: 'export'`; `npm run build` prepares catalogue assets and emits `out/`. No application secrets or paid AI APIs are required.

Use the Git integration so reviewed changes on `main` produce deployments. Keep catalogue refresh pull requests as drafts until source changes are reviewed and all validation jobs pass. Do not replace the canonical dataset with browser-generated outputs.

## Live validation after account access

Record the assigned production URL and deployment commit, then verify:

1. Home, model details, nested categories, quantizations and methodology return successful responses, while unknown routes return 404.
2. The original SVG and lazy `/data/` inventories load on the production domain.
3. Search, comparison, mobile layout, theme persistence and local hardware estimates behave as in the production-export tests.
4. Revision-pinned download links remain external Hugging Face links, and no hardware values are submitted to a backend.
5. The Vercel project points to the intended GitHub repository and `main` branch. Update README and project links only after the production URL is verified.

## Current access blocker

The production export and local tests pass, but deployment has not been attempted with an authenticated account. This chat's local browser reports access unavailable; no Vercel CLI login or deployment token was found in the standard CLI locations/environment. Connect Vercel or enable the owner's signed-in browser to complete Phase 5. Never commit credentials or paste tokens into project files.

Phase 6 operational validation remains pending after deployment. A weekly refresh workflow and contributor process already exist, but a successful scheduled production refresh and draft-PR creation have not yet been observed. GitHub's repository setting must permit Actions to create pull requests for the existing workflow to finish its proposal step.
