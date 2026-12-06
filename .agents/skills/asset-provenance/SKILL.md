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

Audio assets get the same record: voice (engine, voice or profile ID, version, settings, take number), approved text version, music and effects (source, license, attribution), the speaker's documented consent for any cloned or imitated voice, original file checksum, sample rate, bit depth, duration, and where the file is stored. Audio files are stored outside the public repository; record only their checksum and location.
