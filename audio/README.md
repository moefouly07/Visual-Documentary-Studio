# audio/

Contracts and metadata for the audio layer. **Audio files are not committed**: `.gitignore` blocks `*.wav`, `*.m4a`, `*.mp3` and similar. Keep takes and masters in project storage and commit only manifests, profiles and checksums.

```text
profiles/     Voice profiles (narrator identity, performance variants)
manifests/    One JSON file per episode: scenes, approved text, takes, selected take
pronunciation.json   Names, places and terms with approved spoken forms
voiceover/    Local takes, one folder per scene (not committed)
music/ ambience/ sfx/ masters/   Local files (not committed)
```

See [`docs/AUDIO_CONTRACT.md`](../docs/AUDIO_CONTRACT.md) for the hand-off rules and [`docs/EGYPTIAN_VOICE_IDENTITY.md`](../docs/EGYPTIAN_VOICE_IDENTITY.md) for the narrator.
