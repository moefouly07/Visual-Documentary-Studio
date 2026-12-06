# Audio Contract

How voice takes and audio files move through the studio. The voice engine is Instinct; its export method is not assumed, so the hand-off is files plus a manifest.

## Flow
1. **Approve text.** Narration text for each scene is written or approved by the owner. Record the version and a SHA-256 of the exact text in the episode manifest. No voice is generated before `approved: true`.
2. **Generate takes** in Instinct with the episode's voice profile and variant. Export WAV, 48 kHz, 24-bit if the engine allows; otherwise export the best available format and record it. Lossy copies (M4A, MP3) are listening copies, not masters.
3. **Register takes.** Put files under `audio/voiceover/<scene-id>/take-NNN.wav` and run `python scripts/register_take.py <manifest> <scene-id> <file>`. It records checksum, duration, true peak and loudness.
4. **Review.** The owner listens for dialect, pronunciation, names and performance. Claude checks files, clipping, noise, silence and timing, and never reports a spoken-language judgment as verified.
5. **Select** one take per scene, then edit, sync and mix (`video-editing`).
6. **Deliver** the final master and the silent review copy; validate with `scripts/validate_project.py --video <file> --expect audio|silent`.

## Technical targets
| Item | Target |
|---|---|
| Voice master | WAV, 48 kHz, 24-bit, mono or stereo as exported |
| True peak (voice take) | at most -1 dBTP; a take at 0 dBFS is flagged |
| Delivery | AAC, 48 kHz, about -16 LUFS integrated, true peak at most -1 dBTP |
| Leading and trailing silence | 0.2 to 0.5 s per take, trimmed in editing |

## Rules
- Do not upload recordings, text or references to any external service, and do not use a paid provider, without the owner's permission.
- Do not commit audio files. Commit manifests, profiles and checksums.
- Record the engine voice ID, engine settings and approved text version for every take.
- Music and effects need a recorded source and license before use.
