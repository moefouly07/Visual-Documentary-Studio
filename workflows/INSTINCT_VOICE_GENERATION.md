# Instinct Voice Generation

File hand-off with the owner's voice engine. Claude does not contact the engine.

1. **Approve text.** Save each scene's text under `audio/scripts/<episode>/<scene-id>.txt`, then
   `python scripts/approve_text.py audio/manifests/<episode>.json <scene-id> <text-file> --by <name>`.
2. **Pronunciation.** Every name, place, number and foreign term in the text is listed in `audio/pronunciation.json` as `pending` until the owner confirms it by listening.
3. **Voice sheet.** For each scene: exact text, variant, names to listen for, and the save path `audio/voiceover/<scene-id>/take-001.<ext>`.
4. **Owner generates** takes and returns the files. Voice notes from chat apps are accepted; the codec is recorded and the limitation noted.
5. **Register.** `python scripts/register_take.py <manifest> <scene-id> <file> [--voice-id ...] [--engine-version ...] [--settings-json ...] [--seed ...]`. Unknown engine data is recorded as `"unavailable"`.
6. **Technical check.** `python scripts/audio_qa.py <file> --profile take`.
7. **Owner listens**, then `python scripts/review_take.py <manifest> <scene-id> <file> --technical-by <name> --language-by <name> --select`.
8. **Retake** by saving a new numbered file. Change one thing at a time and write down which. Edited text means a new approval first.

Stop conditions: text not approved; file under the wrong folder; loudness cannot be measured; pronunciation pending for a name in the text. Fix those before continuing.
