# Audio Contract

How voice takes and audio files move through the studio. The voice engine is Instinct; its export method is not assumed, so the hand-off is files plus a manifest.

## Flow
1. **Approve text.** Save the scene text under `audio/scripts/` (kept out of the public repo) and run
   `python scripts/approve_text.py <manifest> <scene-id> <text-file> --by <name>`. It stores the version, approver, date and a SHA-256 of the normalized text. By approving, the owner confirms that every name and foreign term is listed in `audio/pronunciation.json`. Editing the text later means approving again: the version goes up, older takes become stale and the selection is cleared.
2. **Generate takes** in Instinct with the episode's voice profile and variant. Export WAV, 48 kHz, 24-bit if the engine allows; otherwise export the best available format and record it. If the engine only returns lossy audio (for example a voice note from a chat app), that file is the master of record: register it as is, record the codec and note the limitation in the QA report. Never convert it up and describe it as 24-bit.
3. **Register takes.** Put files under `audio/voiceover/<scene-id>/take-NNN.wav` and run
   `python scripts/register_take.py <manifest> <scene-id> <file> [--voice-id ...] [--engine-version ...] [--settings-json ...] [--seed ...]`.
   It checks the text file still matches the approved hash, measures the file (it fails if loudness or true peak cannot be read), and records checksum, format, duration, loudness, peak, the text version and hash the take was made from, and the engine data. Anything Instinct does not expose is recorded as `"unavailable"`, never left out. Only files under `audio/voiceover/<scene-id>/` are accepted, and only relative paths are stored.
   If a file with the same name is registered again with different content, its reviews are cleared and it is deselected.
4. **Review.** `python scripts/review_take.py <manifest> <scene-id> <file> --technical-by <name> --language-by <name> [--select]`.
   Claude checks files, clipping, noise, silence and timing (`--technical-by`). The owner listens for dialect, pronunciation, names and emotion (`--language-by`). Claude never reports a spoken-language judgment as verified.
5. **Select** one take per scene. Selection is accepted only when both reviews are recorded for the current file, the take was made from the approved text version, and no name in the text lacks an approved pronunciation. Then edit, sync and mix (`video-editing`).
6. **Deliver** the final master and the silent review copy; validate with `scripts/validate_project.py --video <file> --expect audio|silent`.

The validator enforces the same rules on every manifest: takes need approved text, selected takes need both reviews and reviewer and date, reviews must match the current file checksum, take paths must be relative under `voiceover/`, engine fields must be present, and `masters.final_video` cannot be set until the voice engine license evidence is `verified` in `project/config.json`.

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
