# Abliterated Forge

Offline catalogue, CLI and typed hardware compatibility library for Node 24. This private package is intended for local tarball installation. No registry release is required.

From a project checkout run `npm ci`, `npm run build`, `npm run build:sdk`, then `npm pack ./packages/forge`. Install the resulting tarball locally or globally. Run `abliterated-forge update --source out/api/v1` to import the local catalogue and `abliterated-forge search qwen --json` to query it. Use `--help` for hardware and offline options.

See the [developer guide](https://github.com/notcoderhuman/abliterated/blob/main/docs/developers.md) for the API, engine exports, evidence limitations, tests and contribution workflow.

Project code is MIT licensed. Model licenses and access requirements apply separately.
