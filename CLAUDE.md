# Nightmare Factory (BloxFear)

Video horror verticali in 4 lingue (it, en, de, hi), costruiti via codice.

## Regole
- Budget 0 €/mese: nessun servizio a pagamento senza la mia approvazione.
- Nessuna pubblicazione automatica finché il rendering non è affidabile.
- Esperimenti sul motore 3D (es. Blox Studio) su un branch separato; `main` resta intatto.
- Il repository è pubblico: mai salvare chiavi, token o password.

## Obiettivo
- Storie di 4-5 minuti, video in stile Roblox.
- Per lingua al giorno: 1 video YouTube lungo, 2 Shorts riusati su TikTok e Reel.
- Dashboard/PWA da iPhone (avvio, anteprime, coda, log).

## Stato reale di `main` (verificato il 30/12/2026)
- Una sola storia fissa per lingua, scritta a mano in `story_engine.py`:
  6 scene, 60 secondi.
- Rendering con Blender (geometria semplice) oppure immagini 2D con Pillow.
- Voce con Edge TTS, montaggio con FFmpeg.
- I 15 test passano e `python main.py` funziona. Il rendering video NON è stato provato.
- In `main` non ci sono: HyperFrames, pubblicazione, dashboard, Blox Studio.

## Mappa
| File | Cosa fa |
|---|---|
| `main.py` | genera i JSON in `output/` |
| `story_engine.py` | testi delle storie |
| `scene_generator.py`, `character_generator.py`, `image_prompt_generator.py` | scene, personaggi, prompt |
| `blender_scene_generator.py` | scene 3D |
| `video_renderer.py` | video narrato da 60 s (esattamente 6 scene) |
| `mvp_renderer.py` | prova da 30 s, solo italiano, senza Blender |
| `comfyui_client.py`, `render_images.py` | opzionali, richiedono un server ComfyUI |
| `.github/workflows/ci.yml` | test e rendering su GitHub Actions |
| `tests/` | test automatici |

## Comandi
    python -m pip install -r requirements.txt
    python -m unittest discover -s tests -v
    python main.py
    python video_renderer.py --language it

Da iPhone: GitHub → Actions → Nightmare Factory CI → Run workflow →
scegli lingua e `scene-test`, `mvp-video` o `full-video`.
Un push su `main` esegue solo test e `main.py`, non crea video
(il README dice il contrario e va corretto).

## Prossimi passi
1. Lanciare `full-video` in italiano e guardare il risultato.
2. Separare le storie dal codice (un file per storia) per averne molte.
3. Togliere i limiti fissi di 6 scene e 60 secondi (renderer, audio e workflow).

## Come lavorare
- Un compito per sessione; leggi solo i file necessari.
- Prova il rendering su una clip breve prima di un video intero.
- Non rigenerare ciò che non è cambiato.
- Se un errore si ripete due volte, fermati e spiega la causa.
- A fine sessione aggiorna lo stato.
