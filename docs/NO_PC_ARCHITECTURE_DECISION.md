# No-PC production architecture decision — December 28, 2026

## Decision summary

The project must remain operable from an iPhone, must not require a local computer, and must not incur charges or subscriptions without explicit approval.

**Current finding: there is no verified, reliable path to fully autonomous, cinematic AI video generation at the requested daily volume under all three constraints (iPhone-only, €0/month, no per-video manual work).** Do not disguise a manual browser generator or a time-limited notebook as an autonomous backend.

The production target remains:
- Four independent language pipelines: it, en, de, hi.
- Per language/day: one original 4–5 minute YouTube story plus two separate Shorts.
- Reuse the two Shorts on TikTok and Instagram Reels.
- 12 social profiles and 28 daily platform posts across all languages.
- Autonomous creation and publishing after the user explicitly configures and authorizes the accounts.

## Evidence and constraints

### GitHub Actions

The current standard `ubuntu-latest` hosted runner provides 4 CPUs and 16 GB RAM. Standard GitHub-hosted runners do not provide a GPU. GPU-powered larger runners are a separate option associated with GitHub Team or Enterprise Cloud and are not an approved zero-cost assumption.

Conclusion: GitHub Actions remains suitable for story planning, validation, lightweight image/video composition, FFmpeg assembly, tests and orchestration. It is not a suitable host for large diffusion video models such as LTX-2.5 or Wan 2.2.

Reference: https://docs.github.com/en/actions/reference/runners/github-hosted-runners

### Free GPU notebooks

- Google Colab says free GPU access is restricted, hardware and usage limits fluctuate, and free runtimes may run for at most 12 hours. It is interactive compute, not a guaranteed always-on service.
- Kaggle documents free GPU availability, queues at busy times, and a weekly GPU quota (documented as 30 hours in its GPU guidance). That is useful for bounded experiments, not 24/7 production.

Conclusion: Colab/Kaggle can be optional manual benchmark environments, but cannot be the production scheduler or guaranteed rendering backend.

References:
- https://research.google.com/colaboratory/faq.html
- https://www.kaggle.com/docs/notebooks
- https://www.kaggle.com/page/GPU-tips-and-tricks

### Browser video generators

Google Flow currently advertises 50 daily credits for non-subscribers, but its help page says access can be unavailable during peak hours without a subscription. Its eligibility requirements include age 18+. It is therefore not a usable assumed dependency for this user or an unattended backend.
Dreamina currently advertises 120 daily free credits on its German help/FAQ page, but the credits are shared across image/video workflows and the number of clips depends on model, duration, resolution and retries. This is a user-facing web allowance, not evidence of an official unattended API or a stable production entitlement.

Conclusion: these services may be used for optional manual visual experiments only after checking account eligibility and the actual credit cost. Do not automate browser scraping, bypass age restrictions, rely on free credits for scheduled production, or store account passwords in GitHub.

References:
- https://support.google.com/flow/answer/16353333
- https://support.google.com/flow/answer/16526234
- https://dreamina.capcut.com/de-de/ai-video/free-image-to-video-generator-credits-faq

## Recommended architecture for this constraint set

Use a modular production pipeline with an explicit visual-backend boundary:

1. **Story planner (CPU / GitHub Actions):** generate 12 distinct daily story packages (3 per language), with shot lists, timing, dialogue, visual prompts and continuity IDs. A long story must be independent of that language's two Shorts.
2. **Asset planner:** create character, creature, location and prop reference manifests. Cache and reuse approved assets so recurring characters remain consistent.
3. **Visual backend interface:** define a provider-neutral job contract (prompt, reference assets, duration, aspect ratio, resolution, seed, status, output URI, license metadata). Do not bind the core story engine to one provider.
4. **Backend availability gate:** permit a backend in production only if it has documented programmatic access, explicit commercial-use rights for the intended publishing, predictable free quota, and an authorized way to run without interactive logins. At present, no candidate has passed all gates.
5. **Narration/audio (CPU):** generate narration, ambience and SFX as separate assets; validate pronunciation, duration and loudness. Keep narration/audio independent from the visual provider.
6. **Assembly (CPU):** FFmpeg performs clip ordering, transitions, sound mix, captions and final encoding. HyperFrames is optional for titles/captions/overlays only, not the primary visual generator.
7. **Quality gate:** validate duration, aspect ratio, audio presence, subtitle timing, black/frozen frames, scene diversity and duplicate story fingerprints before release.
8. **Publishing:** separate publisher adapters for YouTube, TikTok and Instagram; use official APIs and explicit user-authorized credentials. No publishing is enabled until account connections, scopes, quotas and platform rules are verified.

## Immediate implementation sequence

1. Preserve `main`; work only on isolated development branches.
2. Do not add a GPU model to the GitHub Actions workflow.
3. Build and test the provider-neutral visual job contract and a mock backend first.
4. Add a manifest-driven long-form pipeline capable of assembling 4–5 minutes from multiple shots, without pretending that placeholder motion is cinematic footage.
5. Add automated quality checks and diverse-story checks.
6. Benchmark any free GPU/browser candidate as a separate, opt-in experiment. Record real free quota, manual steps, age/region eligibility, API availability, license and render time.
7. Only promote a real visual backend after a 6–10 second shot passes visual review. Do not repeat identical samples or render another four-minute prototype before this gate passes.

## Explicit non-goals / safety rails

- No paid APIs, cloud GPUs, subscriptions, credits purchase, larger runners or automatic renewals.
- No silent account creation, credential collection, browser automation against consumer generator websites, or bypassing eligibility/age restrictions.
- No merge to `main`, no social publishing, and no change to production behavior without explicit approval.
- Never claim the 28-post/day target is achievable until throughput, quota, quality and platform permissions are measured end-to-end.

## Current status

**Architecture decision documented; no new renderer integrated and no production behavior changed.** The next engineering task is the provider-neutral job contract plus mock-backend tests, followed by a true multi-shot assembly/quality gate. A real cinematic generator remains blocked by the lack of a reliable, authorized, zero-cost GPU backend.
