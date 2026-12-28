# Free cloud rendering audit — December 28, 2026

## Executive result

**No free cloud GPU candidate is currently approved as Nightmare Factory's unattended Blender/video-rendering backend.** The project remains iPhone-operated and €0/month. This is an infrastructure constraint, not a creative limit.

## Candidate assessment

| Candidate | What is actually available | Decision |
|---|---|---|
| GitHub Actions standard hosted runner | CPU runner; useful for tests, Python orchestration, FFmpeg and lightweight rendering. No GPU on the standard runner. | Keep for orchestration and CPU tasks; not a diffusion-video host. |
| Google Colab Free | GPU access is restricted and dynamic; hardware, usage limits and session availability vary. Free notebooks can run for at most 12 hours. Colab prioritizes interactive notebook compute; remote-control/web-UI patterns and content-generation workloads can be terminated. | Do not use as a scheduled or unattended production service. At most, consider a user-operated notebook experiment only if the specific workflow complies with current Colab rules. |
| Kaggle Notebooks | Free GPU notebook sessions are available subject to queue and quota. | **Reject for Blender rendering.** Kaggle staff explicitly stated that Blender or similar rendering tools are generally not an appropriate use of Kaggle's no-cost compute; use could be stopped or lead to account action. |
| Free browser video generators | User-facing free credits/allowances may exist, but are not proof of an official unattended API, stable quota, commercial rights or account eligibility. | No automation, scraping, credential storage or production dependency without all gates verified. |
| Paid GPU cloud / larger hosted runners | Technically viable but require payment or a paid entitlement. | Not permitted unless the owner explicitly approves a budget change. |

## Source notes

- Google Colab FAQ: https://research.google.com/colaboratory/faq.html
  - Free GPU access is heavily restricted and not guaranteed.
  - Resource limits and hardware availability fluctuate and are not published as fixed guarantees.
  - Free notebooks can run for at most 12 hours, depending on availability and usage.
  - Colab prioritizes interactive compute; it warns that content-generation web-UI patterns can cause runtime termination.
- Kaggle Notebooks documentation: https://www.kaggle.com/docs/notebooks
  - Free GPU sessions and queues are documented, with finite session duration.
- Kaggle GPU guidance: https://www.kaggle.com/docs/efficient-gpu-usage
  - GPU quota is finite and varies with demand.
- Kaggle staff clarification (December 2026): https://www.kaggle.com/discussions/product-feedback/766456
  - Staff says Blender and similar rendering workloads are generally not an appropriate fit for Kaggle's no-cost compute and may be stopped or result in account action.
- GitHub-hosted runner specifications: https://docs.github.com/en/actions/reference/runners/github-hosted-runners

## Architecture decision

1. Keep GitHub Actions for story generation, shot manifests, validation, tests, lightweight composition, FFmpeg and artifact delivery.
2. Keep the provider-neutral VisualJob contract. A provider must not be enabled just because a notebook happens to offer a GPU.
3. Require evidence for all production gates before adding a backend:
   - documented and permitted programmatic interface;
   - user/account eligibility confirmed;
   - explicit rights for the intended commercial/social publishing;
   - predictable free quota sufficient for measured throughput;
   - unattended execution explicitly permitted;
   - no scraping, credential harvesting or policy bypass.
4. Keep Blender scripts and assets reproducible, but do not claim a cinematic render is available until an actual 6–8 second proof has been rendered and visually inspected.
5. Do not schedule Colab/Kaggle jobs or depend on them for daily publishing.
6. If no backend passes the gates, report the blocker plainly. Do not silently downgrade the visual target to a slideshow or call placeholder motion cinematic.

## Next technical milestone

Build a reproducible 6–8 second Blender shot test that can run in a permitted environment. The test must record Blender version, CPU/GPU, RAM/VRAM, render time, dimensions and frame rate, and preserve beginning/middle/end frames for visual review. Only after a real environment is confirmed should the rendering workflow be enabled.

## Status

Audit documented. No external GPU service connected. No paid resource enabled. No renderer integrated or claimed to pass. Main remains untouched.
