# Horror Story Director v1

## What it produces

`clipping_factory/horror_story_director.py` expands the current motif-aware outline into an 18-scene screenplay in Italian, English, German, or Hindi.

Each scene contains:
- Narration and a separately attributed character dialogue line.
- Estimated start/end times based on spoken word count and locale-specific narration pace.
- A visual prompt for Roblox-like blocky 3D machinima.
- Camera type/movement, character action, emotion, lighting, sound cues, and a continuity lock.
- A dramatic act label (opening, clue, escalation, confrontation, reveal, ending).

The screenplay includes the source creator's `Inspired by` credit as metadata when known. The credit does not grant permission to reuse source footage. The screenplay is an original text/visual plan based on broad horror motifs; it must not copy source dialogue, characters, scenes, shot order, or distinctive plot.

## Generate a screenplay

Prepare a JSON file with source metadata only, for example:

```json
{
  "url": "https://www.youtube.com/watch?v=example",
  "title": "A creature waits under the bridge",
  "creator": "Example Creator",
  "handle": "example",
  "description": "A strange creature appears after midnight",
  "source_platform": "youtube"
}
```

Then run:

```bash
python -m clipping_factory.horror_story_director \
  --candidate candidate.json \
  --language en \
  --seed episode-001 \
  --output output/episode-en.json
```

Supported languages: `it`, `en`, `de`, `hi`.

## Timing and limitations

- The target is 240–300 seconds (4–5 minutes). Generation fails closed if the estimated duration falls outside that range.
- Timing is estimated from word counts and locale-specific words-per-second settings. It is not measured voice timing.
- A later voice-first stage must synthesize the narration/dialogue, measure actual speech duration, retime scenes, and generate word-level subtitle timestamps.
- The current text is authored template material assembled deterministically, not an LLM, not a fully adaptive story model, and not proofread by native speakers. Hindi and German phrasing especially require editorial review before publication.
- Visual prompts and camera/action fields are planning data. This module does not render 3D, generate voices, create an MP4, or publish to social platforms.
- A future renderer adapter must translate the scene plan into engine-specific animation commands and run frame-level quality checks.

## Cost and branch rules

This module uses Python standard-library code and existing project components. No paid API, hosted model, cloud GPU, or subscription is introduced. Work remains on the isolated `experiment/horror-story-director-v1` branch; do not merge to `main` without explicit approval.
