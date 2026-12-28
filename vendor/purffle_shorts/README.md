# Vendored PurffleShorts source

This directory contains an isolated snapshot of the upstream PurffleShorts Python package.

- Upstream: https://github.com/Chamanrajragu/purffle-shorts
- Upstream commit: `a9a82460ab2f2612f94b15cc9e3badc44b2233e8`
- Upstream version at snapshot: `3.1.0`
- License: MIT; see [LICENSE](LICENSE).

The source is kept under `vendor/` and is not yet a runtime dependency of Nightmare Factory. This prevents upstream dependencies, publishing integrations, credentials, or behavior from changing the existing pipeline before compatibility and security review.

## Current scope

The Python package source and its basic web Studio HTML/CSS/JS/SVG assets are included. Binary web fonts and icon assets are intentionally not copied in this first snapshot. The upstream project’s dependency list has not been merged into the root `requirements.txt`.

## Integration rules

1. Preserve the MIT license and copyright notice when adapting or redistributing upstream code.
2. Keep credentials outside the repository and never expose publishing tokens to browser JavaScript.
3. Do not enable public posting during tests.
4. Do not use the upstream translation helper as a substitute for generating separate original stories in each Nightmare Factory language.
5. Keep long-form 4–5 minute videos and the Blender 3D horror renderer as Nightmare Factory responsibilities unless later tests justify a different design.
6. Review dependency/security changes before adding any upstream dependencies to the production environment.
