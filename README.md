# NIGHTMARE FACTORY AI 👻

A code-driven horror short-film factory. It draws 2D scenes, synthesizes narration, creates subtitles, animates scenes, and assembles a vertical MP4.

## Supported languages
Italian, English, German and Hindi.

## Generated automatically
- Six-scene horror story (60 seconds).
- Consistent character design drawn by code.
- Procedural 2D horror illustrations (no manual image generation).
- Slow camera animation with FFmpeg.
- AI narration using Edge TTS voices.
- SRT subtitles and burned-in subtitles.
- Final H.264 MP4, vertical 9:16.

## Run entirely from an iPhone
Every push to main automatically creates an Italian video. To choose another language:
1. Open [GitHub Actions](https://github.com/haidershebazoffical-tech/nightmare-factory/actions) in Safari.
2. Select **Nightmare Factory CI** and tap **Run workflow**.
3. Choose it, en, de, or hi and confirm.
4. Wait for the run to finish successfully.
5. Open the run and download its artifact ZIP.
6. In the iPhone Files app, open the ZIP. The finished MP4 is inside the videos folder.

The workflow runs on GitHub's hosted computer. No PC, local Python installation, ComfyUI, or manual scene assembly is needed.

## Run locally
Requires Python 3.12+, FFmpeg, and packages in requirements.txt.

    python -m pip install -r requirements.txt
    python -m unittest discover -s tests -v
    python main.py
    python video_renderer.py --language it

The finished video is saved as output/videos/nightmare_factory_it.mp4.

## Cost and limitations
- The renderer uses code-drawn 2D illustrations, not AI-generated cinematic footage.
- Edge TTS requires an internet connection and relies on an online speech service; voice availability may change.
- GitHub Actions has usage quotas and execution limits. No paid image-generation API is required.
- Visuals are an initial procedural 2D style; richer coded animation can be added later.

## Optional ComfyUI adapter
The ComfyUI files remain optional for a separately hosted standard ComfyUI server. They are not required for the iPhone workflow.

## Project status
Development — Version 0.4.0
