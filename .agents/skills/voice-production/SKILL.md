---
name: voice-production
description: Run voice take production with the project's voice engine (ElevenLabs, paid plan): voice sheets, take naming, registration, reviews and selection, with engine data recorded honestly.
---

# Voice Production

## Use when
Scene text is approved and voice takes must be produced, registered, reviewed and selected.

## Ground rules
- The hand-off is files. The owner generates takes in ElevenLabs (paid plan) and brings the files back. Claude has no ElevenLabs credentials and does not call the service. If the owner later provides API access, that is recorded in `project/config.json` first.
- Text first: no take is registered for text that is not approved (`scripts/approve_text.py`).
- The owner's permission covers pasting approved narration text into ElevenLabs. Recordings and references are never uploaded.
- One voice for the channel. Record its voice ID in `audio/profiles/egyptian-narrator.json` and in every take. Pick a Voice Library voice whose listing allows commercial use and does not imitate a real person. No cloning of a real person without that person's documented consent.
- The engine's license evidence lives in `project/config.json` (`audio.voice_engine_license`). Re-check the terms before each season launch.

## Workflow
1. Prepare a voice sheet: for each scene, the exact approved text, the variant, the names to listen for, and the file path to save to (`audio/voiceover/<scene-id>/take-001.<ext>`).
2. The owner generates takes and returns files. Export the highest-quality format the plan offers and record it. If only a lossy format is available, it is the master of record; note the limitation and never convert it up and call it 24-bit.
3. Save each file under `audio/voiceover/<scene-id>/take-NNN.<ext>`. Never overwrite a take; a new generation gets a new number.
4. Register: `python scripts/register_take.py <manifest> <scene-id> <file> --voice-id <id> --engine-version <model> [--settings-json '{...}'] [--seed N]`. Give what the owner can tell you (voice ID, model name, stability and similarity settings). Anything not available stays `"unavailable"`; never invent a value.
5. Run `python scripts/audio_qa.py <file> --profile take`. Report results as file checks only.
6. Ask the owner to listen. Record reviews with `scripts/review_take.py` (`--technical-by` for file checks, `--language-by` only after the owner has actually judged it).
7. Select with `--select` once both reviews are in. The tool refuses if names lack approved pronunciation or the take was made from an older text version.

## Retakes
Change one thing per retake (text, variant, or an engine setting) and say which. If the text changes, approve a new version first. Keep earlier takes; only the selected one goes into the edit.

## Limits
Claude checks files, timing, clipping, noise and silence. The owner judges dialect, pronunciation, names and emotion.
