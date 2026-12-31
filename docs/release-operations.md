# Release operations and patch review

The published package remains 0.1.0. The proposed 0.1.1 patch rejects ambiguous GPU selections, manufacturer flags without custom memory and blank CLI values. A named GPU previously could be replaced silently by a different memory budget. Use either a named GPU or a custom memory specification. CPU device selection can still accompany a custom GPU.

## Release checklist

1. Review the diff, notices, package allowlist, API v1 contracts and cross-platform installation checks. Use patch versions for compatible fixes, minor versions for additive features and a new major contract for breaking changes. Align root, lockfile and distributable versions in a reviewed PR. Wait for green main CI and verify the deployed API.
2. In npm package settings configure GitHub Actions trusted publishing for notcoderhuman/abliterated, workflow npm-release.yml, environment npm-production. See https://docs.npmjs.com/trusted-publishers/. No npm token belongs in GitHub. Keep the protected environment restricted to main and required maintainer review.
3. Dispatch npm-release.yml from main with the version and a blank digest. Download candidate, verify SHA256SUMS, inspect tar contents and package metadata, and test a clean install. Record the commit and SHA-256 outside the workflow. Check the registry for version conflicts.
4. Only after explicit authorization set the repository variable APPROVED_NPM_VERSION to the exact version. Dispatch again with the same commit, version and lowercase digest. Review the environment request against the recorded commit and checksum before approving. The isolated publish job checks the rebuilt tarball and uses OIDC with provenance. Clear the variable immediately after the attempt, including failures.
5. Verify npm view, provenance, repository, license and registry tarball checksum. Test a clean registry installation, SDK import and CLI update followed by offline stats. Only then tag the reviewed commit and attach the tarball and checksum to the authorized GitHub release.

A published version cannot be reused. Check registry state before retrying any interrupted publish. For a bad release obtain approval to deprecate the affected version, restore latest to a known good version if available and ship a corrected patch. Dist-tags cannot repair pinned installations.

## Reproducible contributions

Follow the Lenovo LOQ procedure in release-0.1.md. Start with the estimate and template only. Confirm licensing, available disk, exact revision and SHA-256 before any separately authorized download. Close competing GPU workloads and record driver, power mode, context, batch and offload settings. Stop on memory pressure. Submit one redacted receipt with collection commands and units. A successful ledger entry needs at least one observed metric. Leave unmeasured values null. Failed loads need the diagnostic and no throughput. Keep estimates out of the ledger.

Good first contributions include adding an offline CLI example with an invalid cache path, testing the PowerShell receipt instructions on Windows 11, or documenting a pinned runtime workspace allocation with an upstream source and reproducible fixture. Do not infer full compatibility from a single successful load.
