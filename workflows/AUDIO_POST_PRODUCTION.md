# Audio Post-production

1. **Inputs.** Selected takes only. Music, ambience and effects each have a recorded source and license.
2. **Voice master.** Trim, fade, join. WAV 48 kHz 24-bit in `audio/masters/` (not committed).
3. **Beds.** Add ambience and effects below the voice. Add music with sidechain ducking under speech.
4. **Loudness.** Two-pass `loudnorm` to about -16 LUFS, true peak at or below -1.5 dBTP.
5. **Export** the mix master, then mux the delivery AAC 48 kHz into the final MP4 and export the silent review copy.
6. **Record** each processing step and input checksum in the manifest `masters` entry. Keep the unprocessed voice master.
7. **QA.** Run `workflows/AUDIO_QA.md`. The owner listens to the full mix before anything is called final.
