# أمريكا بالمصري: channel brief

Decisions recorded 2026-12-07. The full editorial guide (identity, segments, quality gate) is kept by the owner; this file holds what the studio needs.

- **Concept:** an entertaining look at American life in Cairene Egyptian, 45 to 60 seconds, vertical 9:16. Comedy plus a documented fact. Bold humor aimed at situations and systems, never at nationalities or groups.
- **Narrator:** one stable voice and persona: an Egyptian who lives in the United States. The perspective is the owner's lived experience, so first-person claims about specific events are used only when the owner confirms them.
- **Voice engine:** ElevenLabs, paid plan. The owner generates takes; see `docs/AUDIO_CONTRACT.md`. Licence evidence: `project/config.json`, `audio.voice_engine_license`.
- **Mode:** `FULL_AUDIOVISUAL`. There is no silent delivery mode.
- **Fact discipline:** every claim is labelled FACT, INTERPRETATION or COMEDY while writing. A FACT needs an official source opened and recorded. State-specific law names the state. One strong number per episode. Anything unverified stays out of the script.
- **Episode shape:** shock, situation, reveal, punchline. Pacing is a guide, not a formula. The closing line is a specific question that invites an argument, never "follow us".
- **Episodes:** each has a manifest in `audio/manifests/` (`amrika-NN-*.json`). Narration text stays local under `audio/scripts/amrika/`; the manifest stores the approved version and hash.
