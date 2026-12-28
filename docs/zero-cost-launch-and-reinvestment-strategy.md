# Zero-Cost Launch and Reinvestment Strategy

## Purpose

Nightmare Factory should reach its first publishing milestone without requiring paid subscriptions, paid APIs, cloud-GPU credits, or recurring infrastructure expenses. Once the channels generate revenue, a portion of approved earnings can be reinvested in better hardware and production capacity.

This is a staged strategy, not a promise that unlimited third-party cloud compute exists for free.

## Phase 1 — Zero-euro launch

- Prefer free and open-source software that can be run without a paid API.
- Keep GitHub as the orchestration, source-control, testing, and workflow layer.
- Use genuinely free compute only within its published terms and limits.
- Do not make the core production pipeline depend on expiring welcome credits, daily promotional credits, trial periods, or a payment method that may later be charged.
- Keep rendering jobs resumable and modular; separate story generation, shot planning, voice/audio, rendering, assembly, quality checks, and publishing.
- Benchmark real MP4 output, render time, visual quality, and actual available quotas before adopting a renderer.
- Never describe a quota-limited service as unlimited or guaranteed.
- Do not purchase, subscribe, enable paid usage, or incur recurring costs without the user's explicit approval.

## Phase 2 — Reinvest after revenue

Only after the channels produce revenue, propose a reinvestment budget for the user's approval. Priorities:

1. Keep a reserve; do not spend all revenue.
2. Consider a capable local desktop/workstation with a suitable GPU.
3. Move repeatable Blender/3D rendering and open-source model inference to hardware under the user's control.
4. Improve storage, backup, and workflow reliability.
5. Increase production throughput only after measuring the quality and cost per finished video.

No hardware purchase, paid hosting, paid API, or subscription is authorized by this document. Every expense still requires explicit approval.

## Phase 3 — Scale carefully

- Expand rendering capacity only when the current pipeline is stable and measurable.
- Keep the four language groups and their independent story requirements intact.
- Preserve automated publishing as the long-term product goal, with user-controlled pause and settings.
- Track render minutes, failures, retries, storage, output quality, and cost per published video.
- Prefer portable, open formats and replaceable components to avoid vendor lock-in.

## Acceptance rules for compute providers

A provider is not considered a permanent zero-cost production solution unless its current terms support the intended use and it has no expiring trial/welcome-credit dependency or recurring charge. Record its quotas, session limits, automation restrictions, commercial-use terms, and availability. If any of these are unclear, classify it as experimental only.

## Non-negotiable safeguards

- The `main` branch must not be modified or merged without explicit user consent.
- Work on isolated experiment branches.
- Do not add secrets, tokens, API keys, or personal credentials to source files.
- Do not enable billing, automatic top-ups, or paid fallbacks.
- Do not claim a render or publishing workflow succeeded until the resulting artifact and relevant logs have been checked.
