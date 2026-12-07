---
name: asset-provenance
description: Track origin, license, permissions, model/version, generation parameters, and reproducibility information for visual assets.
---

# Asset Provenance

For every external or generated asset, record:
- Asset filename and checksum when practical
- Source URL/provider and retrieval date
- Creator / rights holder if known
- License and attribution requirements
- User permission or usage boundary
- Model/provider and exact version as exposed
- Workflow JSON, custom-node versions, visual description, seed if exposed
- Resolution, fps, duration, and output format
- Whether the source is user-supplied, generated, public-domain, or licensed stock

Do not invent missing details. Mark unknown values `UNKNOWN`. A user-provided reference is not automatically cleared for redistribution. Do not upload private references externally without permission.

## Audio assets
Audio assets get the same record. Voice takes are recorded in the episode manifest (`audio/manifests/`) by `scripts/register_take.py`:
- File path (relative, under `voiceover/`), SHA-256, codec, sample rate, bit depth, channels, duration, loudness, true peak
- Engine data: engine name, voice ID, model or version, settings, seed; `"unavailable"` where the engine does not expose a value
- The approved text version and SHA-256 the take was made from, and who approved it and when
- Technical and language reviews, each with reviewer and date, tied to the file checksum

Music, ambience and effects need a record of: source and URL, creator or rights holder, license and attribution, retrieval date, checksum, and the project's permission boundary. Cloned or imitated voices need the speaker's documented consent; none are used by default. The voice engine's license evidence lives in `project/config.json` under `audio.voice_engine_license` and gates `masters.final_video`. Audio files stay outside the public repository; only checksums and locations are committed.
