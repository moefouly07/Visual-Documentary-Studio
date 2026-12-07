---
name: instinct-voice-production
description: Manage voice take production through the file hand-off with the owner's voice engine (Instinct): prepare per-scene text, name and register returned takes, log engine data honestly, and handle retakes.
---

# Instinct Voice Production

## Use when
Scene text is approved and voice takes must be produced, registered, reviewed and selected.

## Ground rules
- The hand-off is files. Instinct is reached by the owner (for example through a chat app on their phone). Claude does not contact it, assume an API, or assume what it can export. Whatever audio the owner brings back is a take.
- Text first: no take is registered for text that is not approved (`scripts/approve_text.py`).
- Claude never uploads the owner's text, recordings or references anywhere. The owner pastes text into the engine themselves.
- No cloning or imitating a real person without that person's documented consent.
- The voice engine's license evidence is tracked in `project/config.json` (`audio.voice_engine_license`). `masters.final_video` stays blocked until it is `verified`.

## Workflow
1. Prepare a voice sheet: for each scene, the exact approved text, the variant, the names to listen for, and the file path to save to (`audio/voiceover/<scene-id>/take-001.wav`).
2. The owner generates takes and returns files. Chat apps often return voice notes (lossy, mono, often not 48 kHz). That is acceptable. It is the master of record for that take; record the codec and note the limitation. Do not upsample or convert it and call it 24-bit.
3. Save each file under `audio/voiceover/<scene-id>/take-NNN.<ext>`. Never overwrite a take; a new generation gets a new number.
4. Register: `python scripts/register_take.py <manifest> <scene-id> <file> [--voice-id ...] [--engine-version ...] [--settings-json ...] [--seed ...]`. Give what the owner can tell you. Anything the engine does not expose stays `"unavailable"`; never invent a value.
5. Run `python scripts/audio_qa.py <file> --profile take`. Report results as file checks only.
6. Ask the owner to listen. Record reviews with `scripts/review_take.py` (`--technical-by` for file checks, `--language-by` only after the owner has actually judged it).
7. Select with `--select` once both reviews are in. The tool refuses if names lack approved pronunciation or the take was made from an older text version.

## Retakes
Change one thing per retake (text, variant, or engine setting) and say which. If the text changes, approve a new version first. Keep earlier takes; only the selected one goes into the edit.

## Limits
Claude checks files, timing, clipping, noise and silence. The owner judges dialect, pronunciation, names and emotion.
